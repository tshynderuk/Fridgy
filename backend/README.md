![img.png](img.png)# Fridgy backend

FastAPI-сервер, який приймає список продуктів і повертає три рецепти, згенеровані Google Gemini.

## Ендпоінти

- `GET /health` → `{"status":"ok"}`
- `POST /recipe` — тіло: `ingredients` (1–30 рядків), `max_time_minutes` (5–180), необов'язково `servings` (1–10) і `diet` (`none`, `vegetarian`, `vegan`, `lactose_free`).
  - 200 і три рецепти; 200 і `[]`, якщо придатних рецептів немає;
  - 422 — некоректні вхідні дані; 429 — квота Gemini; 502 — AI повернув непридатну відповідь; 503 — AI тимчасово недоступний; 504 — перевищено час очікування.

Контракт докладно: `../docs/api-contract.md`.

## Структура

`main.py` — точка входу. Уся логіка в пакеті `fridgy/`: `api/` (роутер, схеми, обробники помилок), `services/` (бізнес-правила й таймаут), `domain/` (моделі, перевірка дієти), `infrastructure/providers/` (`GeminiProvider`, `MockProvider`), `core/` (конфігурація).

## Налаштування

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

У `.env`: `GEMINI_API_KEY` (свій ключ з Google AI Studio), `GEMINI_MODEL`, `AI_TIMEOUT_S=45`, `AI_PROVIDER=gemini` або `mock`. Ключ не передавай у чаті й не коміть.

## Запуск

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Swagger: `http://127.0.0.1:8000/docs`. Для емулятора Android сервер видно як `http://10.0.2.2:8000/`.

## Тести й оцінка

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\evaluate_lab7.py --runs 2 --model <модель>
```

Тестам мережа й ключ не потрібні. Скрипт оцінки викликає працюючий сервер із `AI_PROVIDER=gemini`.

## Обмеження

Для постійного розгортання потрібні HTTPS, ключ у секретах хостингу, обмеження частоти запитів і захист від зловживань.
