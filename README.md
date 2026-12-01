# 🥑 Fridgy

**Fridgy** — мобільний AI-помічник: користувач вводить продукти, які є вдома, час на приготування, кількість порцій і дієту, а застосунок пропонує три рецепти. Рецепти генерує Google Gemini через власний backend; успішні результати зберігаються в історії на пристрої.

> Навчальний проєкт (Лаб. 1–7, Львівська політехніка). Версія: `1.0-lab7`, git-тег `lab7-final`.

## Що вміє застосунок

- ввід продуктів (до 30), часу (5–180 хв), порцій (1–10) і дієти (без обмежень, вегетаріанська, веганська, без лактози);
- три різні рецепти за запитом (AI на backend);
- окремий стан «Немає придатних рецептів» для нехарчових або нереальних наборів;
- зрозумілі повідомлення про помилки та кнопка «Спробувати ще раз»;
- історія рецептів (Room): перегляд, видалення одного запису або всієї історії з підтвердженням.

## Архітектура коротко

```
Android (Compose, ViewModel, Retrofit)  --HTTP-->  FastAPI backend  -->  Google Gemini
        |                                              |
   Room (історія)                                .env (ключ тільки тут)
```

- AI виконується **на власному backend**, а не на пристрої й не напряму з Android. Ключ Gemini є лише в `backend/.env` і ніколи не потрапляє в застосунок чи Git.
- Детальніше: `docs/architecture.md`, `docs/api-contract.md`, `docs/decisions.md`.

## Вимоги

| Що | Версія |
|---|---|
| Android Studio | поточна стабільна (проєкт зібрано з AGP 9.4.1) |
| Android Emulator | Pixel 7, Android 15 (API 35) |
| JDK | той, що йде з Android Studio |
| Python | 3.11 або новіший |
| Ключ Gemini | безкоштовний, з [Google AI Studio](https://aistudio.google.com/app/apikey) |

## Швидкий старт

### 1. Backend

У PowerShell, у папці `backend`:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

У `.env` заміни `PASTE_YOUR_GEMINI_API_KEY_HERE` на свій ключ і вкажи модель (`GEMINI_MODEL`). Файл `.env` у Git не потрапляє.

Запуск:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Перевірка: у браузері `http://127.0.0.1:8000/health` має показати `{"status":"ok"}`. Swagger: `http://127.0.0.1:8000/docs`.

**Режим без ключа (демо та тести).** У `.env` постав `AI_PROVIDER=mock`, перезапусти сервер: він віддає три тестові рецепти з `"source": "mock"`, без мережі й ключа.

### 2. Android

1. Відкрий папку проєкту в Android Studio, дочекайся Gradle Sync.
2. Скопіюй `local.properties.example` у `local.properties` (поруч із `settings.gradle.kts`). Android Studio сама дописує в цей файл `sdk.dir`; якщо він уже є, просто додай рядок `fridgy.baseUrl=http://10.0.2.2:8000/`.
3. Запусти емулятор Pixel 7 (API 35) і натисни **Run ▶**.

Адреса backend задається в `local.properties` (`fridgy.baseUrl`). Для емулятора це `http://10.0.2.2:8000/` (так емулятор бачить `localhost` комп'ютера). Для фізичного телефону через USB: `adb reverse tcp:8000 tcp:8000` і `fridgy.baseUrl=http://127.0.0.1:8000/`. Після зміни адреси потрібна нова збірка.

HTTP без шифрування дозволений лише для `10.0.2.2`, `localhost` і `127.0.0.1` (`network_security_config.xml`); для будь-якої іншої адреси потрібен HTTPS.

### 3. Збірка й установка debug-APK

У папці проєкту:

```powershell
.\gradlew.bat assembleDebug
adb install -r app\build\outputs\apk\debug\app-debug.apk
```

APK лежить у `app\build\outputs\apk\debug\app-debug.apk`. Це debug-збірка, підписана тимчасовим ключем; ключів API в ній немає.

## Як перевірити, що все працює

1. Запусти backend, потім застосунок на емуляторі.
2. Введи `курка, рис, вершки, печериці`, 40 хв, 2 порції → натисни «Запропонуй 3 страви». Очікується три рецепти, у кожного час ≤ 40 хв і 2 порції.
3. Введи `пластилін, цвях, мило` → «Немає придатних рецептів», запису в історії немає.
4. Зупини backend, повтори запит → «Немає з'єднання…» і кнопка «Спробувати ще раз». Запусти backend знову й натисни кнопку: застосунок працює без перезапуску.
5. Відкрий «📖 Історія рецептів», закрий застосунок повністю й відкрий знову: записи на місці.

Повна таблиця перевірок: `docs/functional-tests.md`. Оцінка AI: `docs/evaluation-lab7.md`. Журнал дефектів: `docs/issue-tracker.md`.

## Тести

```powershell
# backend (папка backend; мережа й ключ не потрібні)
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q

# Android, JVM-тести (папка проєкту)
.\gradlew.bat testDebugUnitTest
```

Оцінка AI на живому Gemini (backend має працювати з `AI_PROVIDER=gemini`):

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_lab7.py --runs 2 --model <назва моделі з .env>
```

## Налаштування

| Змінна | Де | Призначення |
|---|---|---|
| `GEMINI_API_KEY` | `backend/.env` | ключ Gemini (обов'язковий для `AI_PROVIDER=gemini`) |
| `GEMINI_MODEL` | `backend/.env` | назва моделі Gemini |
| `AI_TIMEOUT_S` | `backend/.env` | ліміт очікування AI, с (45; Android чекає до 60 с) |
| `AI_PROVIDER` | `backend/.env` | `gemini` або `mock` |
| `fridgy.baseUrl` | `local.properties` | адреса backend для Android |

Приклади без секретів: `backend/.env.example`, `local.properties.example`.

## Відомі обмеження

- Безкоштовний рівень Gemini інколи відповідає 503 (перевантаження) або 429 (квота); застосунок показує зрозуміле повідомлення, повтор допомагає не завжди одразу.
- Gemini недетермінований: той самий запит може дати різні рецепти. Оцінка на невеликому наборі не доводить відсутності збоїв.
- Перевірка дієти використовує список відомих слів; це не медична порада й не гарантія для алергій.
- Реальний час приготування й смак не перевірялись, лише заявлений моделлю час.
- Історія рецептів зберігається лише на пристрої, без синхронізації та резервного копіювання.
- Backend запускається локально; розгортання на сервері, HTTPS, автентифікація й обмеження частоти запитів не реалізовані.
- Debug-збірка; release-підпис не налаштовано.

Повніше: `docs/known-limitations.md`.

## Безпека

- `.env`, `local.properties`, `google-services.json` та ключі виключені через `.gitignore`.
- У застосунку немає ключів; журнали й скриншоти для звітів роби без секретів.
- Для перевірок використовуються вигадані (синтетичні) набори продуктів.
- Застосунок не показує користувачу технічний текст помилок (стек викликів, повідомлення SDK/Gson); подробиці лише в журналі `logcat` (тег `FridgyRecipes`) і журналі backend (з `X-Request-ID`).

## Документація

Усі технічні документи (вимоги, архітектура, контракт API, рішення, тестування, зміни) — в папці `docs/`.
