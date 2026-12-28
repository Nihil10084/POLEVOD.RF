"""
Общий управляющий компонент и HTTP-сервис «Полевод.РФ» (ПЗ № 6 / ПЗ № 9).
Объединяет модули:
- supplier_registration (UC-05 / SD-03)
- catalog_search (UC-01 / SD-01)
- intelligent_selection (UC-03 / SD-02)
"""

from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

from projects.src.catalog_search import filter_and_sort, load_catalog
from projects.src.intelligent_selection import KNOWLEDGE_BASE, intelligent_select
from projects.src.supplier_registration import InMemoryStorage


class PolevodApp:
    """Единый контроллер приложения, связывающий хранилище, каталог и подбор."""

    def __init__(self) -> None:
        self.storage = InMemoryStorage()
        self.catalog: list[dict[str, Any]] = load_catalog()

    def register_and_add_machinery(
        self,
        email: str,
        company: str,
        password: str,
        machinery_payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Сквозной сценарий: регистрация поставщика -> добавление техники в общий каталог."""
        reg = self.storage.register_supplier(email, company, password)
        if not reg["ok"]:
            return reg

        added = self.storage.add_machinery(email, machinery_payload)
        if not added["ok"]:
            return added

        item = added["machinery"]
        unified_record = {
            "id": len(self.catalog) + 1,
            "name": item["name"],
            "manufacturer": machinery_payload.get("manufacturer", company.strip()),
            "country": item["country"],
            "type": machinery_payload.get("type", "спецтехника"),
            "price": item["price"],
            "power": item["power"],
            "year": int(machinery_payload.get("year", 2025)),
            "task": machinery_payload.get("task", "универсальные работы"),
        }
        self.catalog.append(unified_record)
        KNOWLEDGE_BASE.append(unified_record)
        return {
            "ok": True,
            "error_code": None,
            "message": "Поставщик зарегистрирован, техника добавлена в общий каталог.",
            "supplier": reg["supplier"],
            "machinery": unified_record,
        }

    def search_catalog(self, **kwargs: Any) -> dict[str, Any]:
        return filter_and_sort(self.catalog, **kwargs)

    def recommend(self, task: str, min_power: int, max_budget: int, rag_available: bool = True) -> dict[str, Any]:
        return intelligent_select(task, min_power, max_budget, rag_available=rag_available)


APP_INSTANCE = PolevodApp()


class AppHTTPHandler(BaseHTTPRequestHandler):
    """HTTP-интерфейс приложения для проверки работоспособности и контейнеризации (ПЗ № 9)."""

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_json(200, {"status": "ok", "catalog_size": len(APP_INSTANCE.catalog)})
        elif self.path == "/catalog":
            res = APP_INSTANCE.search_catalog()
            self._send_json(200, res)
        else:
            self._send_json(404, {"ok": False, "message": "Маршрут не найден"})

    def log_message(self, format: str, *args: Any) -> None:
        return


def run_cli() -> None:
    app = PolevodApp()
    print("=== Полевод.РФ: Единая система (ПЗ № 6) ===")
    while True:
        print("\n1. Поиск в каталоге\n2. Интеллектуальный подбор\n3. Регистрация поставщика и техники\n0. Выход")
        choice = input("Выберите действие: ").strip()
        if choice == "1":
            q = input("Запрос (Enter — все): ").strip() or None
            res = app.search_catalog(query=q)
            print(res["message"])
            for it in res["items"]:
                print(f" - [{it['id']}] {it['name']} ({it['country']}), {it['power']} л.с., {it['price']} ₽")
        elif choice == "2":
            task = input("Задача: ").strip()
            power = int(input("Мин. мощность: ").strip() or 0)
            budget = int(input("Макс. бюджет: ").strip() or 10000000)
            res = app.recommend(task, power, budget)
            print(res["message"])
            for rec in res["recommendations"]:
                print(f" - {rec['name']}: {rec['explanation']}")
        elif choice == "3":
            email = input("Email: ").strip()
            comp = input("Компания: ").strip()
            pwd = input("Пароль: ").strip()
            name = input("Название техники: ").strip()
            country = input("Страна: ").strip()
            price = int(input("Цена: ").strip() or 0)
            power = int(input("Мощность: ").strip() or 0)
            res = app.register_and_add_machinery(
                email, comp, pwd, {"name": name, "country": country, "price": price, "power": power}
            )
            print(res["message"])
        elif choice == "0":
            break
        else:
            print("Неизвестная команда.")


if __name__ == "__main__":
    if "--cli" in sys.argv:
        run_cli()
    else:
        server = HTTPServer(("0.0.0.0", 8000), AppHTTPHandler)
        print("Сервер Полевод.РФ запущен на 0.0.0.0:8000")
        server.serve_forever()
