
# Fridgy — Known Limitations

## 1. General Limitations

Fridgy is currently an MVP (Minimum Viable Product).

The application supports recipe generation using products entered by the user and a maximum cooking time, and keeps a local history of successful results.

The current implementation does not include all planned features.

## 2. AI Limitations

- One API request generates three recipes.
- AI-generated recipes may vary in quality.
- Recipe generation depends on Google Gemini availability and daily quota.
- Gemini may return 429 (quota) or 503 (high demand); these errors are temporary.
- AI response time may vary.
- The model may occasionally return an invalid response.
- Recipe recommendations are generated dynamically and are not retrieved from a verified recipe database.

## 3. Cooking Time Limitations

- Cooking time is estimated by Gemini.
- Backend checks that the returned time does not exceed the user's limit.
- The application does not measure actual cooking duration.
- The system does not independently verify the real-world preparation time.

Important:
The time validation checks the value returned by AI. It does not guarantee that the dish can actually be prepared within that duration.

## 4. Ingredient Limitations

Current input restrictions:

- Minimum: 1 product.
- Maximum: 30 products.
- Maximum product name length: 50 characters.

The Android ViewModel splits the entered ingredient text using commas.

Backend removes duplicate products and normalizes whitespace.

The backend prompt instructs Gemini to use the provided products as the main ingredients.

However, backend does not independently verify that every ingredient in the generated recipe exists in the user's original list.

## 5. Response Limitations

The current RecipeResponse (one recipe) contains:

- recipe_name
- cooking_time_minutes
- ingredients
- instructions
- source

POST /recipe returns a list of exactly three RecipeResponse objects.

There is no confirmed support for:
- Nutritional information.
- Calorie calculation.
- Dietary classification of products by meaning (only a word-based check for the chosen restriction, see section 13).
- Allergen detection.
- Recipe images.
- Ingredient substitution recommendations.

## 6. Backend Limitations

- Backend currently runs on a local development server.
- Android Emulator uses 10.0.2.2 to access the host computer.
- Gemini API requires an internet connection.
- Gemini API may return 429, 503 or other errors.
- AI generation may exceed the configured timeout.

## 7. Android Limitations

The reviewed Android implementation includes:

- Loading, success and error states.
- Manual ingredient input.
- Manual cooking time input.
- Display of three recipe cards.
- Local history, history details and deletion (see section 8).

RecipeUiState.Success stores a list of recipes (List<RecipeResponse>).

Screen switching (main / history / details) is implemented with a simple state variable, not with the Navigation library.

## 8. Local History Limitations (Lab 4)

Stored per record: local id, date and time, a short summary of the input (up to 150 characters), the time limit, the names of the dishes, the full result as JSON, the status.

Deliberately not stored:
- API keys, tokens and other secrets.
- Backend errors and technical error messages.
- Incomplete or invalid AI responses.
- Requests that did not produce a result.

Limitations:
- The history exists only on the device. There is no synchronization between devices.
- Uninstalling the application removes the history.
- The full result is stored as JSON produced by Gson from RecipeResponse. Renaming or removing fields in RecipeResponse may make old records unreadable. In that case the details screen shows a "record not found or cannot be read" message.
- If saving to the local database fails, the error is not shown to the user: the recipes are still displayed, but no history record is created.
- The database schema has version 1 and no migrations. A future schema change requires a Room Migration or an explicitly documented destructive fallback. The schema is not exported (exportSchema = false).
- The AndroidManifest has allowBackup="true" with the default backup rules, so the application data may be included in Android automatic backup depending on device settings. This has not been configured or tested.
- There is no undo for deletion, no filtering by date and no pagination of the list.
- Requests made without network are not saved for later sending (the advanced level of Lab 4, status "pending", is not implemented).
- The saved results are historical. Open recipes are not re-validated and are not updated when the backend changes.
- Automated tests for the local storage are not implemented; verification was done manually on the emulator.

## 9. Backend Architecture Limitations (Lab 5)

- Gemini errors are classified by searching substrings in the SDK error text
  ("503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED"). The code is isolated in
  GeminiProvider, but it may stop working if the SDK changes its messages.
- Only one real provider exists. There is no fallback provider if Gemini fails.
- MockProvider returns static test data. Its recipes are not real.
- GeminiProvider is tested with a fake client. The real Gemini call was
  verified manually, not by an automated test.
- Dependencies are created manually (no DI framework). The provider is stored in
  one module-level variable and created on the first request.
- Settings are cached. After editing backend/.env the server must be restarted.
- AI_PROVIDER accepts "gemini" or "mock". Any other value gives HTTP 503.
- The X-Request-ID header is added by middleware. A response produced by the
  outermost server error handler may not contain it. The identifier is not part
  of the JSON body and is not used by the Android application.
- The Android application is unchanged: it shows source = "mock" as
  "Source: mock".
- API tests use TestClient without running the lifespan (startup and shutdown).
- The test run shows two DeprecationWarning messages from the google-genai
  library.

## 10. Features Not Confirmed in the Reviewed Code

The following features have not been confirmed in the reviewed implementation:

- User authentication.
- Cloud database.
- Favorite recipes.
- User profiles.
- Camera-based ingredient recognition.
- Barcode scanning.
- Offline recipe generation.
- Automated unit and integration tests.

These features must not be assumed to exist.

## 11. Development Constraints

When modifying Fridgy:

1. Preserve the existing Android architecture.
2. Preserve the existing API contract unless an API change is required.
3. Do not expose the Gemini API key in Android code.
4. Keep network requests asynchronous.
5. Preserve existing loading, success and error states.
6. Validate AI responses on the backend.
7. Check cooking time against the user's maximum.
8. Save to the local history only after a validated successful result.
9. Do not use OnConflictStrategy.REPLACE for history records; every run adds a new row.
10. Keep AI SDK types inside fridgy/infrastructure; use the RecipeProvider interface elsewhere.
11. Create dependencies only in the composition root (api/dependencies.py).
12. Write tests without network and API keys (MockProvider, fake client).
13. Avoid unnecessary changes to unrelated files.

## 12. Future Improvements

Potential improvements:

- Improve cooking time accuracy.
- Add recipe favorites.
- Add more dietary restrictions and an independent allergen check.
- Improve recipe presentation.
- Add automated tests (including: backend error -> 0 records in the database).
- Add undo for deletion and filtering history by date.
- Add offline requests with "pending" status.
- Add a fallback provider for controlled answers when Gemini fails.
- Replace substring matching of SDK errors with typed exceptions if the SDK allows it.
- Add a health check of the external dependency.

## 13. Limitations of the AI Development (Lab 6)

- The diet check is a list of known word beginnings (meat, fish, dairy, eggs, honey).
  Unknown, rare or misspelled product names are not detected. It is a safety net,
  not a guarantee, and not medical advice (allergies, intolerances).
- The evaluation script uses the same rule as the server, so it is not an
  independent check of the diet.
- Supported diets: none, vegetarian, vegan, lactose_free. Servings: 1-10.
- Products that conflict with the chosen diet are silently ignored by the AI.
  The user is not told which products were ignored.
- "No result" depends on the AI following the instruction. It worked on the
  control example (plasticine, nail, soap), but there is no guarantee for other
  non-food input.
- A diet violation or a servings mismatch ends in HTTP 502 and a general error
  message; the user cannot see the reason.
- The evaluation used 5 examples and one run. Gemini is non-deterministic.
  The baseline used model gemini-3.6-flash; the evaluation after changes used
  gemini-3.5-flash-lite because the first model returned 503 (overload).
- Servings and diet are stored in the history only as text in the summary
  (no separate database fields), so they cannot be filtered.
- A "no result" response is not saved to the history.
- Gemini overload (503) and quota (429) are not controlled by the code.
  The user gets a message and the "Try again" button; no automatic retry.

<!-- lab7 -->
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
