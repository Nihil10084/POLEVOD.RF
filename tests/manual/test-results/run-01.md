# Журнал прогона ручных тестов № 01 (ПЗ № 7)

* **Дата прогона:** 2026-12-24
* **Ветка:** `develop` / `feature/pz7-manual-tests`
* **Хеш коммита:** `0971e49e45ffc78dace4758fd35c50b1e237f983`
* **Окружение:** Windows 10/11, Python 3.15.2 (`py -m projects.src.app --cli`)

| ID кейса | Модуль | Исполнитель | Статус | Фактический результат / Комментарий |
|---|---|---|---|---|
| TC-01 | `catalog_search.py` | Ильницкий В. | Passed | Найдена 1 модель `RSM 2375`, характеристики совпадают. |
| TC-02 | `catalog_search.py` | Ильницкий В. | Passed | Вернулся пустой список и код `NO_RESULTS`. |
| TC-03 | `catalog_search.py` | Ильницкий В. | Passed | Отказ с кодом `UNSUPPORTED_COUNTRY`. |
| TC-04 | `catalog_search.py` | Ильницкий В. | Passed | Модель `RSM 2375` (375 л.с.) корректно попала в выборку. |
| TC-05 | `catalog_search.py` | Ильницкий В. | Passed | Отказ с кодом `INVALID_RANGE`. |
| TC-06 | `intelligent_selection.py` | Прокофьев А. | Passed | Выданы 2 подходящие модели с корректными пояснениями. |
| TC-07 | `intelligent_selection.py` | Прокофьев А. | Passed | Вернулись альтернативы с кодом `NO_EXACT_MATCH`. |
| TC-08 | `intelligent_selection.py` | Прокофьев А. | Passed | Обработан отказ RAG (`RAG_UNAVAILABLE`). |
| TC-09 | `intelligent_selection.py` | Прокофьев А. | Passed | Отказ с кодом `EMPTY_TASK`. |
| TC-10 | `intelligent_selection.py` | Прокофьев А. | Passed | Отказ с кодом `INVALID_PARAMS`. |
| TC-11 | `supplier_registration.py` | Сёмкин Д. | Passed | Поставщик зарегистрирован с ролью `supplier`. |
| TC-12 | `supplier_registration.py` | Сёмкин Д. | Passed | Дубликат отклонен с кодом `ACCOUNT_EXISTS`. |
| TC-13 | `supplier_registration.py` | Сёмкин Д. | Passed | Пароль из 5 символов отклонён (`WEAK_PASSWORD`). |
| TC-14 | `supplier_registration.py` | Сёмкин Д. | Passed | Пароль из 6 символов принят успешно. |
| TC-15 | `supplier_registration.py` | Сёмкин Д. | Passed | Страна США отклонена (`UNSUPPORTED_COUNTRY`). |
| E2E-01 | `app.py` | Команда | Passed | Зарегистрированный поставщик добавил `Беларус-1221`, модель сразу найдена в общем каталоге. |

## Итоги прогона
* **Всего выполнено:** 16 (15 модульных + 1 E2E)
* **Passed:** 16 | **Failed:** 0 | **Blocked:** 0
* **Дефекты:** Критических дефектов не обнаружено, все ветви требований и граничные условия отработали корректно.
