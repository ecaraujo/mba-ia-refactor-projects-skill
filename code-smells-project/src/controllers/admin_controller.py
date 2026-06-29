from flask import current_app

from src.database import get_db, reset_db
from src.middlewares.error_handler import AppError


def _require_admin(headers):
    expected = current_app.config.get("ADMIN_TOKEN")
    if not expected:
        raise AppError("Admin token não configurado", 403)
    if headers.get("X-Admin-Token") != expected:
        raise AppError("Acesso administrativo negado", 403)


def reset_database(headers):
    _require_admin(headers)
    reset_db()
    return {"mensagem": "Banco de dados resetado", "sucesso": True}, 200


def execute_query(headers, dados):
    _require_admin(headers)
    query = (dados or {}).get("sql", "")
    if not query:
        raise AppError("Query não informada", 400)
    if not query.strip().upper().startswith("SELECT"):
        raise AppError("Apenas consultas SELECT são permitidas", 400)
    rows = get_db().execute(query).fetchall()
    return {"dados": [dict(row) for row in rows], "sucesso": True}, 200
