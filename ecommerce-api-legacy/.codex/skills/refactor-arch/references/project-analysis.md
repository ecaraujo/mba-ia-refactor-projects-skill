# Project Analysis Heuristics

Use this file during Phase 1 to detect stack, framework, persistence, domain, architecture, and validation strategy.

## 1. Language detection

### Python
Signals:
- Files: `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py`.
- Extensions: `.py`.
- Imports: `flask`, `fastapi`, `django`, `sqlite3`, `sqlalchemy`, `pytest`.
- Commands: `python app.py`, `flask run`, `pytest`.

### JavaScript / Node.js
Signals:
- Files: `package.json`, `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`.
- Extensions: `.js`, `.mjs`, `.cjs`, `.ts`.
- Imports: `express`, `koa`, `fastify`, `sequelize`, `mongoose`, `jest`, `mocha`.
- Commands: `npm start`, `npm test`, `node src/app.js`.

## 2. Framework detection

### Flask
Signals:
- `from flask import Flask`, `Blueprint`, `request`, `jsonify`.
- `app = Flask(__name__)`.
- Decorators like `@app.route` or `@blueprint.route`.
- Dependencies: `Flask`, `flask-cors`, `flask_sqlalchemy`.

### Express
Signals:
- `require('express')` or `import express from 'express'`.
- `express()` app initialization.
- `app.get`, `app.post`, `router.get`, `router.post`.
- Middleware: `app.use`, `express.json`, `cors`.

## 3. Persistence detection

Look for:
- SQLite: `sqlite3`, `.db`, `sqlite:///`, `connect(...)`.
- SQLAlchemy: `db.Model`, `Column`, `relationship`, `session`.
- Raw SQL: `SELECT`, `INSERT`, `UPDATE`, `DELETE`, cursor usage.
- Mongoose/MongoDB: `mongoose`, `Schema`, `model`, `find`, `aggregate`.
- In-memory storage: global arrays, dictionaries, maps used as databases.
- Files: `.json`, `.csv`, direct filesystem persistence.

## 4. Domain detection

Infer the domain from:
- Route names: `/products`, `/orders`, `/users`, `/tasks`, `/checkout`.
- Model/table/entity names.
- Function names.
- README and API examples.
- Sample HTTP files such as `api.http`.

Produce a concise phrase, for example:
- `E-commerce API: products, users, orders, order items`.
- `Learning/LMS checkout API: courses, cart, checkout, enrollment`.
- `Task Manager API: tasks, users, status, assignment`.

## 5. Architecture mapping

Classify the current architecture as one of:
- `Monolithic single-file`: most responsibilities in one file.
- `God module`: one or two files concentrate route, validation, business, and persistence logic.
- `Route-centric`: routes contain business and persistence logic.
- `Partial MVC`: directories exist but responsibilities leak across layers.
- `Layered service`: services exist but controllers/routes may still be coupled.
- `Clean MVC`: routes/controllers/models/config/errors are separated.
- `Mixed/inconsistent`: multiple patterns without clear boundaries.

## 6. File and LOC analysis

Include only source-relevant files:
- Include: `.py`, `.js`, `.ts`, `.json` configs, `.env.example`, API sample files.
- Exclude: `.git`, `node_modules`, `venv`, `.venv`, `__pycache__`, build outputs, coverage, lockfiles for LOC count unless dependency analysis requires them.

## 7. Entry point detection

Python/Flask candidates:
- `app.py`
- `main.py`
- `wsgi.py`
- `src/app.py`
- app factory `create_app()`

Node/Express candidates:
- `package.json` scripts: `start`, `dev`, `test`
- `src/app.js`
- `src/server.js`
- `index.js`

## 8. Validation strategy detection

Determine:
- Install command.
- Start command.
- Test command.
- Lint command if present.
- Endpoint checks from route map and API sample files.

Report if no test suite exists and use boot + endpoint smoke tests instead.
