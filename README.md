# Refatoração Arquitetural Automatizada com Codex

Este repositório demonstra uma skill portátil para análise, auditoria e refatoração arquitetural de APIs legadas. A skill `refactor-arch` detecta a tecnologia do projeto, identifica problemas de arquitetura, segurança, validação, desempenho e manutenção e, somente após confirmação explícita, conduz uma refatoração incremental para MVC.

Projetos avaliados:

- `code-smells-project`: API de e-commerce em Python e Flask.
- `ecommerce-api-legacy`: API de LMS e checkout em Node.js e Express.
- `task-manager-api`: API de gerenciamento de tarefas em Python, Flask e Flask-SQLAlchemy.

> Estado atual: as Fases 1, 2 e 3 foram executadas nos três projetos. As aplicações foram iniciadas e validadas em 26 de junho de 2026.

## A) Análise Manual

### Projeto 1 — code-smells-project

Stack: Python, Flask 3.1.1, flask-cors 5.0.1 e SQLite.

Domínio: e-commerce com produtos, usuários, pedidos, itens e relatório de vendas.

Arquitetura antes da refatoração: estrutura mista e orientada a rotas, com controllers acoplados ao Flask e um God Module que concentrava persistência e regras de negócio.

| Severidade | Problema | Evidência | Por que é relevante |
|---|---|---|---|
| CRITICAL | Execução arbitrária de SQL | `app.py:59-76` | O endpoint `/admin/query` executa texto recebido na requisição, permitindo ler, alterar ou destruir o banco. |
| CRITICAL | Reset público do banco | `app.py:47-57` | Qualquer cliente pode apagar todas as tabelas sem autenticação ou autorização. |
| CRITICAL | SQL injection no login | `models.py:105-111` | Email e senha são concatenados na query, permitindo manipulação da autenticação. |
| CRITICAL | Segredo exposto pelo health check | `controllers.py:285-290` | A resposta publica a chave secreta, o caminho do banco e o modo debug. |
| CRITICAL | Senhas em texto puro | `models.py:72-101` | Senhas são armazenadas e serializadas, expondo credenciais dos usuários. |
| CRITICAL | God Module | `models.py:1-314` | Um único módulo reúne autenticação, SQL, estoque, pedidos, busca e relatórios. |
| HIGH | Conexão global mutável | `database.py:4-10` | Uma conexão SQLite é compartilhada entre requisições e pode causar condições de corrida. |
| MEDIUM | Consultas N+1 | `models.py:171-200` | Cada pedido consulta seus itens e cada item consulta novamente o produto. |
| MEDIUM | Validação incompleta de pedidos | `controllers.py:188-206` | Produto, quantidade e tipos não são validados antes de alterar estoque e persistência. |
| MEDIUM | Erros duplicados | `controllers.py:5-12` | O padrão `try/except` é repetido e mensagens internas são devolvidas ao cliente. |
| LOW | Números mágicos | `models.py:256-262` | Faixas e percentuais de desconto estão embutidos na implementação. |
| LOW | Import não utilizado | `models.py:1-2` | A dependência morta reduz clareza e aumenta ruído. |

### Projeto 2 — ecommerce-api-legacy

Stack: JavaScript, Node.js, Express 4.22.1 e sqlite3 5.1.7.

Domínio: LMS e e-commerce educacional com usuários, cursos, matrículas, pagamentos e checkout.

Arquitetura antes da refatoração: God Class orientada a rotas; `AppManager` concentrava inicialização do banco, persistência, regras, checkout, relatórios e respostas HTTP.

| Severidade | Problema | Evidência | Por que é relevante |
|---|---|---|---|
| CRITICAL | Credenciais hardcoded | `src/utils.js:1-7` | Senha de banco e chave de pagamento estão versionadas. |
| CRITICAL | Cartão e chave registrados | `src/AppManager.js:43-46` | O log contém o cartão completo e a credencial do gateway. |
| CRITICAL | Hash de senha inseguro | `src/utils.js:17-23` | A função usa Base64 truncado, sem salt e facilmente reversível. |
| CRITICAL | God Class | `src/AppManager.js:4-139` | A classe possui múltiplas responsabilidades e não pode ser testada isoladamente. |
| HIGH | Endpoints administrativos públicos | `src/AppManager.js:80-137` | Relatório financeiro e exclusão de usuário não exigem autorização. |
| HIGH | Checkout sem transação | `src/AppManager.js:50-61` | Falhas intermediárias podem deixar matrícula, pagamento e auditoria inconsistentes. |
| HIGH | Cache global mutável | `src/utils.js:9-15` | Estado compartilhado pode vazar dados e crescer sem controle. |
| MEDIUM | Consultas N+1 | `src/AppManager.js:83-127` | O relatório consulta matrículas por curso e usuário/pagamento por matrícula. |
| MEDIUM | Validação superficial | `src/AppManager.js:28-35` | O checkout não valida tipos, email, senha ou formato do pagamento. |
| MEDIUM | Erros inconsistentes | `src/AppManager.js:92-106` | Falhas de callbacks são ignoradas ou tratadas com respostas diferentes. |
| LOW | Nomes pouco descritivos | `src/AppManager.js:28-33` | Variáveis como `u`, `e`, `p`, `cid` e `cc` ocultam a intenção. |
| LOW | Código morto | `src/AppManager.js:1-2` | `totalRevenue` é importado, mas não utilizado. |

### Projeto 3 — task-manager-api

Stack: Python, Flask 3.0.0, Flask-SQLAlchemy 3.1.1, Marshmallow 3.20.1 e SQLite.

Domínio: gerenciamento de usuários, tarefas, categorias, prioridades, relatórios e notificações.

Arquitetura antes da refatoração: MVC parcial e orientado a rotas. Havia models, services e blueprints, mas as routes ainda concentravam validação, fluxo e persistência.

| Severidade | Problema | Evidência | Por que é relevante |
|---|---|---|---|
| CRITICAL | Chave Flask hardcoded | `app.py:11-14` | Uma chave conhecida compromete sessões e artefatos assinados. |
| CRITICAL | Credenciais SMTP hardcoded | `services/notification_service.py:5-17` | Usuário e senha de email estão expostos no repositório. |
| CRITICAL | Senhas com MD5 | `models/user.py:27-32` | MD5 é rápido, sem salt e inadequado para senhas. |
| CRITICAL | Hash de senha serializado | `models/user.py:16-25` | Endpoints que usam `to_dict()` expõem hashes para ataques offline. |
| CRITICAL | Autenticação fictícia | `routes/user_routes.py:185-211` | O token é previsível e nenhuma rota o valida. |
| HIGH | Regras e persistência nas routes | `routes/task_routes.py:85-154` | O blueprint atua como view, controller e repository. |
| MEDIUM | N+1 na listagem | `routes/task_routes.py:14-52` | Cada tarefa dispara consultas para usuário e categoria. |
| MEDIUM | N+1 nos relatórios | `routes/report_routes.py:53-68` | Uma consulta de tarefas é executada para cada usuário. |
| MEDIUM | Busca sem validação | `routes/task_routes.py:240-265` | Conversões diretas transformam entradas inválidas em erros 500. |
| MEDIUM | API legada do SQLAlchemy | `routes/task_routes.py:65-67` | `Query.get()` é legado no SQLAlchemy 2.x. |
| LOW | Validação duplicada | `utils/helpers.py:57-115` | Validadores existentes não são reutilizados pelas routes. |
| LOW | Imports não utilizados | `routes/task_routes.py:1-7` | Dependências mortas aumentam ruído. |

## B) Construção da Skill

### Decisões de design

A skill foi organizada em três fases com um gate humano obrigatório:

1. **Análise:** detecta linguagem, framework, dependências, domínio, persistência, arquitetura, entry point e estratégia de validação.
2. **Auditoria:** cruza o código com um catálogo de anti-patterns, registra evidências exatas e salva um relatório.
3. **Refatoração MVC:** somente após confirmação explícita, aplica mudanças incrementais e valida sintaxe, boot e endpoints.

O arquivo principal está em `.codex/skills/refactor-arch/SKILL.md`. O conhecimento foi separado em referências:

```text
.codex/skills/refactor-arch/
├── SKILL.md
└── references/
    ├── project-analysis.md
    ├── anti-patterns-catalog.md
    ├── audit-report-template.md
    ├── mvc-architecture-guidelines.md
    ├── refactoring-playbook.md
    └── validation-checklist.md
```

Cada finding exige identificador, severidade, categoria, anti-pattern, arquivo e linha, evidência, descrição, impacto, recomendação e camada alvo.

### Anti-patterns incluídos

| ID | Anti-pattern | Motivo |
|---|---|---|
| AP-001 | God Module/Class/Method | Detectar concentração de responsabilidades e violação de SRP/MVC. |
| AP-002 | Segredos hardcoded | Evitar exposição de chaves, senhas e tokens. |
| AP-003 | SQL injection | Priorizar falhas que comprometem confidencialidade e integridade. |
| AP-004 | Negócio em routes/controllers | Identificar fronteiras MVC incorretas. |
| AP-005 | Acoplamento forte | Encontrar dependências concretas dispersas e ausência de composition root. |
| AP-006 | Estado global mutável | Detectar riscos de concorrência e vazamento. |
| AP-007 | Validação ausente | Impedir dados inválidos e erros internos provocados pelo cliente. |
| AP-008 | Consultas N+1 | Identificar degradação de desempenho. |
| AP-009 | Lógica duplicada | Reduzir divergência de regras. |
| AP-010 | API deprecated | Facilitar migrações e evitar quebras futuras. |
| AP-011 | Erros inconsistentes | Promover contratos HTTP previsíveis. |
| AP-012 | Baixa legibilidade | Capturar números mágicos, nomes ruins e código morto. |

### Agnosticismo de tecnologia

A skill não assume previamente uma linguagem. A detecção usa manifests, extensões, imports, rotas, entry points e dependências. As responsabilidades alvo são descritas de forma independente de framework:

- **Model/Repository:** domínio e persistência.
- **View/Route:** adaptação HTTP.
- **Controller:** orquestração dos casos de uso.
- **Config:** ambiente e configuração.
- **Middleware:** erros, autenticação e preocupações transversais.

Os comandos de validação são inferidos conforme a stack. Flask utiliza `python app.py` e `python -m compileall`; Node.js utiliza `npm start` e `node --check`. `pytest` ou `npm test` só são executados quando uma suíte ou script de teste realmente existe.

### Desafios encontrados

- Os projetos possuem níveis muito diferentes de organização.
- Nem todos têm testes automatizados, exigindo boot e smoke tests.
- Problemas de segurança coexistem com contratos HTTP que precisam ser preservados.
- APIs deprecated só podem ser confirmadas após relacionar uso e versão instalada.
- A Fase 2 precisa gerar documentação sem alterar código, exigindo um gate explícito.

## C) Resultados

### Resumo dos relatórios

| Projeto | Arquivos | LOC | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| code-smells-project | 4 | ~780 | 6 | 1 | 3 | 2 | 12 |
| ecommerce-api-legacy | 5 | ~224 | 4 | 3 | 3 | 2 | 12 |
| task-manager-api | 15 | ~1158 | 5 | 1 | 4 | 2 | 12 |
| **Total** | **24** | **~2162** | **15** | **5** | **10** | **6** | **36** |

Relatórios:

- [`reports/audit-project-1.md`](reports/audit-project-1.md)
- [`reports/audit-project-2.md`](reports/audit-project-2.md)
- [`reports/audit-project-3.md`](reports/audit-project-3.md)
- [`reports/audit-validation-checklist.md`](reports/audit-validation-checklist.md)

### Comparação antes/depois

A Fase 3 foi executada com estruturas MVC adaptadas para APIs, entry points compatíveis e configuração externalizada.

| Projeto | Antes | Depois — implementado |
|---|---|---|
| code-smells-project | Controllers acoplados, conexão global e God Module | `src/app.py`, config, routes finas, controllers por domínio, models, utilitários e error handler |
| ecommerce-api-legacy | `AppManager` concentra banco, rotas, checkout e relatórios | `src/app.js`, config, adaptador de banco, models, routes, controllers, services, utilitários e middleware |
| task-manager-api | Models e blueprints existem, mas routes concentram regras | `src/app.py`, config, controllers, repositories, routes, serviço de autenticação, utilitários e error handler |

### Checklist de validação

#### Fases 1 e 2

| Critério | Resultado |
|---|---|
| Linguagens, frameworks e domínios detectados | PASS — 3/3 |
| Número de arquivos analisados conferido | PASS — 4, 5 e 15 |
| Relatórios seguem o template | PASS |
| Findings possuem arquivos e linhas exatos | PASS |
| Ordem CRITICAL → HIGH → MEDIUM → LOW | PASS |
| Pelo menos 5 findings por projeto | PASS — 12 por projeto |
| APIs deprecated verificadas | PASS — aplicável ao projeto 3 |
| Pausa antes da Fase 3 | PASS |

#### Fase 3

| Critério | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Estrutura MVC | PASS | PASS | PASS |
| Configuração extraída | PASS | PASS | PASS |
| Models abstraem dados | PASS | PASS | PASS |
| Views/Routes separadas | PASS | PASS | PASS |
| Controllers concentram fluxo | PASS | PASS | PASS |
| Error handling centralizado | PASS | PASS | PASS |
| Entry point claro | PASS | PASS | PASS |
| Aplicação inicia | PASS — porta 5000 | PASS — porta 3000 | PASS — porta 5001 |
| Endpoints respondem | PASS | PASS | PASS |

### Screenshots e logs

Evidências executadas em 26 de junho de 2026:

- Python AST: `PYTHON_AST_OK`.
- JavaScript: `node --check` executado em todos os arquivos de `src/`, sem erros.
- Segredos hardcoded: `HARDCODED_SECRET_SCAN_OK`; chaves Flask ausentes são geradas de forma efêmera e a chave de gateway não possui fallback versionado.
- Orquestrador: `.\scripts\start-applications.ps1 -SkipInstall -ReseedTaskManager`, exit code `0`.
- `code-smells-project`: `GET /health`, `GET /produtos` e `POST /login` retornaram HTTP 200.
- `ecommerce-api-legacy`: `GET /api/admin/financial-report` e `POST /api/checkout` retornaram HTTP 200.
- `task-manager-api`: `GET /health`, `GET /tasks` e `POST /login` retornaram HTTP 200; `POST /tasks` retornou HTTP 201.
- Autorização administrativa Node: sem token `401`, token incorreto `403` e `X-Admin-Token` válido `200`.
- Autenticação do Task Manager: rotas protegidas sem token `401`; login seguido de `Authorization: Bearer <token>` retornou `200` em `/tasks` e `/reports/summary`.
- Logs de execução: `.runtime/*.out.log` e `.runtime/*.err.log`.
- Evidência versionável: [`reports/evidence/validation-2026-06-29.md`](reports/evidence/validation-2026-06-29.md).

Não existem suítes automatizadas nos projetos; esse item permanece `SKIPPED`, substituído por validação estática, boot e smoke tests.

## D) Como Executar

### Pré-requisitos

- Git;
- OpenAI Codex instalado e autenticado;
- Python 3 e `pip` para os projetos Flask;
- Node.js e `npm` para o projeto Express;
- PowerShell, Bash ou terminal equivalente.

### Executar a skill

Em cada projeto, abra o Codex:

```powershell
cd code-smells-project
codex
```

```powershell
cd ecommerce-api-legacy
codex
```

```powershell
cd task-manager-api
codex
```

Use o prompt:

```text
Execute a skill refactor-arch neste repositório.
Siga exatamente .codex/skills/refactor-arch/SKILL.md.
Execute as Fases 1 e 2, gere o relatório e pare antes da Fase 3.
```

### Instalar e iniciar os projetos

Para preparar dependências, inicializar os bancos na ordem correta, subir as três APIs em portas diferentes e validar o boot automaticamente, execute na raiz:

```powershell
.\scripts\start-applications.ps1
```

Para definir explicitamente o token administrativo usado pelos projetos 1 e 2:

```powershell
$env:ADMIN_TOKEN = Read-Host 'ADMIN_TOKEN'
.\scripts\start-applications.ps1
```

Quando `ADMIN_TOKEN` não é informado, o orquestrador gera um valor efêmero apenas para a execução local. Os endpoints administrativos usam o header `X-Admin-Token`.

Portas utilizadas pelo orquestrador:

```text
code-smells-project:   http://127.0.0.1:5000
ecommerce-api-legacy: http://127.0.0.1:3000
task-manager-api:     http://127.0.0.1:5001
```

O seed do Task Manager só é executado quando o banco ainda não existe. Para recriar intencionalmente os dados:

```powershell
.\scripts\start-applications.ps1 -ReseedTaskManager
```

Para encerrar os três processos iniciados pelo script:

```powershell
.\scripts\start-applications.ps1 -Stop
```

Os logs e PIDs transitórios ficam em `.runtime/`, que não é versionado. O resultado sanitizado da validação deve ser mantido em `reports/evidence/`.

Também é possível iniciar cada projeto manualmente:

Projeto 1:

```powershell
cd code-smells-project
pip install -r requirements.txt
python app.py
```

Projeto 2:

```powershell
cd ecommerce-api-legacy
npm install
npm start
```

Projeto 3:

```powershell
cd task-manager-api
pip install -r requirements.txt
python seed.py
python app.py
```

### Autorizar a Fase 3

Ao final da auditoria, a skill pergunta:

```text
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

Responda `y` somente após revisar o relatório. A Fase 3 deve preservar rotas, métodos HTTP, payloads, respostas, status e comandos de inicialização.

### Validar a refatoração

Projeto 1 — Python:

```powershell
cd code-smells-project
python -m compileall -q app.py src
python app.py
```

Projeto 2 — Node.js:

```powershell
cd ecommerce-api-legacy
Get-ChildItem src -Recurse -Filter *.js | ForEach-Object { node --check $_.FullName }
npm start
```

Projeto 3 — Python:

```powershell
cd task-manager-api
python -m compileall -q app.py src models routes services
python app.py
```

Os projetos não possuem suítes automatizadas configuradas; por isso, `pytest` e `npm test` ficam registrados como `SKIPPED`, seguidos de boot e smoke tests.

Smoke tests principais:

```text
Projeto 1: GET /produtos, POST /usuarios, POST /login, POST /pedidos, GET /health
Projeto 2: POST /api/checkout; GET /api/admin/financial-report e DELETE /api/users/1 com X-Admin-Token
Projeto 3: POST /login; depois GET /tasks, POST /tasks e GET /reports/summary com Authorization: Bearer <token>; GET /health é público
```

Após a Fase 3, cada validação deve registrar comando, evidência e resultado `PASS`, `FAIL` ou `SKIPPED`.

## Regras de segurança e controle

- As Fases 1 e 2 não modificam código-fonte.
- A Fase 3 exige confirmação explícita.
- Nenhum sucesso de teste, boot ou endpoint pode ser declarado sem execução.
- Mudanças devem preservar o comportamento externo.
- Findings CRITICAL e HIGH devem ser removidos ou mitigados antes da conclusão.
