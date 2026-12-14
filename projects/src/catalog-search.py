"""
Модуль каталога и поиска техники «Полевод.РФ».
Связан с ФТ-01, ФТ-03, ФТ-04, ФТ-05 и UC-01, диаграммой SD-01.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ALLOWED_COUNTRIES = {"Россия", "Беларусь", "Казахстан", "Узбекистан", "Китай"}
ALLOWED_SORT_FIELDS = {"price", "power", "year", "manufacturer"}


def load_catalog(path: str | Path | None = None) -> list[dict[str, Any]]:
    """Загружает каталог из JSON-файла или возвращает встроенный демо-набор."""
    if path is not None:
        file_path = Path(path)
        if not file_path.exists():
            raise FileNotFoundError(f"Файл каталога не найден: {file_path}")
        with file_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("Каталог должен быть JSON-массивом объектов")
        return data

    return [
        {"id": 1, "name": "RSM 2375", "manufacturer": "Ростсельмаш", "country": "Россия",
         "type": "комбайн", "price": 12500000, "power": 375, "year": 2024},
        {"id": 2, "name": "КЗС-1218", "manufacturer": "Гомсельмаш", "country": "Беларусь",
         "type": "комбайн", "price": 9800000, "power": 330, "year": 2022},
        {"id": 3, "name": "Lovol RG2104", "manufacturer": "Lovol", "country": "Китай",
         "type": "трактор", "price": 5400000, "power": 210, "year": 2023},
        {"id": 4, "name": "Zoomlion RK904", "manufacturer": "Zoomlion", "country": "Китай",
         "type": "трактор", "price": 4100000, "power": 90, "year": 2021},
        {"id": 5, "name": "Кировец К-744Р", "manufacturer": "Кировский завод", "country": "Россия",
         "type": "трактор", "price": 11200000, "power": 428, "year": 2024},
    ]


def filter_and_sort(
    items: list[dict[str, Any]],
    query: str | None = None,
    min_power: int | None = None,
    max_power: int | None = None,
    country: str | None = None,
    sort_by: str | None = None,
    descending: bool = False,
) -> dict[str, Any]:
    """
    Выполняет поиск, фильтрацию и сортировку (UC-01 / SD-01).
    Возвращает словарь с полями ok, items, message, error_code.
    """
    if min_power is not None and min_power < 0:
        return {"ok": False, "error_code": "INVALID_POWER",
                "message": "Минимальная мощность не может быть отрицательной.", "items": []}
    if max_power is not None and max_power < 0:
        return {"ok": False, "error_code": "INVALID_POWER",
                "message": "Максимальная мощность не может быть отрицательной.", "items": []}
    if min_power is not None and max_power is not None and min_power > max_power:
        return {"ok": False, "error_code": "INVALID_RANGE",
                "message": "min_power не может быть больше max_power.", "items": []}
    if country is not None and country not in ALLOWED_COUNTRIES:
        return {"ok": False, "error_code": "UNSUPPORTED_COUNTRY",
                "message": f"Страна '{country}' не входит в список СНГ/Китай: {sorted(ALLOWED_COUNTRIES)}.",
                "items": []}
    if sort_by is not None and sort_by not in ALLOWED_SORT_FIELDS:
        return {"ok": False, "error_code": "INVALID_SORT",
                "message": f"Недопустимое поле сортировки: {sort_by}.", "items": []}

    result = [item for item in items if item.get("country") in ALLOWED_COUNTRIES]

    if query:
        q = query.strip().lower()
        if q:
            result = [
                it for it in result
                if q in str(it.get("name", "")).lower()
                or q in str(it.get("manufacturer", "")).lower()
                or q in str(it.get("type", "")).lower()
            ]

    if min_power is not None:
        result = [it for it in result if it.get("power", 0) >= min_power]
    if max_power is not None:
        result = [it for it in result if it.get("power", 0) <= max_power]
    if country is not None:
        result = [it for it in result if it.get("country") == country]

    if sort_by is not None:
        if sort_by == "manufacturer":
            result.sort(key=lambda x: str(x.get("manufacturer", "")).lower(), reverse=descending)
        else:
            result.sort(key=lambda x: x.get(sort_by, 0), reverse=descending)

    if not result:
        # Альтернативная ветвь A1 из SD-01
        return {
            "ok": True,
            "items": [],
            "error_code": "NO_RESULTS",
            "message": "По вашему запросу ничего не найдено. Измените параметры или перейдите к AI-подбору.",
        }

    return {"ok": True, "items": result, "error_code": None,
            "message": f"Найдено моделей: {len(result)}."}


def interactive_cli() -> None:
    print("=== Полевод.РФ: Каталог и поиск техники (UC-01 / SD-01) ===")
    catalog = load_catalog()

    query = input("Поисковый запрос (название/производитель/тип, Enter — пропустить): ").strip() or None

    raw_min = input("Мин. мощность, л.с. (Enter — пропустить): ").strip()
    raw_max = input("Макс. мощность, л.с. (Enter — пропустить): ").strip()
    country = input(f"Страна ({', '.join(sorted(ALLOWED_COUNTRIES))}, Enter — любая): ").strip() or None
    sort_by = input("Сортировка (price/power/year/manufacturer, Enter — без сортировки): ").strip() or None

    try:
        min_power = int(raw_min) if raw_min else None
        max_power = int(raw_max) if raw_max else None
    except ValueError:
        print("Ошибка: мощность должна быть целым числом.")
        return

    res = filter_and_sort(
        catalog, query=query, min_power=min_power, max_power=max_power,
        country=country, sort_by=sort_by, descending=True
    )
    print("\nРезультат:", res["message"])
    for item in res["items"]:
        print(f" - [{item['id']}] {item['name']} ({item['manufacturer']}, {item['country']}), "
              f"{item['power']} л.с., {item['price']} ₽, {item['year']} г.")


if __name__ == "__main__":
    interactive_cli()