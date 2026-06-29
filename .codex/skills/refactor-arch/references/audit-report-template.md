# Audit Report Template

Use this exact structure for the Phase 2 report. Keep the report in Markdown.

```markdown
# Architecture Audit Report — <project-name>

## 1. Executive Summary

- Project: `<project-name>`
- Stack: `<language> + <framework>`
- Domain: `<domain>`
- Architecture: `<current architecture>`
- Files analyzed: `<count>`
- Estimated LOC: `~<loc>`
- Audit date: `<YYYY-MM-DD>`

## 2. Severity Summary

| Severity | Count |
|---|---:|
| CRITICAL | <n> |
| HIGH | <n> |
| MEDIUM | <n> |
| LOW | <n> |
| Total | <n> |

## 3. Findings

### F-001 — [<SEVERITY>] <Finding title>

- ID: `F-001`
- Category: `<Architecture | Security | MVC | SOLID | Performance | Validation | Deprecated API | Maintainability>`
- Anti-pattern: `<catalog anti-pattern>`
- File: `<path>:<line-start>-<line-end>`
- Evidence:

```text
<short code excerpt or precise description>
```

- Description: <what is wrong>
- Impact: <why this matters>
- Recommendation: <what to do>
- Refactoring target: `<Model | View/Route | Controller | Config | Middleware | Repository | Test>`

## 4. Recommended Refactoring Plan

1. <Step 1>
2. <Step 2>
3. <Step 3>

## 5. MVC Target Structure

```text
<proposed tree>
```

## 6. Validation Plan

- Boot command: `<command>`
- Test command: `<command or not available>`
- Endpoint smoke tests:
  - `<method> <path>`

## 7. Confirmation Gate

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

## Reporting rules

- Findings must be sorted by severity: CRITICAL, HIGH, MEDIUM, LOW.
- Findings must have exact line numbers.
- Do not include speculative findings without evidence.
- If a suspected issue cannot be confirmed, place it under `Observation` instead of `Finding`.
- Use direct, actionable recommendations.
- Preserve the original domain language of the project.
