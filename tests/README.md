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
