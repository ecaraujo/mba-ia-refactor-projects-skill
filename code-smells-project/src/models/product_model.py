from src.database import get_db


def _row_to_product(row):
    if not row:
        return None
    return {
        "id": row["id"],
        "nome": row["nome"],
        "descricao": row["descricao"],
        "preco": row["preco"],
        "estoque": row["estoque"],
        "categoria": row["categoria"],
        "ativo": row["ativo"],
        "criado_em": row["criado_em"],
    }


def find_all():
    rows = get_db().execute("SELECT * FROM produtos").fetchall()
    return [_row_to_product(row) for row in rows]


def find_by_id(product_id):
    row = get_db().execute("SELECT * FROM produtos WHERE id = ?", (product_id,)).fetchone()
    return _row_to_product(row)


def create(nome, descricao, preco, estoque, categoria):
    cursor = get_db().execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (nome, descricao, preco, estoque, categoria),
    )
    get_db().commit()
    return cursor.lastrowid


def update(product_id, nome, descricao, preco, estoque, categoria):
    get_db().execute(
        """
        UPDATE produtos
        SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ?
        WHERE id = ?
        """,
        (nome, descricao, preco, estoque, categoria, product_id),
    )
    get_db().commit()
    return True


def delete(product_id):
    get_db().execute("DELETE FROM produtos WHERE id = ?", (product_id,))
    get_db().commit()
    return True


def search(termo, categoria=None, preco_min=None, preco_max=None):
    clauses = ["1=1"]
    params = []
    if termo:
        clauses.append("(nome LIKE ? OR descricao LIKE ?)")
        params.extend([f"%{termo}%", f"%{termo}%"])
    if categoria:
        clauses.append("categoria = ?")
        params.append(categoria)
    if preco_min is not None:
        clauses.append("preco >= ?")
        params.append(preco_min)
    if preco_max is not None:
        clauses.append("preco <= ?")
        params.append(preco_max)

    rows = get_db().execute(f"SELECT * FROM produtos WHERE {' AND '.join(clauses)}", params).fetchall()
    return [_row_to_product(row) for row in rows]

