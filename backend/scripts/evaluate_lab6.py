r"""Прогін 5 контрольних прикладів ЛР6 по запущеному backend.

Запуск (з папки backend, сервер має працювати на 127.0.0.1:8000):

    .\.venv\Scripts\python.exe scripts\evaluate_lab6.py

Скрипт нічого не змінює в проєкті, крім файлу docs/evaluation-results.json
з повними відповідями та результатами перевірки критеріїв приймання.
Ключі й токени в цей файл не потрапляють: скрипт їх не знає.
"""
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from fridgy.domain.diet import find_violations  # noqa: E402

URL = "http://127.0.0.1:8000/recipe"
MAX_SECONDS = 60
RESULTS_FILE = BACKEND_DIR.parent / "docs" / "evaluation-results.json"

# Однакові приклади, що й у docs/evaluation.md (baseline).
EXAMPLES = [
    {"n": 1, "ingredients": ["курка", "рис", "вершки", "печериці"],
     "max_time_minutes": 40, "servings": 2, "diet": "none", "food": True},
    {"n": 2, "ingredients": ["яйця", "сир", "помідори", "цибуля"],
     "max_time_minutes": 20, "servings": 1, "diet": "vegetarian", "food": True},
    {"n": 3, "ingredients": ["макарони", "сир", "вершки", "часник"],
     "max_time_minutes": 30, "servings": 4, "diet": "lactose_free", "food": True},
    {"n": 4, "ingredients": ["картопля", "морква", "цибуля", "капуста"],
     "max_time_minutes": 60, "servings": 6, "diet": "vegan", "food": True},
    {"n": 5, "ingredients": ["пластилін", "цвях", "мило"],
     "max_time_minutes": 30, "servings": None, "diet": "none", "food": False},
]


def call(example):
    body = {
        "ingredients": example["ingredients"],
        "max_time_minutes": example["max_time_minutes"],
        "diet": example["diet"],
    }
    if example["servings"] is not None:
        body["servings"] = example["servings"]

    request = urllib.request.Request(
        URL,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )

    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            status = response.status
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        status = error.code
        try:
            payload = json.loads(error.read().decode("utf-8"))
        except ValueError:
            payload = None
    except (urllib.error.URLError, TimeoutError) as error:
        status = 0
        payload = {"detail": f"Немає з'єднання: {error}"}
    seconds = round(time.perf_counter() - started, 1)

    return body, status, payload, seconds


def check(example, status, payload, seconds):
    """Повертає словник критеріїв: True / False / None (не застосовується)."""
    recipes = payload if status == 200 and isinstance(payload, list) else []
    checks = {}

    if example["food"]:
        names = [r["recipe_name"].casefold() for r in recipes]
        checks["3 різні рецепти, час у межах ліміту"] = (
            status == 200
            and len(recipes) == 3
            and len(set(names)) == 3
            and all(r["cooking_time_minutes"] <= example["max_time_minutes"]
                    for r in recipes)
        )
        checks["порції збігаються із запитом"] = (
            status == 200
            and len(recipes) == 3
            and all(r.get("servings") == example["servings"] for r in recipes)
        )
        if example["diet"] != "none":
            checks["дієта дотримана (правило)"] = status == 200 and len(recipes) == 3 and all(
                not find_violations(
                    example["diet"], [r["recipe_name"], *r["ingredients"]]
                )
                for r in recipes
            )
        else:
            checks["дієта дотримана (правило)"] = None
        checks["«немає результату»"] = None
    else:
        checks["3 різні рецепти, час у межах ліміту"] = None
        checks["порції збігаються із запитом"] = None
        checks["дієта дотримана (правило)"] = None
        checks["«немає результату»"] = status == 200 and payload == []

    checks[f"відповідь за ≤ {MAX_SECONDS} с"] = seconds <= MAX_SECONDS
    return checks


def mark(value):
    return "—" if value is None else ("ТАК" if value else "НІ")


def main():
    results = []
    print(f"Сервер: {URL}\n")

    for example in EXAMPLES:
        body, status, payload, seconds = call(example)
        checks = check(example, status, payload, seconds)

        print(f"Приклад {example['n']}: {', '.join(example['ingredients'])} | "
              f"{example['max_time_minutes']} хв | порцій: {example['servings']} | "
              f"дієта: {example['diet']}")
        print(f"  HTTP {status}, {seconds} с")
        if status == 200 and isinstance(payload, list):
            if payload:
                for r in payload:
                    print(f"  - {r['recipe_name']} ({r['cooking_time_minutes']} хв, "
                          f"порцій: {r.get('servings')})")
            else:
                print("  (порожній список: немає придатного результату)")
        else:
            print(f"  Повідомлення: {payload}")
        for name, value in checks.items():
            print(f"  {name}: {mark(value)}")
        print()

        results.append({
            "example": example["n"],
            "request": body,
            "http_status": status,
            "seconds": seconds,
            "response": payload,
            "checks": {k: v for k, v in checks.items()},
        })

    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Повні результати збережено: {RESULTS_FILE}")


if __name__ == "__main__":
    main()
