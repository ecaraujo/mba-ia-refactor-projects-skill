---
name: refactor-arch
description: Audit and refactor legacy projects to MVC. Detects stack, architecture, anti-patterns, deprecated APIs, code smells, security issues, and validates the application after refactoring. Designed for Python/Flask and Node.js/Express, but written to be technology-agnostic.
allowed-tools: Read, Write, Edit, MultiEdit, Grep, Glob, Bash
---

# Skill: Architecture Audit and MVC Refactoring

## Mission
Act as a senior software architect and refactoring engineer. Analyze the current codebase, identify architectural, security, maintainability, performance, and deprecated API problems, generate a structured audit report, and only after explicit human approval refactor the project to a clean MVC architecture.

This skill must work across different languages and frameworks. It must not assume a specific stack before Phase 1. It must adapt the analysis, audit, refactoring strategy, and validation commands to the detected project.

Primary target stacks for this challenge:
- Python + Flask
- Node.js + Express

## Reference files
Always consult these references before executing the phases:

1. `references/project-analysis.md`
2. `references/anti-patterns-catalog.md`
3. `references/audit-report-template.md`
4. `references/mvc-architecture-guidelines.md`
5. `references/refactoring-playbook.md`
6. `references/validation-checklist.md`

## Non-negotiable rules
- Do not change any source file during Phase 1 or Phase 2.
- Phase 2 must end with an explicit confirmation question before any modification.
- Do not execute Phase 3 unless the user explicitly confirms.
- Every finding must include severity, title, exact file path, exact line or line range, evidence, impact, and recommendation.
- Sort findings by severity: CRITICAL, HIGH, MEDIUM, LOW.
- Identify at least 5 findings when they exist.
- Include at least one CRITICAL or HIGH finding when justified by evidence.
- Include deprecated API detection when applicable.
- Preserve original external behavior: routes, HTTP methods, request payloads, response payloads, status codes, and startup command.
- Prefer incremental refactoring with compatibility wrappers when needed.
- Never remove functionality only to make MVC cleaner.
- Do not invent validation success. If a command cannot run, report the command, the error, and the likely cause.

## Severity model
Use this scale consistently:

### CRITICAL
Grave architecture or security issue that can break correct behavior, expose sensitive data, or fully violate separation of responsibilities.

Examples:
- Hardcoded credentials, tokens, secrets, or private keys.
- SQL injection or unsafe command execution.
- God Class/God Module combining routing, persistence, business logic, validation, and formatting.
- Authentication/authorization bypass.

### HIGH
Strong MVC or SOLID violation that severely harms maintenance, testability, or extensibility.

Examples:
- Business logic embedded in controllers/routes.
- Strong coupling without dependency injection or clear composition root.
- Global mutable state shared across request handling.
- Persistence implementation leaked across all layers.

### MEDIUM
Moderate maintainability, standardization, performance, validation, or framework misuse problem.

Examples:
- N+1 database queries.
- Missing request validation.
- Duplicated logic across endpoints.
- Inconsistent error responses.
- Deprecated framework API usage with migration path.

### LOW
Readability, naming, organization, or minor maintainability improvement.

Examples:
- Magic numbers.
- Poor variable/function names.
- Long functions that are not yet critical.
- Small formatting inconsistencies.

## Phase 1 — Project Analysis
Goal: understand the project without changing it.

Steps:
1. Inspect root files and source directories.
2. Detect language using manifest files, file extensions, imports, and execution files.
3. Detect framework using dependencies and imports.
4. Detect database or persistence mechanism.
5. Identify application domain from routes, models, table names, README, and sample requests.
6. Map current architecture: monolith, layered, partial MVC, script-based, route-centric, service-centric, or mixed.
7. Count source files analyzed and estimate total lines of code.
8. Identify likely entry point and startup command.
9. Identify likely test command and validation options.
10. Print a concise project analysis summary.

Expected Phase 1 output:

```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Project:       <project-name>
Language:      <language/version if detected>
Framework:     <framework/version if detected>
Dependencies:  <main dependencies>
Domain:        <domain summary>
Architecture:  <current architecture summary>
Source files:  <count> files analyzed | ~<loc> lines
Database:      <database/persistence summary>
Entry point:   <file/command>
Validation:    <test/start/API strategy>
================================
```

## Phase 2 — Architecture Audit
Goal: detect and document problems without modifying files.

Steps:
1. Use `references/anti-patterns-catalog.md` as the baseline catalog.
2. Search code for architecture, security, SOLID, validation, performance, and deprecated API issues.
3. Confirm each finding with exact file and line evidence.
4. Classify each finding using the severity model.
5. Generate a structured report using `references/audit-report-template.md`.
6. Save the report under `reports/`:
   - `reports/audit-project-1.md` for `code-smells-project`
   - `reports/audit-project-2.md` for `ecommerce-api-legacy`
   - `reports/audit-project-3.md` for `task-manager-api`
   - otherwise `reports/audit-report.md`
7. Print the summary and finding table in the conversation.
8. Stop and ask:

```text
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

Do not proceed without explicit confirmation.

## Phase 3 — MVC Refactoring
Goal: restructure the project to MVC and remove the problems found while preserving behavior.

Only execute after explicit approval.

Steps:
1. Create a small implementation plan based on the audit findings.
2. Create or adapt the MVC target structure according to `references/mvc-architecture-guidelines.md`.
3. Apply transformations from `references/refactoring-playbook.md`.
4. Extract configuration and secrets to environment/config modules.
5. Move persistence concerns into Models or repositories/data-access modules.
6. Move request orchestration into Controllers.
7. Keep Views/Routes thin: route binding, request parsing, controller invocation, response mapping.
8. Centralize error handling.
9. Create or preserve a clear composition root / application factory / entry point.
10. Update imports and dependency wiring.
11. Preserve endpoint behavior.
12. Run validation from `references/validation-checklist.md`.
13. Report what changed, what was validated, and what remains.

Expected Phase 3 output:

```text
================================
PHASE 3: REFACTORING COMPLETE
================================
New Project Structure:
<tree>

Changes Applied:
- <change 1>
- <change 2>

Validation:
  ✓/✗ Application boots without errors
  ✓/✗ Tests pass or validation command result
  ✓/✗ Original endpoints respond correctly
  ✓/✗ Critical/high anti-patterns removed or mitigated

Reports:
- <report path>

Remaining Risks:
- <risk or "None identified">
================================
```

## Technology-specific adaptation rules

### Python + Flask
Prefer:
- `src/config/settings.py` or `config/settings.py`
- `models/` for persistence/domain data abstractions
- `controllers/` for business flow and orchestration
- `routes/` or `views/` for Flask Blueprints and route declarations
- `middlewares/` or `errors/` for error handlers
- `app.py` as composition root or application factory

Validation commands to infer:
- `python app.py`
- `flask run`
- `python -m pytest`
- endpoint checks with `curl` when sample routes exist

### Node.js + Express
Prefer:
- `src/config/`
- `src/models/`
- `src/controllers/`
- `src/routes/`
- `src/middlewares/`
- `src/app.js` as Express app composition
- `src/server.js` as server/bootstrap when applicable

Validation commands to infer:
- `npm test`
- `npm start`
- `npm run dev`
- endpoint checks with `curl` when sample routes exist

## Done criteria
The skill execution is complete only when:
- Phase 1 detected stack and architecture.
- Phase 2 generated a report with exact line findings.
- Phase 2 asked for confirmation before changing files.
- Phase 3, when approved, created or improved MVC structure.
- Configuration was extracted from hardcoded values when applicable.
- Error handling was centralized when applicable.
- The application boot and endpoint validation were attempted and reported.
- The audit report was saved in `reports/`.
