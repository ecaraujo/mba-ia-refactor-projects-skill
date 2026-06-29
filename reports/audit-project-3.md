# Architecture Audit Report — task-manager-api

## 1. Executive Summary

- Project: `task-manager-api`
- Stack: `Python + Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 + Marshmallow 3.20.1`
- Domain: `Task Manager com usuários, tarefas, categorias, relatórios, prioridades e notificações`
- Architecture: `Partial MVC/route-centric; models e blueprints existem, mas routes concentram regras e persistência`
- Files analyzed: `15`
- Estimated LOC: `~1158`
- Audit date: `2026-06-25`

## 2. Severity Summary

| Severity | Count |
|---|---:|
| CRITICAL | 5 |
| HIGH | 1 |
| MEDIUM | 4 |
| LOW | 2 |
| Total | 12 |

## 3. Findings

### F-001 — [CRITICAL] Chave secreta Flask está hardcoded

- ID: `F-001`
- Category: `Security`
- Anti-pattern: `AP-002 — Hardcoded Secrets or Credentials`
- File: `task-manager-api/app.py:11-14`
- Evidence:

```text
SECRET_KEY = 'super-secret-key-123'
```

- Description: A chave de assinatura está versionada no código.
- Impact: Sessões e artefatos assinados ficam comprometidos.
- Recommendation: Ler segredo, database URI e debug de um módulo de configuração.
- Refactoring target: `Config`

### F-002 — [CRITICAL] Credenciais SMTP estão hardcoded

- ID: `F-002`
- Category: `Security`
- Anti-pattern: `AP-002 — Hardcoded Secrets or Credentials`
- File: `task-manager-api/services/notification_service.py:5-17`
- Evidence:

```text
email_user e email_password são literais usados em server.login().
```

- Description: Credenciais de email estão expostas no repositório.
- Impact: Permite abuso da conta e exige rotação.
- Recommendation: Revogar a senha e injetar configuração/cliente SMTP.
- Refactoring target: `Config`

### F-003 — [CRITICAL] Senhas usam MD5 sem salt

- ID: `F-003`
- Category: `Security`
- Anti-pattern: `Weak credential storage`
- File: `task-manager-api/models/user.py:27-32`
- Evidence:

```text
hashlib.md5(pwd.encode()).hexdigest()
```

- Description: MD5 é rápido e inadequado para senhas.
- Impact: Hashes vazados podem ser quebrados com baixo custo.
- Recommendation: Migrar para Argon2, bcrypt ou scrypt.
- Refactoring target: `Model`

### F-004 — [CRITICAL] Hash de senha é incluído na serialização pública

- ID: `F-004`
- Category: `Security`
- Anti-pattern: `Sensitive data exposure`
- File: `task-manager-api/models/user.py:16-25`
- Evidence:

```text
to_dict() inclui 'password': self.password.
```

- Description: Endpoints reutilizam o DTO contendo o hash.
- Impact: Consumidores obtêm hashes para ataque offline.
- Recommendation: Remover o campo e criar DTO público explícito.
- Refactoring target: `Model`

### F-005 — [CRITICAL] Token previsível não é validado pelas rotas

- ID: `F-005`
- Category: `Security`
- Anti-pattern: `Authentication/authorization bypass`
- File: `task-manager-api/routes/user_routes.py:185-211`
- Evidence:

```text
O login retorna 'fake-jwt-token-' + user.id; nenhuma rota valida esse token.
```

- Description: O mecanismo não assina, expira ou autentica requisições.
- Impact: Operações de usuários, tarefas, categorias e relatórios ficam públicas.
- Recommendation: Implementar autenticação real e middleware de autorização.
- Refactoring target: `Middleware`

### F-006 — [HIGH] Routes concentram negócio e persistência

- ID: `F-006`
- Category: `MVC`
- Anti-pattern: `AP-004 — Business Logic in Routes/Controllers`
- File: `task-manager-api/routes/task_routes.py:85-154`
- Evidence:

```text
A rota valida regras, consulta relações, cria entidade, persiste, faz rollback e responde.
```

- Description: O blueprint funciona como view, controller e repository.
- Impact: Reduz testabilidade e duplica regras.
- Recommendation: Extrair controllers/services e repositories, mantendo routes finas.
- Refactoring target: `Controller`

### F-007 — [MEDIUM] Listagem de tarefas executa N+1 para relações

- ID: `F-007`
- Category: `Performance`
- Anti-pattern: `AP-008 — N+1 Query Pattern`
- File: `task-manager-api/routes/task_routes.py:14-52`
- Evidence:

```text
Após Task.query.all(), cada tarefa consulta User.query.get() e Category.query.get().
```

- Description: Até duas queries extras são executadas por tarefa.
- Impact: A latência cresce linearmente.
- Recommendation: Usar eager loading ou JOIN e serialização centralizada.
- Refactoring target: `Repository`

### F-008 — [MEDIUM] Relatórios contêm consultas N+1

- ID: `F-008`
- Category: `Performance`
- Anti-pattern: `AP-008 — N+1 Query Pattern`
- File: `task-manager-api/routes/report_routes.py:53-68`
- Evidence:

```text
Para cada usuário é executada nova consulta de tarefas.
```

- Description: Métricas são calculadas com queries dentro de loops.
- Impact: O relatório degrada conforme usuários e categorias aumentam.
- Recommendation: Usar agregações SQL agrupadas.
- Refactoring target: `Repository`

### F-009 — [MEDIUM] Parâmetros de busca são convertidos sem validação

- ID: `F-009`
- Category: `Validation`
- Anti-pattern: `AP-007 — Missing Request Validation`
- File: `task-manager-api/routes/task_routes.py:240-265`
- Evidence:

```text
priority e user_id passam por int() sem tratamento; status não é validado.
```

- Description: Query strings malformadas geram exceção.
- Impact: Entrada inválida retorna 500 em vez de 400.
- Recommendation: Aplicar schema Marshmallow ou validador reutilizável.
- Refactoring target: `View/Route`

### F-010 — [MEDIUM] Query.get() é API legada no SQLAlchemy 2.x

- ID: `F-010`
- Category: `Deprecated API`
- Anti-pattern: `AP-010 — Deprecated API Usage`
- File: `task-manager-api/routes/task_routes.py:65-67`
- Evidence:

```text
Task.query.get(task_id) é usado com Flask-SQLAlchemy 3.1.1; a API moderna é db.session.get(Task, task_id).
```

- Description: O padrão legado se repete nas routes de tarefas, usuários e relatórios.
- Impact: Mantém dependência de interface legada e dificulta atualizações.
- Recommendation: Migrar para `db.session.get(Model, id)` dentro de repositories.
- Refactoring target: `Repository`

### F-011 — [LOW] Validação disponível é duplicada nas routes

- ID: `F-011`
- Category: `Maintainability`
- Anti-pattern: `AP-009 — Duplicated Logic Across Endpoints`
- File: `task-manager-api/utils/helpers.py:57-115`
- Evidence:

```text
process_task_data e constantes existem, mas task_routes repete regras e defaults.
```

- Description: A infraestrutura de validação não é usada consistentemente.
- Impact: Regras podem divergir entre criação e atualização.
- Recommendation: Consolidar schemas/validadores e remover duplicação.
- Refactoring target: `View/Route`

### F-012 — [LOW] Imports não utilizados adicionam ruído

- ID: `F-012`
- Category: `Maintainability`
- Anti-pattern: `AP-012 — Magic Numbers / Poor Naming / Low Readability`
- File: `task-manager-api/routes/task_routes.py:1-7`
- Evidence:

```text
json, os, sys e time são importados sem uso.
```

- Description: O módulo contém dependências mortas.
- Impact: Aumenta carga cognitiva e dificulta manutenção.
- Recommendation: Remover imports mortos durante a refatoração.
- Refactoring target: `View/Route`

## 4. Recommended Refactoring Plan

1. Revogar/externalizar segredos e substituir MD5/DTOs inseguros.
2. Implementar autenticação e autorização reais.
3. Criar controllers/services e repositories, deixando blueprints finos.
4. Centralizar validação e tratamento de erros.
5. Migrar Query.get(), aplicar eager loading/agregações e preservar endpoints.

## 5. MVC Target Structure

```text
task-manager-api/
├── app.py
└── src/
    ├── app.py
    ├── config/settings.py
    ├── controllers/
    ├── models/
    ├── repositories/
    ├── routes/
    ├── services/
    ├── schemas/
    └── middlewares/error_handler.py
```

## 6. Validation Plan

- Boot command: `python seed.py` then `python app.py`
- Test command: `not available; use python -m compileall . plus boot/API smoke tests`
- Endpoint smoke tests:
  - `GET /tasks`
  - `POST /tasks`
  - `GET /tasks/search`
  - `POST /users`
  - `POST /login`
  - `GET /reports/summary`
  - `GET /categories`
  - `GET /health`

## 7. Confirmation Gate

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]

## 8. Phase 3 Refactoring Result

### Changes Applied

- Added app factory, environment-based config, controllers, repositories, thin routes, middleware, and time utilities under `src/`.
- Preserved `app.py`, `seed.py`, original routes, HTTP methods, payload fields, and response shapes.
- Replaced active `Query.get()` calls with `db.session.get()` repository methods.
- Replaced MD5 with Werkzeug password hashing and removed password hashes from serialization.
- Externalized Flask and SMTP configuration.
- Replaced deprecated `datetime.utcnow()` in active models, seed, and controllers.
- Moved the runtime SQLite database to `.runtime/task_manager_refactored.db`; the inaccessible legacy database remains untouched.
- Removed the versioned Flask secret fallback; local boot now generates an ephemeral key when `SECRET_KEY` is absent.
- Replaced the compatibility token with a signed, expiring token and required `Authorization: Bearer` on task, report, category and protected user routes.

### Validation Result

| Check | Command/Evidence | Result | Notes |
|---|---|---|---|
| Syntax | Python `ast.parse` over source files | PASS | No syntax errors |
| Seed/Boot | `start-applications.ps1 -SkipInstall -ReseedTaskManager` | PASS | Port 5001 |
| Tests | Automated suite | SKIPPED | No test suite exists |
| Endpoint smoke | `GET /health`, `POST /login`, authenticated `GET/POST /tasks` | PASS | HTTP 200/201 |
| Audit regression | Active `src/` implementation reviewed | PASS | Route concentration, deprecated API and password findings mitigated |
| Hardcoded secrets | Active source scan | PASS | `HARDCODED_SECRET_SCAN_OK` |
| Authentication | Missing-token and signed-token probes | PASS | HTTP 401/200; protected report also HTTP 200 |
| Versioned evidence | `reports/evidence/validation-2026-06-29.md` | PASS | Sanitized boot, static and HTTP results |

### Remaining Risks

- The legacy `instance/tasks.db` is inaccessible (`disk I/O error`) and was preserved. The refactored runtime uses `.runtime/task_manager_refactored.db`.
