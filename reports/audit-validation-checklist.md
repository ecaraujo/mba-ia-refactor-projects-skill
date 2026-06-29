# Checklist de Validação da Auditoria

Data da auditoria: `2026-06-25`  
Data da refatoração/validação: `2026-06-26`

## Fase 1 — Análise

| Critério | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Linguagem detectada corretamente | PASS — Python | PASS — JavaScript/Node.js | PASS — Python |
| Framework detectado corretamente | PASS — Flask 3.1.1 | PASS — Express 4.22.1 | PASS — Flask 3.0.0 / Flask-SQLAlchemy 3.1.1 |
| Domínio descrito corretamente | PASS — e-commerce | PASS — LMS/checkout | PASS — Task Manager |
| Arquivos analisados condizem com a realidade | PASS — 4 / ~780 LOC | PASS — 5 / ~224 LOC | PASS — 15 / ~1158 LOC |

Critério de contagem: arquivos `.py`, `.js`, `.ts`, configurações `.json` e amostras `.http`; exclusão de `.codex`, lockfiles, ambientes virtuais, dependências e artefatos.

## Fase 2 — Auditoria

| Critério | Resultado |
|---|---|
| Relatórios seguem o template de referência | PASS |
| Cada finding possui arquivo e linha/faixa exata | PASS |
| Findings ordenados CRITICAL → HIGH → MEDIUM → LOW | PASS |
| Mínimo de 5 findings por projeto | PASS — 12 por projeto |
| APIs deprecated verificadas | PASS — aplicável ao projeto 3 (`Query.get()`); nenhuma ocorrência direta confirmada nos projetos 1 e 2 |
| Pausa antes da Fase 3 | PASS — gate incluído nos três relatórios |

## Fase 3 — Refatoração

Status: `EXECUTED`.

| Critério | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Estrutura de diretórios segue MVC | PASS | PASS | PASS |
| Configuração extraída para config | PASS | PASS | PASS |
| Models abstraem dados | PASS | PASS | PASS |
| Views/Routes separadas | PASS | PASS | PASS |
| Controllers concentram fluxo | PASS | PASS | PASS |
| Error handling centralizado | PASS | PASS | PASS |
| Entry point claro | PASS | PASS | PASS |
| Aplicação inicia sem erros | PASS — `:5000` | PASS — `:3000` | PASS — `:5001` |
| Endpoints originais respondem corretamente | PASS | PASS | PASS |

## Evidências

- Registro versionável: [`reports/evidence/validation-2026-06-29.md`](evidence/validation-2026-06-29.md).
- Python: `ast.parse` em todos os arquivos relevantes — `PYTHON_AST_OK`.
- Node.js: `node --check` em `src/**/*.js` — `NODE_CHECK_OK`.
- Configuração: varredura do código ativo — `HARDCODED_SECRET_SCAN_OK`; nenhum fallback sensível permanece versionado.
- Boot: `.\scripts\start-applications.ps1 -SkipInstall -ReseedTaskManager` — exit code `0`.
- Projeto 1: `GET /health` e `POST /login` — HTTP 200.
- Projeto 2: `GET /api/admin/financial-report` e `POST /api/checkout` — HTTP 200.
- Projeto 3: `GET /tasks` e `POST /login` — HTTP 200; `POST /tasks` — HTTP 201.
- Autorização Node: `/api/admin/financial-report` sem token, token incorreto e token válido — HTTP 401/403/200.
- Autenticação Task Manager: `/tasks` sem token — HTTP 401; login + token assinado em `/tasks` e `/reports/summary` — HTTP 200.
- Testes automatizados: `SKIPPED`, pois os projetos não possuem suítes de teste.

## Riscos residuais

- O SQLite legado `task-manager-api/instance/tasks.db` apresentou `disk I/O error`; foi preservado, e a aplicação refatorada usa `.runtime/task_manager_refactored.db`.
