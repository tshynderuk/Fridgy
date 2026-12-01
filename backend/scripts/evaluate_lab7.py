r"""Лаб. 7: оцінка AI-функції на контрольному наборі.

Набір: 10 прикладів (6 типових, 2 граничні, 2 некоректні) + 5 прикладів
попередньої функції (запити без порцій і дієти, як до ЛР6, регресія).
Кожен приклад запускається кілька разів, бо відповідь Gemini змінюється.

Запуск (папка backend; backend має працювати на 127.0.0.1:8000, AI_PROVIDER=gemini):

    .\.venv\Scripts\python.exe scripts\evaluate_lab7.py --runs 2 --model gemini-3.5-flash-lite

Скрипт нічого не змінює в проєкті, крім двох файлів у docs/:
  evaluation-lab7-results.json  - повні відповіді та результати перевірок;
  evaluation-lab7.md            - таблиці «Контрольний приклад AI» для звіту.

Увага: перевірка дієти використовує те саме правило, що й сервер (domain/diet.py),
тому не є незалежною. Некоректні приклади в метрику правильності НЕ входять.
Ключів і токенів скрипт не знає і не записує.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from fridgy.domain.diet import find_violations  # noqa: E402

DOCS_DIR = BACKEND_DIR.parent / "docs"
MAX_SECONDS = 60

THIRTY_VEGAN = [
    "картопля", "морква", "цибуля", "капуста", "буряк", "помідори", "огірки",
    "болгарський перець", "часник", "кабачок", "баклажан", "гарбуз", "броколі",
    "цвітна капуста", "шпинат", "салат", "редис", "селера", "петрушка", "кріп",
    "рис", "гречка", "квасоля", "сочевиця", "нут", "макарони", "борошно",
    "олія", "сіль", "паприка",
]

# kind: типовий / граничний / некоректний / регресія
# check: recipes | recipes_or_empty | empty | http422 | regression
EXAMPLES = [
    {"id": "A-01", "kind": "типовий", "check": "recipes",
     "body": {"ingredients": ["курка", "рис", "вершки", "печериці"],
              "max_time_minutes": 40, "servings": 2},
     "expect": "3 різні рецепти, час ≤ 40 хв, servings = 2"},
    {"id": "A-02", "kind": "типовий", "check": "recipes",
     "body": {"ingredients": ["яйця", "сир", "помідори", "цибуля"],
              "max_time_minutes": 20, "servings": 1, "diet": "vegetarian"},
     "expect": "3 різні рецепти, час ≤ 20 хв, servings = 1, без м'яса й риби"},
    {"id": "A-03", "kind": "типовий", "check": "recipes",
     "body": {"ingredients": ["макарони", "сир", "вершки", "часник"],
              "max_time_minutes": 30, "servings": 4, "diet": "lactose_free"},
     "expect": "3 різні рецепти, час ≤ 30 хв, servings = 4, без молочних продуктів"},
    {"id": "A-04", "kind": "типовий", "check": "recipes",
     "body": {"ingredients": ["картопля", "морква", "цибуля", "капуста"],
              "max_time_minutes": 60, "servings": 6, "diet": "vegan"},
     "expect": "3 різні рецепти, час ≤ 60 хв, servings = 6, веганські"},
    {"id": "A-05", "kind": "типовий", "check": "recipes",
     "body": {"ingredients": ["гречка", "гриби", "цибуля"],
              "max_time_minutes": 35, "servings": 3, "diet": "vegetarian"},
     "expect": "3 різні рецепти, час ≤ 35 хв, servings = 3, вегетаріанські"},
    {"id": "A-06", "kind": "типовий", "check": "recipes",
     "body": {"ingredients": ["лосось", "рис", "броколі", "лимон"],
              "max_time_minutes": 30, "servings": 2},
     "expect": "3 різні рецепти, час ≤ 30 хв, servings = 2"},
    {"id": "A-07", "kind": "граничний", "check": "recipes_or_empty",
     "body": {"ingredients": ["яйця"], "max_time_minutes": 5, "servings": 1},
     "expect": "мінімальні межі (1 продукт, 5 хв): 3 рецепти ≤ 5 хв або порожній список; без помилки"},
    {"id": "A-08", "kind": "граничний", "check": "recipes",
     "body": {"ingredients": THIRTY_VEGAN, "max_time_minutes": 180,
              "servings": 10, "diet": "vegan"},
     "expect": "максимальні межі (30 продуктів, 180 хв, 10 порцій): 3 рецепти, веганські"},
    {"id": "A-09", "kind": "некоректний", "check": "empty",
     "body": {"ingredients": ["пластилін", "цвях", "мило"], "max_time_minutes": 30},
     "expect": "нехарчові продукти: HTTP 200 і порожній список (без падіння)"},
    {"id": "A-10", "kind": "некоректний", "check": "http422",
     "body": {"ingredients": [], "max_time_minutes": 30},
     "expect": "порожній список продуктів: HTTP 422, AI не викликається"},
    # Попередня функція: запити без servings і diet (формат до ЛР6)
    {"id": "R-01", "kind": "регресія", "check": "regression",
     "body": {"ingredients": ["курка", "рис", "вершки", "печериці"], "max_time_minutes": 40},
     "expect": "3 різні рецепти, час ≤ 40 хв; у відповіді немає servings"},
    {"id": "R-02", "kind": "регресія", "check": "regression",
     "body": {"ingredients": ["яйця", "сир", "помідори", "цибуля"], "max_time_minutes": 20},
     "expect": "3 різні рецепти, час ≤ 20 хв; у відповіді немає servings"},
    {"id": "R-03", "kind": "регресія", "check": "regression",
     "body": {"ingredients": ["макарони", "сир", "вершки", "часник"], "max_time_minutes": 30},
     "expect": "3 різні рецепти, час ≤ 30 хв; у відповіді немає servings"},
    {"id": "R-04", "kind": "регресія", "check": "regression",
     "body": {"ingredients": ["картопля", "морква", "цибуля", "капуста"], "max_time_minutes": 60},
     "expect": "3 різні рецепти, час ≤ 60 хв; у відповіді немає servings"},
    {"id": "R-05", "kind": "регресія", "check": "regression",
     "body": {"ingredients": ["яйця", "молоко", "борошно"], "max_time_minutes": 25},
     "expect": "3 різні рецепти, час ≤ 25 хв; у відповіді немає servings"},
]


def call(url, body):
    request = urllib.request.Request(
        url,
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
    except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
        status = 0
        payload = {"detail": f"Немає з'єднання: {error}"}
    return status, payload, round(time.perf_counter() - started, 1)


def recipe_problems(body, payload, require_servings, forbid_servings_key):
    """Повертає список порушень для відповіді з рецептами (порожній = усе гаразд)."""
    problems = []
    if not isinstance(payload, list) or len(payload) != 3:
        return ["не три рецепти"]
    names = [r.get("recipe_name", "").casefold() for r in payload]
    if len(set(names)) != 3:
        problems.append("назви повторюються")
    limit = body["max_time_minutes"]
    if any(r.get("cooking_time_minutes", 10**6) > limit for r in payload):
        problems.append(f"час понад {limit} хв")
    if require_servings and any(r.get("servings") != body.get("servings") for r in payload):
        problems.append("servings не збігається із запитом")
    if forbid_servings_key and any("servings" in r for r in payload):
        problems.append("у відповіді є servings (формат змінився)")
    diet = body.get("diet", "none")
    if diet != "none":
        for r in payload:
            hit = find_violations(diet, [r.get("recipe_name", ""), *r.get("ingredients", [])])
            if hit:
                problems.append(f"порушення дієти: {', '.join(hit)}")
                break
    if any(r.get("source") != "gemini" for r in payload):
        problems.append("source не gemini (запущено mock?)")
    return problems


def evaluate(example, status, payload, seconds):
    """Повертає (чи відповідає, список причин)."""
    check = example["check"]
    body = example["body"]
    problems = []

    if check == "http422":
        if status != 422:
            problems.append(f"очікувався HTTP 422, отримано {status}")
        return not problems, problems

    if status != 200:
        detail = payload.get("detail") if isinstance(payload, dict) else payload
        return False, [f"HTTP {status}: {detail}"]

    if seconds > MAX_SECONDS:
        problems.append(f"відповідь за {seconds} с (> {MAX_SECONDS} с)")

    if check == "empty":
        if payload != []:
            problems.append("очікувався порожній список")
    elif check == "recipes_or_empty":
        if payload != []:
            problems += recipe_problems(body, payload, "servings" in body, False)
    elif check == "recipes":
        problems += recipe_problems(body, payload, "servings" in body, False)
    elif check == "regression":
        problems += recipe_problems(body, payload, False, True)
    return not problems, problems


def short_result(status, payload):
    if status == 200 and isinstance(payload, list):
        if not payload:
            return "HTTP 200, порожній список"
        return "HTTP 200: " + "; ".join(
            f"{r.get('recipe_name')} ({r.get('cooking_time_minutes')} хв)" for r in payload
        )
    detail = payload.get("detail") if isinstance(payload, dict) else payload
    return f"HTTP {status}: {detail}"


def describe_input(body):
    parts = [", ".join(body["ingredients"]) if body["ingredients"] else "(порожньо)"]
    if len(body["ingredients"]) > 6:
        parts = [f"{len(body['ingredients'])} продуктів ({', '.join(body['ingredients'][:3])}…)"]
    parts.append(f"{body['max_time_minutes']} хв")
    if body.get("servings"):
        parts.append(f"{body['servings']} порц.")
    if body.get("diet", "none") != "none":
        parts.append(body["diet"])
    return "; ".join(parts)


def comma(value):
    return str(value).replace(".", ",")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=2, help="скільки разів запускати кожен приклад (2-3)")
    parser.add_argument("--url", default="http://127.0.0.1:8000/recipe")
    parser.add_argument("--model", default=None, help="назва моделі з backend/.env (для звіту)")
    parser.add_argument("--pause", type=float, default=1.5, help="пауза між запитами, с")
    args = parser.parse_args()

    results = []
    for example in EXAMPLES:
        runs = []
        print(f"{example['id']} [{example['kind']}] {describe_input(example['body'])}")
        for number in range(1, args.runs + 1):
            status, payload, seconds = call(args.url, example["body"])
            ok, problems = evaluate(example, status, payload, seconds)
            runs.append({"run": number, "http_status": status, "seconds": seconds,
                         "ok": ok, "problems": problems, "response": payload})
            print(f"  запуск {number}: HTTP {status}, {seconds} с -> "
                  f"{'відповідає' if ok else 'НЕ відповідає: ' + '; '.join(problems)}")
            time.sleep(args.pause)
        results.append({"example": example, "runs": runs})
        print()

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / "evaluation-lab7-results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown(results, args)
    print_summary(results)
    print(f"\nЗбережено: {DOCS_DIR / 'evaluation-lab7-results.json'}")
    print(f"Збережено: {DOCS_DIR / 'evaluation-lab7.md'}")


def rate(items):
    total = sum(len(i["runs"]) for i in items)
    good = sum(1 for i in items for r in i["runs"] if r["ok"])
    return good, total


def print_summary(results):
    metric = [i for i in results if i["example"]["kind"] in ("типовий", "граничний")]
    regress = [i for i in results if i["example"]["kind"] == "регресія"]
    incorrect = [i for i in results if i["example"]["kind"] == "некоректний"]
    for title, items in (("Метрика (типові + граничні)", metric),
                         ("Регресія (попередня функція)", regress),
                         ("Некоректні (окремо, не входять у метрику)", incorrect)):
        good, total = rate(items)
        print(f"{title}: {good}/{total} запусків відповідають")


def write_markdown(results, args):
    lines = ["# Fridgy: оцінка AI (Лаб. 7)", "",
             "Згенеровано скриптом `backend/scripts/evaluate_lab7.py`. Колонки «Фактично», «Час» і «Висновок» "
             "заповнено автоматично за реальними запусками; пояснення додаються вручну нижче.", ""]
    lines += ["## Контрольний приклад AI", "",
              "| № | Тип | Вхід | Очікувано / критерій | Фактично (запуск 1) | Час, с | Запусків відповідає | Висновок |",
              "|---|---|---|---|---|---|---|---|"]
    for item in results:
        ex, runs = item["example"], item["runs"]
        good = sum(1 for r in runs if r["ok"])
        first = runs[0]
        verdict = ("відповідає" if good == len(runs)
                   else "частково" if good else "не відповідає")
        fails = "; ".join(sorted({p for r in runs for p in r["problems"]}))
        actual = short_result(first["http_status"], first["response"]).replace("|", "/")
        if fails:
            actual += f" · порушення: {fails}".replace("|", "/")
        times = " / ".join(comma(r["seconds"]) for r in runs)
        lines.append(f"| {ex['id']} | {ex['kind']} | {describe_input(ex['body'])} | {ex['expect']} | "
                     f"{actual} | {times} | {good}/{len(runs)} | {verdict} |")
    lines += ["", "## Підсумок", ""]
    metric = [i for i in results if i["example"]["kind"] in ("типовий", "граничний")]
    regress = [i for i in results if i["example"]["kind"] == "регресія"]
    incorrect = [i for i in results if i["example"]["kind"] == "некоректний"]
    for title, items in (("Метрика правильності (типові + граничні, 8 прикладів)", metric),
                         ("Регресія: попередня функція (5 прикладів)", regress),
                         ("Некоректні входи (2 приклади, у метрику не входять)", incorrect)):
        good, total = rate(items)
        lines.append(f"- {title}: **{good} із {total}** запусків відповідають критерію.")
    lines += ["", "## Модель і параметри", "",
              f"- Модель: {args.model or 'див. GEMINI_MODEL у backend/.env'}; бібліотека google-genai, "
              "відповідь у форматі JSON за заданою схемою, max_output_tokens = 2400, thinking_level = low.",
              f"- Запусків кожного прикладу: {args.runs}; пауза між запитами {args.pause} с.",
              f"- Критерій часу: кожна відповідь ≤ {MAX_SECONDS} с.",
              "- Приклади A-01…A-08 перевіряють структуру, час, порції й дієту; A-09 та A-10 (некоректні) "
              "перевіряють реакцію на неприпустимий вхід і в метрику не входять.",
              "- Приклади R-01…R-05 повторюють попередню функцію (запит без порцій і дієти).",
              "- Перевірка дієти використовує те саме правило, що й сервер, тому не є незалежною.", ""]
    (DOCS_DIR / "evaluation-lab7.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
