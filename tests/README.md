# Проверки и тестирование («Полевод.РФ»)

Каталог содержит материалы ручного (ПЗ № 7) и автоматизированного (ПЗ № 8) тестирования проекта.

## Ручное тестирование (`tests/manual/`)
* **Тест-кейсы по модулям:**
  * [Каталог и поиск (`catalog_search.py`)](manual/test-cases/ilnitsky.md) — тестировщик: Ильницкий В.
  * [Интеллектуальный подбор (`intelligent_selection.py`)](manual/test-cases/prokofiev.md) — тестировщик: Прокофьев А.
  * [Регистрация поставщика (`supplier_registration.py`)](manual/test-cases/semkin.md) — тестировщик: Сёмкин Д.
  * [Сквозной сценарий (End-to-End)](manual/test-cases/e2e.md) — командный сценарий через `app.py`.
* **Журналы прогонов:**
  * [Прогон № 01](manual/test-results/run-01.md)

## Запуск приложения для ручной проверки
```bash
py -m projects.src.app --cli
```
---

## Автоматизированное тестирование (`tests/automated/`, ПЗ № 8)
* **Состав директории:**
  * `automated/test_polevod.py` — набор из 17 unit-, граничных, `smoke`- и интеграционных (`integration`) автотестов для всех модулей (`catalog_search.py`, `intelligent_selection.py`, `supplier_registration.py`, `app.py`) и HTTP-сервера.
  * `automated/pytest.ini` — конфигурация `pytest` и регистрация пользовательских маркеров (`smoke`, `integration`).
  * `automated/requirements-dev.txt` — зависимости для запуска автотестов (`pytest==9.0.2`).

### Команды локального запуска автотестов
Установка зависимостей для тестирования:
```bash
py -m pip install -r tests/automated/requirements-dev.txt
```

Запуск полного набора автотестов:
```bash
py -m pytest -c tests/automated/pytest.ini -v
```

Запуск тестов по маркерам:
* Только критичные быстрые проверки (`smoke`):
  ```bash
  py -m pytest -c tests/automated/pytest.ini -m smoke -v
  ```
* Все тесты, кроме `smoke`:
  ```bash
  py -m pytest -c tests/automated/pytest.ini -m "not smoke" -v
  ```
* Только интеграционные тесты (`integration`):
  ```bash
  py -m pytest -c tests/automated/pytest.ini -m integration -v
  ```

### Непрерывная интеграция в GitHub Actions (CI)
Настроены три конвейера в `.github/workflows/`:
1. `features.yml` (**Feature tests**) — запускается при `push` в ветки `feature/**`, выполняет проверки `-m "not smoke"`.
2. `pr.yml` (**PR quality**) — запускается при `pull_request` в `develop` и `main`, выполняет полный прогон всех 17 автотестов перед слиянием.
3. `smoke.yml` (**Smoke develop**) — запускается после слияния (`push`) в `develop` или `main`, выполняет быструю проверку `-m smoke`.
EOF
