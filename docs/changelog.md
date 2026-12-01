# Fridgy — Changelog

<!-- lab7 -->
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

## Lab 6 — AI development, variant A (2026-12-01)

### Added
- Optional `servings` (1-10) and `diet` (none, vegetarian, vegan, lactose_free)
  in POST /recipe; `servings` in every recipe of the response.
- "No result": non-food or impossible input returns HTTP 200 and an empty list;
  Android shows a separate NoResult state (not saved to history).
- Rule-based diet check on the backend (`domain/diet.py`), HTTP 502 on violation.
- Prompt: servings, diet rules, ignoring conflicting products, non-food rule.
- Android: servings field, diet chips, "no result" card, explicit OkHttp timeouts.
- `backend/scripts/evaluate_lab6.py` and `fill_evaluation.py`, `docs/evaluation.md`,
  `docs/lab6-plan.md`, tests (57 new, 122 in total).

### Changed
- `AI_TIMEOUT_S` default 180 s -> 45 s; Android read timeout 10 s -> 60 s.
- History summary text now includes servings and diet.

### Fixed
- Example 3 (lactose_free with "cheese, cream" typed by the user) returned 502;
  the prompt now ignores conflicting products.

### Not changed
- Room schema (version 1, no migration), API address, run command,
  JSON shape for requests without the new fields.

### Documentation
- Updated: README, requirements, ai-component, api-contract, architecture,
  decisions (28-34), known-limitations (13), testing (8), evaluation.

## Lab 5 — Backend architecture, variant B (2026-11-17)

### Added
- Package `backend/fridgy` with layers: api, services, domain, infrastructure, core.
- RecipeProvider interface (Protocol) with two implementations:
  GeminiProvider and MockProvider.
- RecipeService with the business rules and the timeout.
- Domain errors and central HTTP error mapping.
- Composition root with FastAPI Depends and the AI_PROVIDER setting
  (gemini or mock) in backend/.env.
- Centralized configuration (core/config.py).
- Control extension: end-to-end request_id (X-Request-ID response header and
  request id in every log line).
- Automated tests (65, without network and API keys), requirements-dev.txt, pytest.ini.

### Changed
- backend/main.py is now a 43-line entry point.
- Response `source` is "mock" when AI_PROVIDER=mock.
- Server startup uses lifespan instead of deprecated on_event handlers.
- FastAPI application version 2.3.0.

### Not changed
- Android application, API contract (GET /health, POST /recipe, JSON format),
  run command (uvicorn main:app).

### Documentation
- Updated: README, architecture.md (before / after), decisions.md,
  known-limitations.md, testing.md, ai-component.md, api-contract.md,
  project-overview.md.

## Lab 4 — Local history (2026-11-14)

### Added
- Room database `fridgy.db` (version 1) with table `history_entries`.
- HistoryEntity, HistoryDao, AppDatabase (package `data.local`).
- HistoryRepository between the DAO and ViewModels.
- HistoryViewModel and screens: history list (loading, empty state, list)
  and details (input, three recipes, mark "saved result").
- Deletion of a single record and clearing of the whole history,
  both with a confirmation dialog.
- Button "Історія рецептів" on the main screen and a simple
  screen switcher (FridgyApp).
- Dependencies: Room 2.8.4 (runtime, ktx, compiler) and the KSP plugin.

### Changed
- RecipeViewModel became AndroidViewModel. After a validated result
  (exactly three recipes) it saves a new history record.
  Error branches save nothing.

### Not changed
- Backend, AI component and the API contract (GET /health, POST /recipe).

### Documentation
- Updated: README, architecture.md, requirements.md, testing.md,
  known-limitations.md, decisions.md.
- Corrected outdated statements about "one recipe per request"
  and "multiple recipes planned" in requirements.md and known-limitations.md.

### Not implemented
- Advanced level: offline requests with status "pending".
- Automated tests for local storage.

## Earlier work (Labs 1–3)

See the lab reports and the Git history of the repository.
