# Evidência de Validação — 2026-06-29

Esta evidência foi coletada após a refatoração MVC e a implementação dos controles de autenticação. Tokens e credenciais foram deliberadamente omitidos.

## Ambiente

```text
Timestamp: 2026-06-29T16:44:59.5177154-03:00
Python:    3.13.5
Node.js:   v24.13.1
```

## Boot e processos

Comando de inicialização:

```powershell
.\scripts\start-applications.ps1 -SkipInstall
```

Estado observado durante a coleta:

```text
StartedAtUtc: 2026-06-29T13:32:16.9861419Z
code-smells-project running=True
ecommerce-api-legacy running=True
task-manager-api running=True
```

Resultado: **PASS — 3/3 aplicações em execução.**

## Verificação estática

| Verificação | Resultado |
|---|---|
| AST dos fontes Python | `PYTHON_AST_OK files=69` |
| `node --check` nos fontes JavaScript | `NODE_CHECK_OK files=22` |
| Varredura de segredos e tokens legados no código ativo | `SECURITY_REGRESSION_SCAN_OK` |
| Parser do orquestrador PowerShell | `POWERSHELL_PARSE_OK` |
| Integridade de whitespace do diff | `GIT_DIFF_CHECK_OK` |

Resultado: **PASS.**

## Smoke tests HTTP

| Projeto | Requisição | Resultado esperado | Resultado observado |
|---|---|---:|---:|
| code-smells-project | `GET /health` | 200 | 200 |
| ecommerce-api-legacy | `GET /api/admin/financial-report` sem token | 401 | 401 |
| ecommerce-api-legacy | `GET /api/admin/financial-report` com token inválido | 403 | 403 |
| ecommerce-api-legacy | `GET /api/admin/financial-report` com `X-Admin-Token` válido | 200 | 200 |
| task-manager-api | `GET /tasks` sem token | 401 | 401 |
| task-manager-api | `GET /tasks` com token inválido | 401 | 401 |
| task-manager-api | `POST /login` seguido de `GET /tasks` com Bearer token | 200 | 200 |
| task-manager-api | `GET /reports/summary` com Bearer token | 200 | 200 |

Saída consolidada:

```text
project1_health=200
node_admin_missing=401 node_admin_invalid=403 node_admin_valid=200
task_missing=401 task_invalid=401 task_valid=200 report_valid=200
```

Resultado: **PASS.**

## Testes automatizados

Resultado: **SKIPPED.** Os três projetos não possuem suítes automatizadas configuradas. A validação foi realizada com análise sintática, boot real, regressão de segurança e smoke tests HTTP.

## Conclusão

- Aplicações iniciadas: **PASS — 3/3**.
- Endpoints de saúde e domínio verificados: **PASS**.
- Autenticação e autorização: **PASS**.
- Segredos hardcoded no código ativo: **não detectados**.
