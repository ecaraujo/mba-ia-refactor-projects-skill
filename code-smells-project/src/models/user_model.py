from src.database import get_db
from werkzeug.security import check_password_hash, generate_password_hash


def _row_to_user(row, include_password=False):
    if not row:
        return None
    data = {
        "id": row["id"],
        "nome": row["nome"],
        "email": row["email"],
        "tipo": row["tipo"],
        "criado_em": row["criado_em"],
    }
    if include_password:
        data["senha"] = row["senha"]
    return data


def find_all():
    rows = get_db().execute("SELECT * FROM usuarios").fetchall()
    return [_row_to_user(row) for row in rows]


def find_by_id(user_id):
    row = get_db().execute("SELECT * FROM usuarios WHERE id = ?", (user_id,)).fetchone()
    return _row_to_user(row)


def create(nome, email, senha, tipo="cliente"):
    cursor = get_db().execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (nome, email, generate_password_hash(senha), tipo),
    )
    get_db().commit()
    return cursor.lastrowid


def login(email, senha):
    row = get_db().execute(
        "SELECT * FROM usuarios WHERE email = ?",
        (email,),
    ).fetchone()
    if not row:
        return None

    stored_password = row["senha"]
    if stored_password.startswith(("scrypt:", "pbkdf2:")):
        valid = check_password_hash(stored_password, senha)
    else:
        valid = stored_password == senha
        if valid:
            get_db().execute(
                "UPDATE usuarios SET senha = ? WHERE id = ?",
                (generate_password_hash(senha), row["id"]),
            )
            get_db().commit()

    if not valid:
        return None
    return _row_to_user(row)
