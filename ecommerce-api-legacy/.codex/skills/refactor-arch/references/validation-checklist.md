# Validation Checklist

Use this checklist in Phase 3 after refactoring.

## 1. Static verification

- [ ] Source files import correctly.
- [ ] No missing modules after moves.
- [ ] No broken relative imports.
- [ ] No syntax errors.
- [ ] No duplicated route registration causing conflicts.
- [ ] Configuration loads without requiring real production secrets for local boot.

Suggested commands:

Python:
```bash
python -m compileall .
python -m pytest
```

Node:
```bash
node --check src/app.js
npm test
```

Adapt to actual project scripts.

## 2. Boot verification

Python/Flask candidates:
```bash
python app.py
flask run
```

Node/Express candidates:
```bash
npm start
npm run dev
node src/server.js
```

Report:
- Command used.
- Exit status or observed result.
- Error output if failed.

## 3. Endpoint smoke tests

Use discovered routes and sample API files.

Examples:
```bash
curl -i http://localhost:5000/products
curl -i http://localhost:5000/tasks
curl -i http://localhost:3000/checkout
```

Check:
- Original routes still exist.
- Expected status codes are preserved.
- JSON response shape is compatible.
- Error responses are standardized where applicable.

## 4. Audit regression check

After refactoring, re-scan the files touched and verify:
- [ ] CRITICAL findings removed or mitigated.
- [ ] HIGH findings removed or mitigated.
- [ ] MVC boundaries are respected.
- [ ] Deprecated APIs replaced when applicable.
- [ ] No new hardcoded secrets introduced.

## 5. Report validation result

Use this structure:

```markdown
## Validation Result

| Check | Command/Evidence | Result | Notes |
|---|---|---|---|
| Syntax | `<command>` | PASS/FAIL | <notes> |
| Boot | `<command>` | PASS/FAIL | <notes> |
| Tests | `<command>` | PASS/FAIL/SKIPPED | <notes> |
| Endpoint smoke | `<method path>` | PASS/FAIL/SKIPPED | <notes> |
| Audit regression | Re-scan touched files | PASS/FAIL | <notes> |
```
