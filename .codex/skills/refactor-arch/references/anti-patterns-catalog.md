# Anti-patterns Catalog

Use this catalog during Phase 2. Every finding must include exact file and line evidence.

## Summary table

| ID | Anti-pattern | Default Severity | Main Detection Signals |
|---|---|---:|---|
| AP-001 | God Module / God Class / God Method | CRITICAL | One file/function mixes routing, SQL, validation, business rules, formatting, config |
| AP-002 | Hardcoded Secrets or Credentials | CRITICAL | Secret keys, tokens, passwords, DB credentials hardcoded in source |
| AP-003 | SQL Injection / Unsafe Query Construction | CRITICAL | String concatenation/interpolation in SQL with request/user data |
| AP-004 | Business Logic in Routes/Controllers | HIGH | Routes calculate totals, mutate domain state, execute workflows, call DB directly |
| AP-005 | Strong Coupling / Missing Dependency Boundaries | HIGH | Direct imports across unrelated layers, controllers instantiate concrete DB clients everywhere |
| AP-006 | Global Mutable State | HIGH | Global arrays/dicts/maps used as shared app state across requests |
| AP-007 | Missing Request Validation | MEDIUM | Route reads body/query without schema, type checks, required field checks |
| AP-008 | N+1 Query Pattern | MEDIUM | Query inside loop for related data |
| AP-009 | Duplicated Logic Across Endpoints | MEDIUM | Repeated validation, mapping, DB access, error handling blocks |
| AP-010 | Deprecated API Usage | MEDIUM | Framework/library APIs known to be deprecated for detected dependency version |
| AP-011 | Inconsistent Error Handling | MEDIUM | Ad hoc try/except or try/catch in every route, inconsistent payload/status |
| AP-012 | Magic Numbers / Poor Naming / Low Readability | LOW | Unexplained constants, ambiguous names, unclear helper names |

## AP-001 — God Module / God Class / God Method

Severity: CRITICAL when the module owns most app responsibilities; HIGH if narrower.

Detection signals:
- File has route declarations plus persistence plus business logic.
- File has many unrelated domains in one place.
- Class/function has multiple reasons to change.
- Very large file/function relative to rest of project.
- Names such as `GodManager`, `Manager`, `Helper`, `Utils` containing core workflows.

Evidence examples:
- `app.py` contains `@app.route`, SQL statements, validation, and response formatting.
- `GodManager.js` contains checkout, users, courses, database access, and error mapping.

Recommendation:
- Split by MVC responsibility and domain.
- Move persistence to models/repositories.
- Move orchestration to controllers.
- Keep routes thin.

## AP-002 — Hardcoded Secrets or Credentials

Severity: CRITICAL.

Detection signals:
- `SECRET_KEY = '...'`
- `password = '...'`
- `apiKey = '...'`
- `jwtSecret`, `token`, `private_key`, `DATABASE_URL` embedded in code.

Recommendation:
- Move values to environment variables.
- Add safe defaults only for local development when not sensitive.
- Document required environment variables in README or `.env.example`.

## AP-003 — SQL Injection / Unsafe Query Construction

Severity: CRITICAL.

Detection signals:
- Python f-strings in SQL: `f"SELECT ... {value}"`.
- `%` formatting or `.format()` in SQL.
- JavaScript template literals with request values inside SQL.
- String concatenation around `req.body`, `req.query`, `request.args`, `request.json`.

Recommendation:
- Use parameterized queries.
- Validate and normalize user input.
- Keep query construction inside models/repositories.

## AP-004 — Business Logic in Routes/Controllers

Severity: HIGH.

Detection signals:
- Route calculates prices, totals, status transitions, inventory, checkout rules.
- Controller performs multi-step domain rules that should be service/model operations.
- HTTP layer directly controls persistence transaction details.

Recommendation:
- Route parses request and calls controller.
- Controller orchestrates use case.
- Model/repository handles persistence.
- Domain logic belongs in model/service functions, depending on project size.

## AP-005 — Strong Coupling / Missing Dependency Boundaries

Severity: HIGH.

Detection signals:
- Multiple modules instantiate database connections directly.
- Controllers import concrete route modules or unrelated utilities.
- Business logic depends on framework request/response objects.
- No composition root.

Recommendation:
- Create explicit app composition root.
- Inject dependencies or centralize dependency construction.
- Keep framework objects at route boundary.

## AP-006 — Global Mutable State

Severity: HIGH, or CRITICAL if it causes data corruption/security issues.

Detection signals:
- Global `users = []`, `orders = {}`, `tasks = []` used as database.
- Global counters for IDs in web request handling.
- Mutated module-level state shared between requests.

Recommendation:
- Move state to persistence model/repository.
- Use database transactions where available.
- For demo apps, isolate in an explicit in-memory repository abstraction.

## AP-007 — Missing Request Validation

Severity: MEDIUM, HIGH if security or data integrity risk is severe.

Detection signals:
- Direct body access without checking required fields.
- No type/format validation for IDs, quantities, prices, email, status.
- No validation around query parameters.

Recommendation:
- Add validation layer or helper.
- Return consistent `400` responses for invalid input.
- Keep validation close to the route boundary but reusable.

## AP-008 — N+1 Query Pattern

Severity: MEDIUM, HIGH for large datasets or critical endpoints.

Detection signals:
- DB query inside `for` loop.
- Fetch parent list, then query child for each parent.

Recommendation:
- Use JOINs, eager loading, batching, or single query with grouping.

## AP-009 — Duplicated Logic Across Endpoints

Severity: MEDIUM.

Detection signals:
- Repeated validation blocks.
- Repeated error response payloads.
- Repeated mapping/serialization logic.

Recommendation:
- Extract helper, serializer, middleware, or controller method.

## AP-010 — Deprecated API Usage

Severity: MEDIUM by default; HIGH if removal is imminent or already breaks runtime.

Detection signals for Flask/Python:
- `_app_ctx_stack`, `_request_ctx_stack`.
- `flask.ext.*` imports.
- Deprecated SQLAlchemy patterns incompatible with installed version.
- Dependency versions with known breaking changes compared with code style.

Detection signals for Express/Node:
- `bodyParser()` generic usage instead of `express.json()` / `express.urlencoded()` in modern Express.
- Deprecated middleware signatures.
- Deprecated package APIs identified from installed version and code usage.

Recommendation:
- Replace with supported framework API.
- Document migration reason in report.

## AP-011 — Inconsistent Error Handling

Severity: MEDIUM.

Detection signals:
- Different error payload formats per route.
- Broad catch returns `200` or hides errors.
- No central Flask error handler or Express error middleware.

Recommendation:
- Add centralized error handler.
- Standardize payload: `{"error": {"code": "...", "message": "..."}}` or project-compatible equivalent.

## AP-012 — Magic Numbers / Poor Naming / Low Readability

Severity: LOW.

Detection signals:
- Unexplained constants inside logic.
- Names like `x`, `data2`, `doStuff`, `handleEverything`.
- Long conditional blocks with no named intent.

Recommendation:
- Extract constants and intention-revealing names.
- Split small helpers when beneficial.
