r"""Лаб. 7: оновлює Knowledge Base (docs/*.md) блоками про фінальну версію.

Запуск (папка backend):
    .\.venv\Scripts\python.exe scripts\apply_kb_lab7.py

Скрипт безпечно запускати повторно: кожен блок додається один раз
(перевіряється мітка <!-- lab7 -->). Нічого, крім файлів у docs/, не змінює.
"""
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "docs"
MARK = "<!-- lab7 -->"

ARCHITECTURE = f"""
{MARK}
## 14. Фінальна архітектура та шлях даних (ЛР7)

![Фінальна архітектура Fridgy](img/architecture-lab7.png)

Джерело схеми: `architecture-lab7.mmd`. Повний покроковий шлях даних із файлами,
функціями, таймаутами та правилами перевірки: `integration-trace.md`.

```mermaid
flowchart LR
    subgraph AND["Android (Kotlin, Compose)"]
        UI["MainActivity: форма, стани, історія"] --> VM["RecipeViewModel"]
        VM --> CHK["checkRecipeInput"]
        VM --> NET["RecipeRepository + Retrofit<br/>BASE_URL з local.properties"]
        VM --> ERR["userMessageFor"]
        VM -->|"лише Success"| ROOM[("Room, схема v1")]
    end
    subgraph BE["Backend (FastAPI)"]
        API["api: routes, schemas"] --> SVC["RecipeService, таймаут 45 с"]
        SVC --> PROV["GeminiProvider / MockProvider"]
        SVC --> DIET["domain/diet.py"]
    end
    NET -->|"POST /recipe"| API
    PROV --> G["Google Gemini"]
    ENV[".env"] -.-> PROV
```

**Де виконується AI і чому.** AI (Google Gemini) викликається на власному backend
(`GeminiProvider`), а не на пристрої й не напряму з Android. Причини: ключ API лишається
лише в `backend/.env` і не потрапляє в APK чи Git; логіка перевірки результату (три рецепти,
час, порції, дієта) та `MockProvider` для тестів живуть в одному місці; модель можна змінити
без нової збірки застосунку. Firebase AI Logic і App Check не використовуються.

**Що змінилось в ЛР7 порівняно з ЛР6.**
- Адреса backend береться з `local.properties` (`fridgy.baseUrl`) через `BuildConfig`;
  HTTP без шифрування дозволено лише для `10.0.2.2`, `localhost`, `127.0.0.1`
  (`network_security_config.xml`).
- Помилки перетворюються на зрозумілі повідомлення (`ui/ErrorMessages.kt`); для помилок введення
  кнопки «Спробувати ще раз» немає (`RecipeUiState.Error.retryable`).
- Перевірка введення винесена в `ui/RecipeInput.kt` і покрита JVM-тестами.
- `RecipeService` повертає `servings` лише тоді, коли користувач його просив (виправлення BUG-06).
- Схема Room та API-контракт не змінювались.
"""

DECISIONS = f"""
{MARK}
## 35. Backend Address From local.properties (Lab 7)

Decision:
Адреса backend задається в `local.properties` (`fridgy.baseUrl`), за замовчуванням `http://10.0.2.2:8000/`, і потрапляє в код через `BuildConfig.BASE_URL`.

Reason:
Адреса більше не зашита в код; для телефона (`adb reverse`) або іншого середовища достатньо змінити один рядок і зібрати застосунок знову. `local.properties` не потрапляє в Git, у репозиторії лежить `local.properties.example`.

## 36. Cleartext HTTP Only for Local Addresses (Lab 7)

Decision:
Замість `usesCleartextTraffic="true"` для всього застосунку додано `network_security_config.xml`: HTTP дозволено лише для `10.0.2.2`, `localhost`, `127.0.0.1`, решта адрес потребує HTTPS.

Reason:
Локальний backend працює по HTTP, але глобальний дозвіл небезпечний для будь-якої іншої адреси.

## 37. User-Friendly Errors; Technical Details Only in the Log (Lab 7)

Decision:
`userMessageFor(Throwable)` повертає фіксований український текст за типом помилки (HTTP 422/429/503/504, таймаут, відсутність мережі, невалідна відповідь). Оригінал помилки пишеться лише в `Log.w` з тегом `FridgyRecipes`. Для помилок введення кнопки повтору немає.

Reason:
Користувач не повинен бачити стек викликів, текст SDK чи Gson; повторювати некоректний запит безглуздо.

## 38. Return servings Only When Requested (Lab 7, refines decision 34)

Decision:
`RecipeService` скидає `servings` у `None`, якщо користувач порцій не просив.

Reason:
Регресійна оцінка на живому Gemini показала, що модель сама заповнює `servings` навіть без запиту (R-01…R-05: 0 із 10). `response_model_exclude_none` з рішення №34 працював лише на `MockProvider`, бо там поле було `None`. Тепер правило виконується в сервісі для будь-якого провайдера, тест `test_lab7_service.py`.
"""

KNOWN_LIMITATIONS = f"""
{MARK}
## 14. Limitations of the Final Version (Lab 7)

- Free-tier Gemini can answer 429 (quota) or 503 (overload). During the evaluation one
  of 16 runs of the correctness set ended with 429 (example A-08). The user sees a clear
  message and the "Try again" button; there is no automatic retry or fallback model.
- Gemini is non-deterministic. The evaluation used 15 examples with 2 runs each
  (30 runs); successful runs do not prove that a failure cannot happen.
- Cooking time is the time stated by the model. It was not checked against real cooking
  (for example, 3-5 minute recipes in the boundary example A-07 look doubtful).
- The diet check is a list of known words and is the same rule as in the evaluation
  script, so the evaluation is not an independent diet check. Not medical advice.
- The functional checks were done on one emulator (Pixel 7, Android 15, API 35). A real phone,
  other Android versions and the `ACCESS_LOCAL_NETWORK` permission on newer Android were not checked.
- The variant of the "service failure" check with a removed Gemini key (HTTP 503 from the backend)
  was not run on the device; the 503 message is covered only by a JVM unit test.
- The backend runs locally over HTTP. There is no deployment, HTTPS, authentication or rate limiting.
- The APK is a debug build signed with a temporary key; there is no release signing.
- Android UI tests (Compose/Espresso) are not written; only JVM tests of the pure logic (19 tests).
- History records are stored only on the device; no backup or synchronisation.
"""

TESTING = f"""
{MARK}
## 10. Підсумкове тестування (ЛР7)

Середовище: емулятор Pixel 7, Android 15 (API 35); backend на `10.0.2.2:8000`, Gemini,
модель `gemini-3.5-flash-lite`. Повні таблиці: `functional-tests.md` (10 перевірок),
`evaluation-lab7.md` (оцінка AI), `issue-tracker.md` (дефекти).

| Що | Результат |
|---|---|
| Backend, `python -m pytest -q` | 124 passed (122 з ЛР6 + 2 нових: `test_lab7_service.py`) |
| Android JVM-тести | 19 passed (`RecipeInputTest`, `ErrorMessagesTest`, `InputSummaryTest`) |
| Функціональні перевірки FT-01…FT-10 | Усі пройдено (див. застереження в `functional-tests.md`) |
| Оцінка AI: типові + граничні (8 прикладів × 2 запуски) | 16 із 16 (перший запуск), 15 із 16 (повторний; один 429 від Gemini) |
| Регресія попередньої функції (5 прикладів × 2) | 0 із 10 до виправлення BUG-06, 10 із 10 після |
| Некоректні входи (2 приклади × 2, окремо) | 4 із 4 в обох запусках |

Знайдено й виправлено шість дефектів BUG-01…BUG-06 (`issue-tracker.md`).
Найцінніша знахідка: BUG-06 виявила лише регресійна оцінка на живому Gemini, бо автотести
працювали на `MockProvider`.
"""

CHANGELOG_ENTRY = f"""
{MARK}
## Lab 7 — Final integration, testing and demo (2026-12-01)

### Added
- `local.properties.example`, `network_security_config.xml`, new `README.md` and `backend/README.md`.
- `ui/RecipeInput.kt` (input checks), `ui/ErrorMessages.kt` (user-friendly errors),
  `data/InputSummary.kt`; 19 JVM tests (`RecipeInputTest`, `ErrorMessagesTest`, `InputSummaryTest`).
- `backend/scripts/evaluate_lab7.py` (15 examples: 6 typical, 2 boundary, 2 incorrect,
  5 regression, 2 runs each), `backend/tests/test_lab7_service.py`.
- Docs: `final-scenario.md`, `integration-trace.md`, `functional-tests.md`,
  `issue-tracker.md`, `evaluation-lab7.md`, `architecture-lab7.mmd`.

### Changed
- Backend address is read from `local.properties` (`BuildConfig.BASE_URL`).
- HTTP allowed only for `10.0.2.2`, `localhost`, `127.0.0.1`.
- No technical error text for the user; no "Try again" button for input errors.
- `RecipeService` returns `servings` only when the user requested it.

### Fixed
- BUG-01…BUG-06 (see `issue-tracker.md`).

### Not changed
- API contract (GET /health, POST /recipe), Room schema (v1), AI model choice logic.
"""

REQUIREMENTS = f"""
{MARK}
## Лаб. 7: критерії приймання фінальної версії

Основний сценарій і п'ять критеріїв C1–C5 описано в `final-scenario.md`
(успіх із реальним AI, «немає результату», збій і відновлення без перезапуску,
історія після перезапуску, відсутність технічного тексту). Результати перевірки:
`functional-tests.md`. Вимоги до AI-функції ЛР6 (пп. 16–21) перевірено повторно
на 15 прикладах (`evaluation-lab7.md`).
"""

API_CONTRACT = f"""
{MARK}
## Уточнення контракту (ЛР7)

- Поле `servings` у відповіді з'являється **лише** тоді, коли `servings` було в запиті
  (раніше це гарантувалось тільки для `MockProvider`; з ЛР7 правило виконує `RecipeService`).
- Контракт запиту, коди 200/422/429/502/503/504 і формат помилок не змінились.
- Android показує користувачу фіксовані повідомлення за кодом (див. `ui/ErrorMessages.kt`),
  а не текст відповіді сервера.
"""

ANALYSIS = f"""
{MARK}
## Аналіз оцінки (ЛР7)

### Що перевірялось
Приклади A-01…A-08 (6 типових, 2 граничних) перевіряють структуру (рівно три різні рецепти),
час (≤ ліміту), порції (= запиту) і дієту (за правилом `domain/diet.py`), а також час відповіді ≤ 60 с.
A-09 (нехарчові продукти) і A-10 (порожній список) — некоректні входи; в метрику правильності
вони **не входять**. R-01…R-05 — регресія: той самий запит без порцій і дієти, як до ЛР6.

### Результати двох запусків (модель `gemini-3.5-flash-lite`, 2 запуски на приклад)
| Набір | Запуск 1 (до виправлення BUG-06) | Запуск 2 (після виправлення) |
|---|---|---|
| Типові + граничні (8 × 2 = 16) | 16 із 16 | 15 із 16 (A-08, запуск 2: HTTP 429 від Gemini) |
| Регресія (5 × 2 = 10) | 0 із 10 | 10 із 10 |
| Некоректні (2 × 2 = 4, окремо) | 4 із 4 | 4 із 4 |

Час відповіді для успішних запитів: 1,7–3,2 с; для відмови «немає результату» 0,5–0,7 с.

### Знайдений дефект
У першому запуску всі п'ять регресійних прикладів «не відповідали»: у відповіді на запит без порцій
був `servings` (у R-01 — число 2). Причина: у схемі для Gemini поле є завжди, модель заповнювала його
сама, а провайдер передавав далі. Автотести ЛР6 цього не виявили, бо працюють на `MockProvider`.
Виправлення в `RecipeService`, тест `test_lab7_service.py`, повторний запуск дав 10 із 10.

### Що оцінка НЕ доводить
1. **Мало прикладів і запусків.** 10 прикладів + 5 регресійних, по 2 запуски. Це перевірка
   механізму, а не статистика. Gemini недетермінований: успішні запуски не доводять відсутності збоїв.
2. **429 не є помилкою якості.** Невдача A-08 спричинена лімітом безкоштовного рівня, а не
   рецептом. Але вона показує, що на безкоштовному рівні відповідь не гарантована.
3. **Перевірка дієти не незалежна.** Скрипт використовує те саме правило, що й сервер: слово, якого немає
   в списку, пропустять обидві перевірки. Це не медична порада.
4. **Час приготування** — це число від моделі. Реальність 3–5-хвилинних рецептів (A-07) не перевірялась.
5. **Смак, поживність і безпека страв** не оцінювались; перевірялась лише структура та правила.
6. **Приклад «нехарчові продукти»** один набір. Те, що AI повернув порожній список для
   «пластилін, цвях, мило», не означає, що він завжди розпізнає неїстівне.
7. **Одна модель** (`gemini-3.5-flash-lite`), синтетичні запити, без користувачів. Інша модель
   або інший день можуть дати інший результат.
8. **Регресія перевіряє формат** (кількість рецептів, час, відсутність `servings`), а не однаковість рецептів:
   рецепти щоразу інші.
"""

TARGETS = [
    ("architecture.md", ARCHITECTURE, "append"),
    ("decisions.md", DECISIONS, "append"),
    ("known-limitations.md", KNOWN_LIMITATIONS, "append"),
    ("testing.md", TESTING, "append"),
    ("requirements.md", REQUIREMENTS, "append"),
    ("api-contract.md", API_CONTRACT, "append"),
    ("evaluation-lab7.md", ANALYSIS, "append"),
    ("changelog.md", CHANGELOG_ENTRY, "after_title"),
]


def apply(name, block, mode):
    path = DOCS / name
    if not path.exists():
        print(f"ПРОПУЩЕНО (файлу немає): {name}")
        return
    text = path.read_text(encoding="utf-8")
    if MARK in text:
        print(f"вже оновлено: {name}")
        return
    if mode == "after_title":
        head, _, rest = text.partition("\n")
        new = head + "\n" + block + rest
    else:
        new = text.rstrip("\n") + "\n" + block
    path.write_text(new, encoding="utf-8")
    print(f"оновлено: {name}")


def main():
    for name, block, mode in TARGETS:
        apply(name, block, mode)


if __name__ == "__main__":
    main()
