r"""Заповнює таблицю «після» у docs/evaluation.md з файлу docs/evaluation-results.json.

Запуск (папка backend, сервер НЕ потрібен):
    .\.venv\Scripts\python.exe scripts\fill_evaluation.py

Скрипт змінює лише текст між мітками
<!-- AFTER_TABLE_START --> і <!-- AFTER_TABLE_END --> у docs/evaluation.md.
"""
import json
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent.parent / "docs"
RESULTS = DOCS / "evaluation-results.json"
TARGET = DOCS / "evaluation.md"
START, END = "<!-- AFTER_TABLE_START -->", "<!-- AFTER_TABLE_END -->"


def mark(value):
    return "ТАК" if value else "НІ"


def row(item):
    req, resp = item["request"], item["response"]
    products = ", ".join(req["ingredients"])
    extra = f"{req['max_time_minutes']} хв"
    if req.get("servings"):
        extra += f", {req['servings']} порц."
    if req.get("diet", "none") != "none":
        extra += f", {req['diet']}"

    if item["http_status"] == 200 and isinstance(resp, list):
        if resp:
            result = "; ".join(
                f"{r['recipe_name']} ({r['cooking_time_minutes']} хв)" for r in resp
            )
        else:
            result = "порожній список (немає придатного результату)"
    else:
        result = f"помилка: {resp}"

    checks = "<br>".join(
        f"{name}: {mark(value)}"
        for name, value in item["checks"].items()
        if value is not None
    )
    result = result.replace("|", "/")
    return (f"| {item['example']} | {products} ({extra}) | {item['http_status']} | "
            f"{item['seconds']} | {result} | {checks} |")


def main():
    items = json.loads(RESULTS.read_text(encoding="utf-8"))
    lines = [
        "| № | Вхід | HTTP | Час, с | Результат після змін | Критерії |",
        "|---|---|---|---|---|---|",
        *[row(i) for i in items],
    ]
    text = TARGET.read_text(encoding="utf-8")
    if START not in text or END not in text:
        sys.exit("У evaluation.md немає міток AFTER_TABLE_START / AFTER_TABLE_END")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    TARGET.write_text(
        head + START + "\n" + "\n".join(lines) + "\n" + END + tail, encoding="utf-8"
    )
    print(f"Таблицю оновлено: {TARGET}")


if __name__ == "__main__":
    main()
