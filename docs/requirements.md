
# Fridgy — Project Requirements

## 1. Project Purpose

Fridgy is an AI-powered Android application
that generates recipes using ingredients
available to the user.

The application helps users decide what to cook
while considering their available ingredients
and maximum cooking time.

## 2. Functional Requirements

### FR-01: Ingredient Input

Status: IMPLEMENTED

The user must be able to enter available ingredients.

Requirements:
- At least 1 ingredient.
- Maximum 30 ingredients.
- Maximum 50 characters per ingredient.
- Empty ingredients must be rejected.
- Duplicate ingredients are removed by backend.
- Ingredient names are normalized.

### FR-02: Cooking Time Input

Status: IMPLEMENTED

The user must specify the maximum cooking time.

Requirements:
- Minimum: 5 minutes.
- Maximum: 180 minutes.
- The value must be an integer.
- Invalid values must be rejected.

### FR-03: AI Recipe Generation

Status: IMPLEMENTED

The application must generate recipes using
the ingredients provided by the user.

Each generated recipe must contain:
- Recipe name.
- Cooking time.
- Ingredients with approximate quantities.
- Cooking instructions.
- AI source.

One API request returns exactly three recipes
(see FR-09).

### FR-04: Cooking Time Validation

Status: IMPLEMENTED

The maximum cooking time must be passed
to the Gemini model.

Backend must validate the returned cooking time.

A recipe whose reported cooking time exceeds
the user's limit must be rejected.

Note:
This is validation of the AI-reported time,
not measurement of actual cooking duration.

### FR-05: Recipe Presentation

Status: IMPLEMENTED

The Android application must display
the received recipes.

Each recipe contains:
- Recipe name.
- Cooking time.
- Ingredient list.
- Cooking instructions.

### FR-06: UI State Management

Status: IMPLEMENTED

The application must support five UI states:

- Idle.
- Loading.
- Success.
- NoResult (Lab 6).
- Error.

State management uses StateFlow
and RecipeUiState.

### FR-07: Backend Communication

Status: IMPLEMENTED

Android communicates with FastAPI
through Retrofit.

Required endpoints:

- GET /health
- POST /recipe

Data exchange uses JSON.

### FR-08: Error Handling

Status: IMPLEMENTED

The application must handle:
- Network connection errors.
- HTTP errors.
- AI timeout.
- AI service unavailability.
- Invalid AI responses.

The user must receive understandable
error messages.

### FR-09: Multiple Recipe Suggestions

Status: IMPLEMENTED

The application generates
three different recipe suggestions
from the same ingredient list.

Each suggestion must:
- Have a different recipe name.
- Include ingredients.
- Include cooking instructions.
- Respect the maximum cooking time.

### FR-10: Local History Storage

Status: IMPLEMENTED

The application must store every successfully
received and validated result locally.

Requirements:
- A record contains a local identifier, the date and time,
  a short summary of the input, the result and the status.
- The result is saved only after the response is validated
  (exactly three recipes received).
- Backend errors, network errors and incomplete responses
  must not create a record.
- Each new request creates a new record.
  Existing records are never overwritten.
- Records remain available after the application
  is fully closed and started again.

### FR-11: History List

Status: IMPLEMENTED

The application must show the saved records
in reverse chronological order (newest first).

Requirements:
- A loading state is shown while the list is being read.
- An empty history shows an understandable message.
- Each item shows the date, the ingredients,
  the time limit and the names of the dishes.

### FR-12: History Details

Status: IMPLEMENTED

The user must be able to open a saved record
and see its input and its three recipes.

Requirements:
- The screen clearly marks the result as saved
  (with the date), not as a new AI run.

### FR-13: History Deletion

Status: IMPLEMENTED

The user must be able to delete a single record
or clear the whole history.

Requirements:
- Both actions require confirmation.
- A deleted record does not return after restart.

### FR-14: Number of Servings (Lab 6)

Status: IMPLEMENTED

The user may specify for how many people to cook.

Requirements:
- The field is optional. Allowed values: integers from 1 to 10.
- If the field is omitted, the behaviour is the same as before Lab 6.
- The number of servings is passed to the AI.
- Each returned recipe contains the field `servings`;
  the value must equal the requested number.
- Invalid values (0, negative, above 10, not an integer)
  must be rejected with a clear validation error.

Risk covered: recipes do not match the real number of people
(wrong quantities of ingredients).

### FR-15: Dietary Restriction (Lab 6)

Status: IMPLEMENTED

The user may choose a dietary restriction.

Requirements:
- Allowed values: `none` (default), `vegetarian`, `vegan`, `lactose_free`.
- Any other value must be rejected with a clear validation error.
- The restriction is passed to the AI as an instruction.
- The backend additionally checks every ingredient of every
  recipe against a list of forbidden words for the chosen restriction
  (for example meat and fish for `vegetarian`, dairy for `lactose_free`).
- A recipe that violates the restriction is not shown to the user:
  the response is treated as an invalid AI response (HTTP 502).

Risk covered: the AI ignores the restriction
(health and trust risk).

Note: the rule-based check is a safety net, not a guarantee.
It catches known words only (see known limitations).

### FR-16: No Suitable Result (Lab 6)

Status: IMPLEMENTED

The application must distinguish "no suitable result"
from an error.

Requirements:
- If the ingredients are not food, or no recipe can satisfy
  the time limit and the restriction, the AI is instructed
  to return an empty list of recipes.
- The backend then returns HTTP 200 with an empty list `[]`.
  This is not an error: the request was understood, there is just
  nothing suitable to cook. (HTTP 422 is not used, because FastAPI
  already uses 422 for input validation errors.)
- Android shows a separate "no result" state with a hint
  to change the ingredients, and does not show a retry loop.
- A "no result" response is never saved to the local history.

Risk covered: the AI invents unsafe or absurd "recipes"
from non-food items (baseline example 5).

### FR-17: Data Sent to the AI Service (Lab 6)

Status: IMPLEMENTED

Only the data required for the task is sent to Gemini:
- the list of ingredients;
- the maximum cooking time;
- the number of servings;
- the dietary restriction.

The following is never sent: names, notes, device identifiers,
API keys, history records or any other personal data.
The AI runs on the backend (FastAPI), so no key is stored on the device.

## 3. Non-Functional Requirements

### NFR-01: Performance

The application must perform network
operations asynchronously.

Android uses Kotlin Coroutines.

Backend uses asynchronous Gemini requests.

### NFR-02: Reliability

The application must not crash
when the backend is unavailable.

Errors must be handled gracefully.

A failure to write to the local history
must not hide recipes from the user.

### NFR-03: Security

- Gemini API key must remain on backend.
- Secrets must not be stored in Android source code.
- Environment variables are used for backend configuration.
- Sensitive information must not be committed to Git.
- API keys, tokens and technical error messages
  are never written to the local history.

### NFR-04: Maintainability

The application uses separate components
for UI state management, data access
and network communication.

The local storage follows the chain
DAO -> Repository -> ViewModel -> Screen.
Screens do not access the database directly.

Backend and Android responsibilities
must remain separated.

### NFR-05: Compatibility

The Android application is tested
using Pixel 7 API 35 emulator
with Android 15.

### NFR-06: Data Privacy

The history is stored only on the user's device.
The user can delete a single record
or the whole history from the application.

### NFR-07: Waiting Time Limits (Lab 6)

- The backend limits the AI call to 45 seconds.
- The Android client explicitly waits up to 60 seconds
  (before Lab 6 the client used the default OkHttp timeout of 10 seconds,
  which is shorter than a typical Gemini response).
- The backend timeout must be shorter than the client timeout,
  so the user sees the real reason ("AI is slow") instead of
  a misleading "no connection" message.
- A timeout ends in the "error" state with a retry button.

### NFR-08: Controlled Handling of Configuration Errors (Lab 6)

- A configuration problem (missing key, quota or access error)
  ends in a controlled error message.
- Such errors must not cause automatic endless retries.
  The user decides whether to press "Retry".

## 4. Current Implementation Status

| Feature | Status |
|---|---|
| Ingredient input | Implemented |
| Cooking time input | Implemented |
| Input validation | Implemented |
| Gemini integration | Implemented |
| Recipe generation | Implemented |
| Time validation | Implemented |
| Recipe presentation | Implemented |
| Loading and error states | Implemented |
| Backend connection | Implemented |
| Multiple recipes | Implemented |
| Local recipe history (Room) | Implemented |
| History list and details | Implemented |
| History deletion with confirmation | Implemented |
| Number of servings (Lab 6) | Implemented |
| Dietary restriction (Lab 6) | Implemented |
| "No suitable result" state (Lab 6) | Implemented |
| Consistent timeouts backend < client (Lab 6) | Implemented |
| Offline requests with "pending" status | Not implemented |
| Favorite recipes | Not implemented |
| Camera recognition | Not implemented |
| User authentication | Not implemented |

## 5. Acceptance Criteria

The current MVP is considered functional
when the following conditions are satisfied:

1. User can enter available ingredients.
2. User can specify cooking time.
3. Invalid input is rejected.
4. Backend receives a valid JSON request.
5. Gemini generates three structured recipes.
6. Backend validates the AI response.
7. Cooking time does not exceed the requested limit.
8. Android displays the generated recipes.
9. Application handles server errors.
10. A successful result appears in the history.
11. Two different requests produce two records, the newer one on top.
12. Saved records remain after a full restart of the application.
13. A backend error does not create a history record.
14. A deleted record does not return after restart.
15. Existing functionality remains operational
    after future modifications.

Lab 6 acceptance criteria (checked on the 5 control examples
described in `docs/evaluation.md`):

16. In 4 of 4 food examples the response contains exactly three
    different recipes and the time does not exceed the limit.
17. In 4 of 4 food examples the field `servings` of every recipe
    equals the requested number.
18. In 3 of 3 examples with a dietary restriction no recipe
    contains a forbidden ingredient (rule-based check).
19. For the non-food example the backend returns an empty list
    (HTTP 200, `[]`), Android shows the "no result" state,
    the application does not crash and nothing is saved to history.
20. Every response arrives within 60 seconds.
21. A request without servings and restriction behaves as before Lab 6,
    and all previous automated tests remain green (regression).

## 6. Future Development

Planned improvements:

- Offline requests with "pending" status (advanced level of Lab 4).
- Improved cooking time accuracy.
- Favorite recipes.
- More dietary restrictions and an independent allergen check.
- More advanced recipe presentation.
- Undo for deletion and filtering history by date.

<!-- lab7 -->
## Лаб. 7: критерії приймання фінальної версії

Основний сценарій і п'ять критеріїв C1–C5 описано в `final-scenario.md`
(успіх із реальним AI, «немає результату», збій і відновлення без перезапуску,
історія після перезапуску, відсутність технічного тексту). Результати перевірки:
`functional-tests.md`. Вимоги до AI-функції ЛР6 (пп. 16–21) перевірено повторно
на 15 прикладах (`evaluation-lab7.md`).
