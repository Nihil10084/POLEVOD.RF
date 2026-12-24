from http.server import HTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from projects.src.app import AppHTTPHandler, PolevodApp
from projects.src.catalog_search import filter_and_sort, load_catalog
from projects.src.intelligent_selection import intelligent_select
from projects.src.supplier_registration import InMemoryStorage


# --- Модуль 1: Каталог и поиск (catalog_search.py) ---

@pytest.mark.smoke
def test_catalog_search_success():
    catalog = load_catalog()
    res = filter_and_sort(catalog, query="RSM", country="Россия")
    assert res["ok"] is True
    assert len(res["items"]) == 1
    assert res["items"][0]["name"] == "RSM 2375"


@pytest.mark.parametrize("min_p,max_p,expected_ok,expected_code", [
    (375, 375, True, None),              # точная граница мощности
    (376, 375, False, "INVALID_RANGE"),  # min > max
    (-1, 200, False, "INVALID_POWER"),   # отрицательная граница
])
def test_catalog_power_boundaries(min_p, max_p, expected_ok, expected_code):
    catalog = load_catalog()
    res = filter_and_sort(catalog, min_power=min_p, max_power=max_p)
    assert res["ok"] is expected_ok
    assert res["error_code"] == expected_code


def test_catalog_unsupported_country():
    catalog = load_catalog()
    res = filter_and_sort(catalog, country="Германия")
    assert res["ok"] is False
    assert res["error_code"] == "UNSUPPORTED_COUNTRY"


# --- Модуль 2: Интеллектуальный подбор (intelligent_selection.py) ---

@pytest.mark.smoke
def test_intelligent_selection_exact():
    res = intelligent_select(task="уборка зерновых", min_power=300, max_budget=13000000)
    assert res["ok"] is True
    assert res["error_code"] is None
    assert len(res["recommendations"]) >= 1


def test_intelligent_selection_rag_unavailable():
    res = intelligent_select(task="обработка почвы", min_power=100, max_budget=6000000, rag_available=False)
    assert res["ok"] is False
    assert res["error_code"] == "RAG_UNAVAILABLE"


@pytest.mark.parametrize("task,power,budget,expected_code", [
    ("", 100, 5000000, "EMPTY_TASK"),
    ("обработка почвы", -5, 5000000, "INVALID_PARAMS"),
    ("обработка почвы", 100, 0, "INVALID_PARAMS"),
    ("уборка зерновых", 500, 100000, "NO_EXACT_MATCH"),
])
def test_intelligent_selection_boundaries_and_errors(task, power, budget, expected_code):
    res = intelligent_select(task=task, min_power=power, max_budget=budget)
    assert res["error_code"] == expected_code


# --- Модуль 3: Регистрация поставщика (supplier_registration.py) ---

@pytest.fixture
def storage():
    return InMemoryStorage()


@pytest.mark.smoke
def test_register_supplier_success(storage):
    res = storage.register_supplier("vendor@agro.ru", "АгроТех", "secret123")
    assert res["ok"] is True
    assert res["supplier"]["role"] == "supplier"


@pytest.mark.parametrize("password,expected_ok", [
    ("12345", False),   # граница 5 символов -> отказ
    ("123456", True),   # граница 6 символов -> успех
])
def test_register_supplier_password_boundary(storage, password, expected_ok):
    res = storage.register_supplier(f"user_{password}@agro.ru", "АгроТех", password)
    assert res["ok"] is expected_ok


def test_register_duplicate_supplier(storage):
    storage.register_supplier("dup@agro.ru", "АгроТех", "123456")
    res = storage.register_supplier("dup@agro.ru", "АгроТех", "123456")
    assert res["ok"] is False
    assert res["error_code"] == "ACCOUNT_EXISTS"


# --- Интеграционный тест и HTTP-проверка ---

@pytest.mark.integration
def test_e2e_register_and_search_in_app():
    app = PolevodApp()
    reg_res = app.register_and_add_machinery(
        email="belarus@factory.by",
        company="МТЗ",
        password="password123",
        machinery_payload={
            "name": "Беларус-1221",
            "country": "Беларусь",
            "price": 4500000,
            "power": 130,
            "type": "трактор",
        },
    )
    assert reg_res["ok"] is True

    search_res = app.search_catalog(query="Беларус-1221", country="Беларусь")
    assert search_res["ok"] is True
    assert len(search_res["items"]) == 1
    assert search_res["items"][0]["price"] == 4500000


@pytest.fixture
def http_server_url():
    server = HTTPServer(("127.0.0.1", 0), AppHTTPHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        thread.join(timeout=3)
        server.server_close()


@pytest.mark.smoke
def test_http_health_and_404(http_server_url):
    with urlopen(f"{http_server_url}/health", timeout=3) as resp:
        assert resp.status == 200
        assert b'"status": "ok"' in resp.read()

    with pytest.raises(HTTPError) as exc:
        urlopen(f"{http_server_url}/unknown", timeout=3)
    assert exc.value.code == 404
