# Architecture Audit Report — ecommerce-api-legacy

## 1. Executive Summary

- Project: `ecommerce-api-legacy`
- Stack: `JavaScript/Node.js + Express 4.22.1 + sqlite3 5.1.7`
- Domain: `LMS/e-commerce educacional com usuários, cursos, matrículas, pagamentos e checkout`
- Architecture: `God Class route-centric; AppManager concentra HTTP, persistência e regras`
- Files analyzed: `5`
- Estimated LOC: `~224`
- Audit date: `2026-06-25`

## 2. Severity Summary

| Severity | Count |
|---|---:|
| CRITICAL | 4 |
| HIGH | 3 |
| MEDIUM | 3 |
| LOW | 2 |
| Total | 12 |

## 3. Findings

### F-001 — [CRITICAL] Credenciais e chave de pagamento estão hardcoded

- ID: `F-001`
- Category: `Security`
- Anti-pattern: `AP-002 — Hardcoded Secrets or Credentials`
- File: `ecommerce-api-legacy/src/utils.js:1-7`
- Evidence:

```text
dbPass="senha_super_secreta_prod_123" e paymentGatewayKey="pk_live_...".
```

- Description: Credenciais operacionais estão versionadas no código.
- Impact: Qualquer acesso ao repositório permite uso indevido dos serviços.
- Recommendation: Revogar os valores e ler configuração de variáveis de ambiente.
- Refactoring target: `Config`

### F-002 — [CRITICAL] Número completo do cartão e chave do gateway são registrados

- ID: `F-002`
- Category: `Security`
- Anti-pattern: `Sensitive data exposure`
- File: `ecommerce-api-legacy/src/AppManager.js:43-46`
- Evidence:

```text
console.log registra o cartão completo junto da paymentGatewayKey.
```

- Description: Dados de pagamento e credencial são enviados ao mesmo log.
- Impact: Amplia severamente o impacto de acesso aos logs.
- Recommendation: Nunca registrar PAN completo ou segredos; mascarar dados e usar adapter de pagamento.
- Refactoring target: `Controller`

### F-003 — [CRITICAL] Senhas usam Base64 truncado como hash

- ID: `F-003`
- Category: `Security`
- Anti-pattern: `Weak credential storage`
- File: `ecommerce-api-legacy/src/utils.js:17-23`
- Evidence:

```text
A função repete Base64 e retorna somente os 10 primeiros caracteres.
```

- Description: A transformação é rápida, determinística e sem salt.
- Impact: Senhas podem ser quebradas e colidem com facilidade.
- Recommendation: Usar Argon2, bcrypt ou scrypt e migrar os registros.
- Refactoring target: `Model`

### F-004 — [CRITICAL] AppManager é uma God Class

- ID: `F-004`
- Category: `Architecture`
- Anti-pattern: `AP-001 — God Module / God Class / God Method`
- File: `ecommerce-api-legacy/src/AppManager.js:4-139`
- Evidence:

```text
A classe cria schema/seeds, registra rotas, processa pagamento, matricula, audita e relata.
```

- Description: Quase toda a aplicação está acoplada a uma classe e conexão concreta.
- Impact: Impede testes isolados e torna mudanças transversais.
- Recommendation: Separar bootstrap, repositories/models, controllers, routes e services.
- Refactoring target: `Controller`

### F-005 — [HIGH] Operações administrativas não exigem autorização

- ID: `F-005`
- Category: `Security`
- Anti-pattern: `Authentication/authorization bypass`
- File: `ecommerce-api-legacy/src/AppManager.js:80-137`
- Evidence:

```text
Relatório financeiro e exclusão de usuário são registrados sem middleware de autorização.
```

- Description: Endpoints sensíveis estão públicos.
- Impact: Expõe dados comerciais e permite exclusão por qualquer cliente.
- Recommendation: Aplicar autenticação e autorização por papel.
- Refactoring target: `Middleware`

### F-006 — [HIGH] Checkout não possui transação atômica

- ID: `F-006`
- Category: `Architecture`
- Anti-pattern: `AP-005 — Strong Coupling / Missing Dependency Boundaries`
- File: `ecommerce-api-legacy/src/AppManager.js:50-61`
- Evidence:

```text
Matrícula, pagamento e audit log são inseridos em callbacks separados sem rollback.
```

- Description: Falhas intermediárias deixam registros parciais.
- Impact: Pode haver matrícula sem pagamento ou auditoria correspondente.
- Recommendation: Encapsular o caso de uso em transação no repository/service.
- Refactoring target: `Repository`

### F-007 — [HIGH] Cache global mutável é compartilhado pelo processo

- ID: `F-007`
- Category: `Architecture`
- Anti-pattern: `AP-006 — Global Mutable State`
- File: `ecommerce-api-legacy/src/utils.js:9-15`
- Evidence:

```text
globalCache é um objeto de módulo alterado por logAndCache().
```

- Description: Estado de requisições fica em singleton sem expiração ou isolamento.
- Impact: Pode vazar dados entre requisições e crescer indefinidamente.
- Recommendation: Isolar cache atrás de interface com ciclo de vida explícito.
- Refactoring target: `Repository`

### F-008 — [MEDIUM] Relatório financeiro executa N+1 múltiplo

- ID: `F-008`
- Category: `Performance`
- Anti-pattern: `AP-008 — N+1 Query Pattern`
- File: `ecommerce-api-legacy/src/AppManager.js:83-127`
- Evidence:

```text
Para cada curso consulta matrículas; para cada matrícula consulta usuário e pagamento.
```

- Description: O total de consultas cresce com cursos e matrículas.
- Impact: A latência aumenta rapidamente com a base.
- Recommendation: Usar JOIN/agregação ou consultas em lote.
- Refactoring target: `Repository`

### F-009 — [MEDIUM] Validação de checkout é superficial

- ID: `F-009`
- Category: `Validation`
- Anti-pattern: `AP-007 — Missing Request Validation`
- File: `ecommerce-api-legacy/src/AppManager.js:28-35`
- Evidence:

```text
Só verifica presença de usr, eml, c_id e card; não valida tipos ou formatos.
```

- Description: Entradas inválidas alcançam o fluxo financeiro e a persistência.
- Impact: Gera erros tardios e dados inconsistentes.
- Recommendation: Introduzir schema de validação na borda HTTP.
- Refactoring target: `View/Route`

### F-010 — [MEDIUM] Erros de callbacks são tratados de forma inconsistente

- ID: `F-010`
- Category: `Maintainability`
- Anti-pattern: `AP-011 — Inconsistent Error Handling`
- File: `ecommerce-api-legacy/src/AppManager.js:92-106`
- Evidence:

```text
Callbacks de matrícula, usuário e pagamento não tratam err de forma uniforme.
```

- Description: Algumas falhas são ignoradas e não há middleware central.
- Impact: Pode lançar exceções ou produzir respostas parciais.
- Recommendation: Propagar erros e centralizar o mapeamento HTTP.
- Refactoring target: `Middleware`

### F-011 — [LOW] Nomes abreviados ocultam a intenção

- ID: `F-011`
- Category: `Maintainability`
- Anti-pattern: `AP-012 — Magic Numbers / Poor Naming / Low Readability`
- File: `ecommerce-api-legacy/src/AppManager.js:28-33`
- Evidence:

```text
u, e, p, cid e cc representam nome, email, senha, curso e cartão.
```

- Description: As variáveis exigem interpretação constante.
- Impact: Aumenta custo de leitura e chance de erro.
- Recommendation: Preservar o payload externo e mapear para nomes internos explícitos.
- Refactoring target: `Controller`

### F-012 — [LOW] Estado importado não é utilizado

- ID: `F-012`
- Category: `Maintainability`
- Anti-pattern: `AP-012 — Magic Numbers / Poor Naming / Low Readability`
- File: `ecommerce-api-legacy/src/AppManager.js:1-2`
- Evidence:

```text
totalRevenue é importado de utils, mas nunca utilizado.
```

- Description: Existe dependência morta no módulo principal.
- Impact: Confunde a leitura e sugere funcionalidade incompleta.
- Recommendation: Remover código morto durante a separação de responsabilidades.
- Refactoring target: `Controller`

## 4. Recommended Refactoring Plan

1. Revogar/externalizar segredos e eliminar logs de cartão.
2. Separar AppManager em repositories, controllers, routes e adapters.
3. Implementar hash seguro, autenticação, autorização e validação.
4. Tornar checkout transacional e centralizar erros.
5. Otimizar relatórios preservando os contratos HTTP existentes.

## 5. MVC Target Structure

```text
ecommerce-api-legacy/
└── src/
    ├── app.js
    ├── server.js
    ├── config/settings.js
    ├── controllers/
    ├── models/
    ├── repositories/
    ├── routes/
    ├── services/
    ├── middlewares/errorHandler.js
    └── utils/validators.js
```

## 6. Validation Plan

- Boot command: `npm start`
- Test command: `not available; use node --check on source files plus boot/API smoke tests`
- Endpoint smoke tests:
  - `POST /api/checkout`
  - `GET /api/admin/financial-report`
  - `DELETE /api/users/1`

## 7. Confirmation Gate

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]

## 8. Phase 3 Refactoring Result

### Changes Applied

- Replaced the active `AppManager` God Class with a composition root and dependency container.
- Added dedicated config, database, models, controllers, routes, services, middleware, and utilities.
- Added transactional checkout orchestration.
- Replaced weak password transformation with `scrypt`.
- Removed payment key and full-card logging; cards are masked.
- Centralized Express error handling.
- Preserved `node src/app.js` and all original routes, methods, payload fields, and success responses.
- Removed the versioned payment gateway fallback; the key is supplied only through `PAYMENT_GATEWAY_KEY`.
- Added constant-time `X-Admin-Token` authorization to the financial report and user deletion endpoints.

### Validation Result

| Check | Command/Evidence | Result | Notes |
|---|---|---|---|
| Syntax | `node --check` over all `src/**/*.js` | PASS | No syntax errors |
| Boot | `start-applications.ps1 -SkipInstall -ReseedTaskManager` | PASS | Port 3000 |
| Tests | Automated suite | SKIPPED | No test suite exists |
| Endpoint smoke | Authenticated `GET /api/admin/financial-report`, `POST /api/checkout` | PASS | HTTP 200 |
| Audit regression | Active composition and layers reviewed | PASS | God Class, weak crypto and sensitive logging mitigated |
| Hardcoded secrets | Active source scan | PASS | `HARDCODED_SECRET_SCAN_OK` |
| Admin authorization | Missing, invalid and valid token probes | PASS | HTTP 401/403/200 |
| Versioned evidence | `reports/evidence/validation-2026-06-29.md` | PASS | Sanitized boot, static and HTTP results |

### Remaining Risks

- None identified for finding F-005; administrative endpoints now fail closed when `ADMIN_TOKEN` is absent.
