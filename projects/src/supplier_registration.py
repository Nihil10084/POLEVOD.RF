"""
Модуль регистрации поставщика и добавления техники в каталог «Полевод.РФ».
Связан с ФТ-13, ФТ-14 и UC-05, диаграммой SD-03.
"""

from __future__ import annotations

import re
from typing import Any

ALLOWED_COUNTRIES = {"Россия", "Беларусь", "Казахстан", "Узбекистан", "Китай"}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class InMemoryStorage:
    """Простое хранилище в памяти для автономной проверки модуля."""

    def __init__(self) -> None:
        self.suppliers: dict[str, dict[str, Any]] = {}
        self.machinery: list[dict[str, Any]] = []
        self._next_user_id = 1
        self._next_item_id = 1

    def register_supplier(self, email: str, company: str, password: str) -> dict[str, Any]:
        # Проверка входных данных (ветвь отказа A1 и ошибки валидации)
        if not email or not EMAIL_RE.match(email):
            return {"ok": False, "error_code": "INVALID_EMAIL",
                    "message": "Некорректный email поставщика."}
        if not company or not company.strip():
            return {"ok": False, "error_code": "EMPTY_COMPANY",
                    "message": "Укажите название компании."}
        if not password or len(password) < 6:
            return {"ok": False, "error_code": "WEAK_PASSWORD",
                    "message": "Пароль должен содержать минимум 6 символов."}

        key = email.strip().lower()
        if key in self.suppliers:
            # Альтернативная ветвь A1 из SD-03
            return {
                "ok": False,
                "error_code": "ACCOUNT_EXISTS",
                "message": "Учётная запись уже существует. Выполните авторизацию.",
            }

        user_id = self._next_user_id
        self._next_user_id += 1
        self.suppliers[key] = {
            "id": user_id,
            "email": key,
            "company": company.strip(),
            "role": "supplier",
        }
        return {
            "ok": True,
            "error_code": None,
            "message": "Регистрация подтверждена, назначена роль «поставщик».",
            "supplier": self.suppliers[key],
        }

    def add_machinery(self, supplier_email: str, payload: dict[str, Any]) -> dict[str, Any]:
        key = supplier_email.strip().lower()
        if key not in self.suppliers:
            return {"ok": False, "error_code": "SUPPLIER_NOT_FOUND",
                    "message": "Поставщик не зарегистрирован."}

        name = str(payload.get("name", "")).strip()
        country = str(payload.get("country", "")).strip()
        try:
            price = int(payload.get("price", 0))
            power = int(payload.get("power", 0))
        except (TypeError, ValueError):
            return {"ok": False, "error_code": "INVALID_NUMBER",
                    "message": "Цена и мощность должны быть целыми числами."}

        if not name:
            return {"ok": False, "error_code": "EMPTY_NAME",
                    "message": "Название техники обязательно."}
        if country not in ALLOWED_COUNTRIES:
            return {"ok": False, "error_code": "UNSUPPORTED_COUNTRY",
                    "message": f"Допустимы только страны СНГ и Китай: {sorted(ALLOWED_COUNTRIES)}."}
        if price <= 0 or power <= 0:
            return {"ok": False, "error_code": "INVALID_VALUES",
                    "message": "Цена и мощность должны быть положительными."}

        item_id = self._next_item_id
        self._next_item_id += 1
        record = {
            "id": item_id,
            "supplier_email": key,
            "name": name,
            "country": country,
            "price": price,
            "power": power,
        }
        self.machinery.append(record)
        return {
            "ok": True,
            "error_code": None,
            "message": f"Техника добавлена в каталог под ID {item_id}.",
            "machinery": record,
        }


def interactive_cli() -> None:
    print("=== Полевод.РФ: Регистрация поставщика и добавление техники (UC-05 / SD-03) ===")
    storage = InMemoryStorage()

    email = input("Email поставщика: ").strip()
    company = input("Компания: ").strip()
    password = input("Пароль (мин. 6 символов): ").strip()

    reg = storage.register_supplier(email, company, password)
    print("\nРегистрация:", reg["message"])
    if not reg["ok"]:
        if reg["error_code"] == "ACCOUNT_EXISTS":
            print("Повторная регистрация отклонена. Предложена авторизация.")
        return

    name = input("Название техники: ").strip()
    country = input("Страна (Россия/Беларусь/Казахстан/Узбекистан/Китай): ").strip()
    raw_price = input("Цена, ₽: ").strip()
    raw_power = input("Мощность, л.с.: ").strip()

    try:
        price = int(raw_price)
        power = int(raw_power)
    except ValueError:
        print("Ошибка: цена и мощность должны быть целыми числами.")
        return

    added = storage.add_machinery(
        email, {"name": name, "country": country, "price": price, "power": power}
    )
    print("Добавление техники:", added["message"])


if __name__ == "__main__":
    interactive_cli()