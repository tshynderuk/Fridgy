# Fridgy — трасування інтеграції за кодом (Лаб. 7)

Схема складена **за фактичним кодом** (гілка після ЛР6, `main` @ db444d8), а не за задумом.
Архітектура: Android + власний backend (FastAPI); AI виконується на backend (Gemini).
Локальної моделі на пристрої **немає**; Firebase AI Logic і App Check **не використовуються**.

## 1. Шлях даних: від натискання кнопки до подальшої дії

| № | Крок | Файл / функція | Адреса, таймаут, обробка помилки | Перевірка входу |
|---|---|---|---|---|
| 1 | Введення продуктів, часу, порцій, дієти | `MainActivity.kt` → `FridgyStartScreen` (стан у `rememberSaveable`) | Кнопка неактивна, якщо пусті продукти/час або триває Loading | Лише «не пусто» |
| 2 | Натискання кнопки | `generateRecipe()` у `FridgyStartScreen` → `RecipeViewModel.findRecipe()` | Повторний виклик під час Loading ігнорується | 1–30 продуктів до 50 символів; час 5–180; порції 1–10 |
| 3 | Формування запиту | `RecipeRepository.getRecipe()` → `RecipeRequest` | — | `diet.apiValue` |
| 4 | HTTP-виклик | `FridgyApi.getRecipe()` (Retrofit), `RetrofitClient` | `BASE_URL = http://10.0.2.2:8000/` (**у коді**); connect 10 с, read/write 60 с | — |
| 5 | Прийом запиту | `backend/main.py` → `api/middleware.py` (X-Request-ID) → `api/routes.py::get_recipe` | 422 при некоректних полях | `api/schemas.py::RecipeRequest` (Pydantic) |
| 6 | Збирання залежностей | `api/dependencies.py::get_recipe_service`, `build_provider` (`AI_PROVIDER`) | Немає ключа → 503 | — |
| 7 | Бізнес-логіка | `services/recipe_service.py::suggest` | Таймаут AI **45 с** → 504 | — |
| 8 | AI-виклик | `infrastructure/providers/gemini_provider.py::generate`, `build_prompt` | Помилки SDK → доменні (503/429/504/502) | Відповідь у JSON-схемі |
| 9 | Перевірка результату | `RecipeService._validate`, `domain/diet.py` | `[]` → «немає результату»; порушення правил → 502 | 3 рецепти, назви, кроки, час, порції, дієта |
| 10 | Відповідь | `RecipeResponse.from_domain`, `api/error_handlers.py` | JSON або `{"detail": ...}` без stack trace | — |
| 11 | Обробка на Android | `RecipeViewModel.findRecipe()` (Gson → `List<RecipeResponse>`) | Помилки HTTP/таймаут/мережа → `Error`; `[]` → `NoResult`; не 3 → `Error` | Перевірка кількості |
| 12 | Збереження | `HistoryRepository.saveSuccessful()` (Room) | Помилка запису не ховає результат | Лише для успіху |
| 13 | Відображення | `MainActivity.kt`: `when (uiState)` → Idle / Loading / NoResult / Success (`RecipeCard`×3) / Error (+ «Спробувати ще раз») | — | — |
| 14 | Подальша дія | `HistoryScreens.kt`, `HistoryViewModel` (Flow з Room): список → деталі → видалення з підтвердженням | `NotFound`, якщо запис не читається | — |

## 2. Кроки без таймауту, без обробки помилки або без перевірки входу

| Знахідка | Де | Що це означає |
|---|---|---|
| Адреса сервера прописана в коді | `RetrofitClient.BASE_URL` | Інший пристрій/адресу не налаштувати без зміни коду |
| HTTP (cleartext) дозволено для **всього** застосунку | `AndroidManifest.xml`: `usesCleartextTraffic="true"` | Лаба вимагає дозволити HTTP лише для потрібної адреси |
| Невідомі помилки показують `e.message` | `RecipeViewModel`, останній `catch (e: Exception)` | Для некоректного JSON користувач може побачити технічний текст Gson (суперечить C5) |
| Помилки введення (порожні продукти, порції 11) показують кнопку «Спробувати ще раз» | `Error` у `MainActivity.kt` | Повтор без зміни введення безглуздий |
| Дозвіл `ACCESS_LOCAL_NETWORK` оголошено, але не запитується під час роботи | `AndroidManifest.xml` | На новіших версіях Android може знадобитися; на емуляторі API 35 перевірити |
| `GET /health` описано в API, але застосунок його не викликає | `FridgyApi.checkHealth` | Немає перевірки доступності перед запитом (не дефект, обмеження) |
| Помилка запису в історію мовчки ігнорується | `RecipeViewModel` | Відоме обмеження ЛР4; результат користувачеві показано |
| Відповідь AI не перевіряється на «непридатність» за змістом | `RecipeService` | Лише правила (кількість, час, порції, дієта); відоме обмеження |

## 3. Підозрювані дефекти (підтверджуються лише під час прогону на емуляторі)

| ID | Підозра | Severity (очікувана) |
|---|---|---|
| S1 | Технічний текст (Gson / виняток) у Error для некоректної відповіді | Major |
| S2 | Адреса в коді + HTTP для всіх хостів: запуск «за README» неповторюваний | Major |
| S3 | Кнопка «Спробувати ще раз» на помилці введення | Minor |
| S4 | README застарілий («сервер і API-ключі не потрібні»), немає опису запуску backend | Major (передача) |
| S5 | `ACCESS_LOCAL_NETWORK` не запитується під час роботи | невідомо, перевірити |
