# Architecture Audit Report — code-smells-project

## 1. Executive Summary

- Project: `code-smells-project`
- Stack: `Python + Flask 3.1.1 + flask-cors 5.0.1`
- Domain: `API de e-commerce com produtos, usuários, pedidos, itens e relatório de vendas`
- Architecture: `Mixed/route-centric, com controllers HTTP e um God Module de persistência e negócio`
- Files analyzed: `4`
- Estimated LOC: `~780`
- Audit date: `2026-06-25`

## 2. Severity Summary

| Severity | Count |
|---|---:|
| CRITICAL | 6 |
| HIGH | 1 |
| MEDIUM | 3 |
| LOW | 2 |
| Total | 12 |

## 3. Findings

### F-001 — [CRITICAL] Endpoint executa SQL arbitrário sem autenticação

- ID: `F-001`
- Category: `Security`
- Anti-pattern: `AP-003 — SQL Injection / Unsafe Query Construction`
- File: `code-smells-project/app.py:59-76`
- Evidence:

```text
O campo "sql" do corpo da requisição é passado diretamente para cursor.execute(query).
```

- Description: O endpoint público aceita qualquer instrução SQL, incluindo leitura e escrita.
- Impact: Permite exfiltração, alteração ou destruição completa dos dados, contornando regras de negócio.
- Recommendation: Remover o endpoint do runtime público ou substituí-lo por operações administrativas autenticadas e explicitamente permitidas.
- Refactoring target: `Controller`

### F-002 — [CRITICAL] Reset destrutivo do banco não possui autorização

- ID: `F-002`
- Category: `Security`
- Anti-pattern: `Authentication/authorization bypass`
- File: `code-smells-project/app.py:47-57`
- Evidence:

```text
POST /admin/reset-db executa DELETE nas quatro tabelas sem validar identidade ou papel.
```

- Description: Uma rota pública apaga todos os dados da aplicação.
- Impact: Qualquer cliente pode provocar perda integral de dados.
- Recommendation: Remover a rota do servidor público ou protegê-la com autenticação e autorização administrativa.
- Refactoring target: `Middleware`

### F-003 — [CRITICAL] Login vulnerável a SQL injection

- ID: `F-003`
- Category: `Security`
- Anti-pattern: `AP-003 — SQL Injection / Unsafe Query Construction`
- File: `code-smells-project/models.py:105-111`
- Evidence:

```text
"SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"
```

- Description: Credenciais fornecidas pelo cliente são concatenadas diretamente na consulta.
- Impact: Um atacante pode burlar a autenticação e manipular a consulta.
- Recommendation: Usar placeholders SQLite e manter toda construção de query em repository parametrizado.
- Refactoring target: `Repository`

### F-004 — [CRITICAL] Chave secreta e detalhes internos são expostos pelo health check

- ID: `F-004`
- Category: `Security`
- Anti-pattern: `AP-002 — Hardcoded Secrets or Credentials`
- File: `code-smells-project/controllers.py:285-290`
- Evidence:

```text
A resposta inclui db_path, debug=true e secret_key="minha-chave-super-secreta-123".
```

- Description: O health check publica a mesma chave configurada em `app.py:7`.
- Impact: Expõe material criptográfico e informações operacionais sensíveis.
- Recommendation: Externalizar segredos e restringir a resposta de saúde a informações não sensíveis.
- Refactoring target: `Config`

### F-005 — [CRITICAL] Senhas são armazenadas e serializadas em texto puro

- ID: `F-005`
- Category: `Security`
- Anti-pattern: `Sensitive data exposure`
- File: `code-smells-project/models.py:72-101`
- Evidence:

```text
As consultas de usuários incluem o campo "senha" diretamente nos objetos retornados.
```

- Description: A aplicação persiste senhas sem hash e as devolve por endpoints de usuário.
- Impact: Um acesso à API ou ao banco revela credenciais reutilizáveis.
- Recommendation: Usar hash adaptativo e remover senha de toda serialização pública.
- Refactoring target: `Model`

### F-006 — [CRITICAL] God Module concentra múltiplos domínios e responsabilidades

- ID: `F-006`
- Category: `Architecture`
- Anti-pattern: `AP-001 — God Module / God Class / God Method`
- File: `code-smells-project/models.py:1-314`
- Evidence:

```text
O módulo reúne SQL, serialização, autenticação, estoque, pedidos, busca e relatório financeiro.
```

- Description: Produtos, usuários, pedidos e relatórios compartilham um único módulo.
- Impact: Gera forte acoplamento e impede testes e mudanças isoladas.
- Recommendation: Separar models/repositories por domínio e mover orquestração para controllers.
- Refactoring target: `Model`

### F-007 — [HIGH] Conexão SQLite global é compartilhada entre requisições

- ID: `F-007`
- Category: `Architecture`
- Anti-pattern: `AP-006 — Global Mutable State`
- File: `code-smells-project/database.py:4-10`
- Evidence:

```text
db_connection é global e usa check_same_thread=False.
```

- Description: Todas as requisições reutilizam a mesma conexão e estado transacional.
- Impact: Pode causar condições de corrida e commits cruzados sob concorrência.
- Recommendation: Gerenciar uma conexão por contexto de requisição e fechá-la no teardown.
- Refactoring target: `Repository`

### F-008 — [MEDIUM] Listagem de pedidos executa consultas N+1 aninhadas

- ID: `F-008`
- Category: `Performance`
- Anti-pattern: `AP-008 — N+1 Query Pattern`
- File: `code-smells-project/models.py:171-200`
- Evidence:

```text
Para cada pedido busca itens; para cada item busca novamente o produto.
```

- Description: O número de consultas cresce com pedidos e itens.
- Impact: O endpoint degrada rapidamente conforme a base aumenta.
- Recommendation: Usar JOINs ou consultas em lote e agrupar o resultado em memória.
- Refactoring target: `Repository`

### F-009 — [MEDIUM] Payload de pedido não valida tipos e quantidades

- ID: `F-009`
- Category: `Validation`
- Anti-pattern: `AP-007 — Missing Request Validation`
- File: `code-smells-project/controllers.py:188-206`
- Evidence:

```text
Somente usuario_id e lista não vazia são verificados; produto_id e quantidade não possuem schema.
```

- Description: Itens malformados ou quantidades inválidas alcançam a lógica de estoque.
- Impact: Pode causar erros 500, estoque incorreto e dados inválidos.
- Recommendation: Validar estrutura, tipos, IDs e quantidade positiva na borda HTTP.
- Refactoring target: `View/Route`

### F-010 — [MEDIUM] Tratamento de erros é duplicado e vaza exceções

- ID: `F-010`
- Category: `Maintainability`
- Anti-pattern: `AP-011 — Inconsistent Error Handling`
- File: `code-smells-project/controllers.py:5-12`
- Evidence:

```text
Cada controller repete try/except e retorna str(e) ao cliente.
```

- Description: Não existe handler central e os formatos de erro variam.
- Impact: Duplica código e pode expor detalhes internos do banco.
- Recommendation: Criar exceções de aplicação e error handler Flask centralizado.
- Refactoring target: `Middleware`

### F-011 — [LOW] Política financeira contém números mágicos

- ID: `F-011`
- Category: `Maintainability`
- Anti-pattern: `AP-012 — Magic Numbers / Poor Naming / Low Readability`
- File: `code-smells-project/models.py:256-262`
- Evidence:

```text
Limites 10000/5000/1000 e taxas 0.1/0.05/0.02 estão embutidos na função.
```

- Description: As faixas de desconto não possuem nomes ou configuração.
- Impact: Mudanças de negócio exigem edição direta da implementação.
- Recommendation: Extrair constantes de domínio com nomes explícitos.
- Refactoring target: `Model`

### F-012 — [LOW] Dependência importada não é utilizada

- ID: `F-012`
- Category: `Maintainability`
- Anti-pattern: `AP-012 — Magic Numbers / Poor Naming / Low Readability`
- File: `code-smells-project/models.py:1-2`
- Evidence:

```text
sqlite3 é importado, mas o módulo utiliza somente get_db().
```

- Description: O import morto adiciona ruído ao módulo.
- Impact: Reduz clareza e sugere dependência inexistente.
- Recommendation: Remover imports não utilizados durante a refatoração.
- Refactoring target: `Model`

## 4. Recommended Refactoring Plan

1. Bloquear as superfícies administrativas inseguras e externalizar configurações.
2. Parametrizar todas as queries e migrar o armazenamento de senha.
3. Separar models/repositories, controllers e routes por domínio.
4. Centralizar validação e tratamento de erros.
5. Otimizar consultas preservando rotas, payloads, respostas e status atuais.

## 5. MVC Target Structure

```text
code-smells-project/
├── app.py
└── src/
    ├── app.py
    ├── config/settings.py
    ├── controllers/
    ├── models/
    ├── repositories/
    ├── routes/
    ├── middlewares/error_handler.py
    └── utils/validators.py
```

## 6. Validation Plan

- Boot command: `python app.py`
- Test command: `not available; use python -m compileall . plus boot/API smoke tests`
- Endpoint smoke tests:
  - `GET /produtos`
  - `POST /usuarios`
  - `POST /login`
  - `POST /pedidos`
  - `GET /relatorios/vendas`
  - `GET /health`

## 7. Confirmation Gate

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]

## 8. Phase 3 Refactoring Result

### Changes Applied

- Added `src/config`, `src/models`, `src/controllers`, `src/routes`, `src/middlewares`, and `src/utils`.
- Preserved `app.py` as the compatible entry point.
- Replaced the global SQLite connection with Flask application-context lifecycle.
- Replaced concatenated SQL with parameterized statements.
- Added centralized error handling and request validation.
- Removed password and secret disclosure from public responses.
- Added password hashing with automatic migration for legacy plaintext records.
- Protected administrative routes with `X-Admin-Token`; arbitrary writes are no longer accepted.
- Removed the versioned Flask secret fallback; local boot now generates an ephemeral key when `SECRET_KEY` is absent.

### Validation Result

| Check | Command/Evidence | Result | Notes |
|---|---|---|---|
| Syntax | Python `ast.parse` over source files | PASS | No syntax errors |
| Boot | `start-applications.ps1 -SkipInstall -ReseedTaskManager` | PASS | Port 5000 |
| Tests | Automated suite | SKIPPED | No test suite exists |
| Endpoint smoke | `GET /health`, `GET /produtos`, `POST /login` | PASS | HTTP 200 |
| Audit regression | Active `src/` implementation reviewed | PASS | Critical SQL/config/global-connection issues mitigated |
| Hardcoded secrets | Active source scan | PASS | `HARDCODED_SECRET_SCAN_OK` |
| Versioned evidence | `reports/evidence/validation-2026-06-29.md` | PASS | Sanitized boot, static and HTTP results |
