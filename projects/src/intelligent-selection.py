"""
Модуль интеллектуального подбора техники «Полевод.РФ».
Связан с ФТ-09, ФТ-10, ФТ-11 и UC-03, диаграммой SD-02.
"""

from __future__ import annotations

from typing import Any

ALLOWED_COUNTRIES = {"Россия", "Беларусь", "Казахстан", "Узбекистан", "Китай"}

# Локальная база знаний (эмуляция ответа RAG-системы на этапе ПЗ № 5)
KNOWLEDGE_BASE: list[dict[str, Any]] = [
    {"id": 1, "name": "RSM 2375", "manufacturer": "Ростсельмаш", "country": "Россия",
     "type": "комбайн", "price": 12500000, "power": 375, "task": "уборка зерновых"},
    {"id": 2, "name": "КЗС-1218", "manufacturer": "Гомсельмаш", "country": "Беларусь",
     "type": "комбайн", "price": 9800000, "power": 330, "task": "уборка зерновых"},
    {"id": 3, "name": "Lovol RG2104", "manufacturer": "Lovol", "country": "Китай",
     "type": "трактор", "price": 5400000, "power": 210, "task": "обработка почвы"},
    {"id": 4, "name": "Zoomlion RK904", "manufacturer": "Zoomlion", "country": "Китай",
     "type": "трактор", "price": 4100000, "power": 90, "task": "обработка почвы"},
    {"id": 5, "name": "Кировец К-744Р", "manufacturer": "Кировский завод", "country": "Россия",
     "type": "трактор", "price": 11200000, "power": 428, "task": "обработка почвы"},
]


def request_rag_recommendations(
    task: str,
    min_power: int,
    max_budget: int,
    rag_available: bool = True,
) -> list[dict[str, Any]]:
    """
    Эмуляция вызова внешней RAG-системы (сообщение 5–6 из SD-02).
    В дальнейшем заменяется на HTTP-клиент к реальной RAG-системе.
    """
    if not rag_available:
        raise ConnectionError("RAG-система недоступна")
    candidates = [item for item in KNOWLEDGE_BASE if item["country"] in ALLOWED_COUNTRIES]
    # Скоринг релевантности
    for item in candidates:
        score = 0
        if task.lower() in item["task"].lower():
            score += 50
        if item["power"] >= min_power:
            score += 20
        if item["price"] <= max_budget:
            score += 30
        item["_score"] = score
    candidates.sort(key=lambda x: x["_score"], reverse=True)
    return candidates


def intelligent_select(
    task: str,
    min_power: int,
    max_budget: int,
    rag_available: bool = True,
) -> dict[str, Any]:
    """
    Интеллектуальный подбор с пояснениями и альтернативами (UC-03 / SD-02).
    """
    if not task or not task.strip():
        return {"ok": False, "error_code": "EMPTY_TASK",
                "message": "Укажите агротехническую задачу.", "recommendations": []}
    if min_power < 0 or max_budget <= 0:
        return {"ok": False, "error_code": "INVALID_PARAMS",
                "message": "Мощность должна быть ≥ 0, бюджет > 0.", "recommendations": []}

    try:
        candidates = request_rag_recommendations(task, min_power, max_budget, rag_available)
    except ConnectionError:
        # Ветвь A2 из SD-02
        return {
            "ok": False,
            "error_code": "RAG_UNAVAILABLE",
            "message": "RAG-система недоступна. Предлагается перейти к ручному поиску.",
            "recommendations": [],
        }

    exact = [
        it for it in candidates
        if task.lower() in it["task"].lower()
        and it["power"] >= min_power
        and it["price"] <= max_budget
    ]

    if exact:
        recs = []
        for it in exact[:3]:
            recs.append({
                "id": it["id"],
                "name": it["name"],
                "manufacturer": it["manufacturer"],
                "country": it["country"],
                "price": it["price"],
                "power": it["power"],
                "explanation": (
                    f"Модель подходит для задачи «{task}», мощность {it['power']} л.с. "
                    f"(требуется ≥ {min_power}), цена {it['price']} ₽ в пределах бюджета {max_budget} ₽."
                ),
            })
        return {"ok": True, "error_code": None,
                "message": "Найдены подходящие модели с пояснениями.",
                "recommendations": recs}

    # Ветвь A1 из SD-02: точного совпадения нет — показываем альтернативы
    alternatives = candidates[:2]
    recs = []
    for it in alternatives:
        recs.append({
            "id": it["id"],
            "name": it["name"],
            "manufacturer": it["manufacturer"],
            "country": it["country"],
            "price": it["price"],
            "power": it["power"],
            "explanation": (
                f"Альтернатива: отличается от строгих критериев "
                f"(мощность {it['power']} л.с., цена {it['price']} ₽, "
                f"назначение «{it['task']}»)."
            ),
        })
    return {
        "ok": True,
        "error_code": "NO_EXACT_MATCH",
        "message": "Точного совпадения нет. Показаны альтернативные варианты с пояснением отличий.",
        "recommendations": recs,
    }


def interactive_cli() -> None:
    print("=== Полевод.РФ: Интеллектуальный подбор (UC-03 / SD-02) ===")
    task = input("Задача (например, уборка зерновых / обработка почвы): ").strip()
    raw_power = input("Минимальная мощность, л.с.: ").strip()
    raw_budget = input("Максимальный бюджет, ₽: ").strip()
    rag_flag = input("RAG-система доступна? (y/n, по умолчанию y): ").strip().lower() != "n"

    try:
        min_power = int(raw_power)
        max_budget = int(raw_budget)
    except ValueError:
        print("Ошибка: мощность и бюджет должны быть целыми числами.")
        return

    res = intelligent_select(task, min_power, max_budget, rag_available=rag_flag)
    print("\nСтатус:", res["message"])
    for rec in res["recommendations"]:
        print(f" - [{rec['id']}] {rec['name']} ({rec['manufacturer']}, {rec['country']}), "
              f"{rec['power']} л.с., {rec['price']} ₽")
        print(f"   Пояснение: {rec['explanation']}")


if __name__ == "__main__":
    interactive_cli()