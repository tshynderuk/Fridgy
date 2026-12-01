# Fridgy — Lab 6 implementation plan (no code)

Variant A: extend the existing AI function (recipes).
Branch: `lab-6-ai-development`. Baseline: `b832a84`.

## 1. Where the AI runs and why

The AI call stays on the **own backend (FastAPI)**, provider Gemini through
`google-genai`. Firebase AI Logic is not used.

Why:
- the API key stays on the server and never reaches the device;
- the architecture from Lab 5 (`RecipeProvider`, `RecipeService`) is reused;
- new logic is covered by automated tests with `MockProvider`
  without network and without a key;
- no Firebase App Check setup (a known source of 403 errors).

## 2. Data flow

```
Android screen (products, time, servings, diet)
  -> RecipeViewModel (validation, states)
  -> RecipeRepository -> Retrofit (POST /recipe, timeout 60 s)
  -> FastAPI router -> RecipeRequest (Pydantic validation)
  -> RecipeService.suggest (timeout 45 s)
  -> RecipeProvider.generate (GeminiProvider | MockProvider)
  -> Gemini (JSON schema)
  -> RecipeService validation (3 recipes, time, servings, diet rules)
  -> JSON response -> Android states
```

Data preparation (request, prompt) -> AI call (provider) ->
result transformation and checks (service) -> display (Android).

## 3. API contract changes (backward compatible)

Request `POST /recipe`:

| Field | Type | Rule |
|---|---|---|
| `ingredients` | list of strings | as before |
| `max_time_minutes` | int 5..180 | as before |
| `servings` | int 1..10, optional | new |
| `diet` | `none` / `vegetarian` / `vegan` / `lactose_free`, default `none` | new |

Response: list of recipes. New optional field `servings`.
New case: an empty list `[]` means "no suitable result" (HTTP 200).
A request without `servings` and `diet` behaves as before.

## 4. Files

### Backend (`backend/`)

| File | Change |
|---|---|
| `fridgy/domain/models.py` | `RecipeQuery` gets `servings: int \| None`, `diet: str`; `Recipe` gets `servings: int \| None` |
| `fridgy/domain/diet.py` (new) | forbidden words per diet; function that checks a recipe |
| `fridgy/api/schemas.py` | `servings`, `diet` in `RecipeRequest`; `servings` in `RecipeResponse` |
| `fridgy/infrastructure/providers/gemini_provider.py` | prompt uses servings and diet (replaces fixed "1-2 servings"); rule "if products are not food return an empty list"; `servings` in the schema; empty list is allowed |
| `fridgy/infrastructure/providers/mock_provider.py` | respects servings; returns `[]` for non-food test input |
| `fridgy/services/recipe_service.py` | empty list -> "no result"; checks servings and diet |
| `fridgy/core/config.py` | default `AI_TIMEOUT_S` 180 -> 45 |
| `.env.example` | document `AI_TIMEOUT_S` |
| `tests/` | new tests (see section 6) |

Diet check is word-start matching, not substring matching, to avoid false
positives (for example `риб` must not match `гриби`).

### Android (`app/src/main/java/com/example/fridgy/`)

| File | Change |
|---|---|
| `data/RecipeRequest.kt` | `servings`, `diet` |
| `data/RecipeResponse.kt` | optional `servings` (old history records still load) |
| `data/RecipeRepository.kt`, `network/FridgyApi.kt` | pass new fields |
| `network/RetrofitClient.kt` | explicit OkHttp timeouts (connect 10 s, read/write 60 s) |
| `ui/RecipeViewModel.kt` | new state `NoResult`; empty list -> `NoResult`; never saved to history |
| `MainActivity.kt` | servings field, diet chips, "no result" card with hint |
| `data/HistoryRepository.kt` | summary text includes servings and diet |

## 5. Database

**No change of the Room schema, no migration.** Servings and diet are added
to the existing text field `inputSummary`; recipes are already stored as JSON,
and the new `servings` field is optional, so old records still open.

## 6. States, timeouts, tests

### UI states

| State | What the user sees |
|---|---|
| Idle | form |
| Loading | button disabled, "Generating..." |
| Success | three recipes, saved to history |
| NoResult | "No suitable recipes. Change the products or the restriction." No retry loop, not saved |
| Error | clear message + "Try again" button |

### Timeouts and retries

- Backend: 45 s for the AI call (error 504 with a clear message).
- Android: 60 s read timeout, so the real reason is shown.
  Before Lab 6 the client used the default OkHttp timeout (10 s),
  which explains the misleading "No connection" message on slower AI responses.
- Configuration errors (no key, quota) end in a controlled error;
  nothing retries automatically.

### Tests (all run on `MockProvider`, no network)

- schema: servings 1..10, invalid diet, default values;
- service: empty list -> no result; servings mismatch; forbidden ingredient per diet;
  no false positive on "гриби";
- API: request without new fields works as before (regression);
  empty list returns 200 `[]`;
- provider: prompt contains servings and diet; non-food instruction is present.

Before and after each step: `git diff` -> build -> tests -> commit.
Regression: all 65 existing tests stay green.

## 7. Implementation steps (Task 4)

1. Backend: models, schemas, diet check, service, providers, config, tests.
2. Android: request fields, timeouts, states, UI, history summary.
3. Documentation: README, `ai-component.md`, `api-contract.md`, data flow scheme.

## 8. Risks and limitations (to be confirmed after the evaluation)

- Gemini may return an empty list for a valid request, or may ignore
  the non-food instruction. Checked on the control examples only.
- The diet check works by known words; unusual ingredient names can pass.
- Gemini overload (503/429) is outside the control of the code.
