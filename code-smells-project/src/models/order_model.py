from src.database import get_db


def create(usuario_id, itens):
    db = get_db()
    cursor = db.cursor()
    total = 0

    for item in itens:
        produto = cursor.execute(
            "SELECT * FROM produtos WHERE id = ?",
            (item["produto_id"],),
        ).fetchone()
        if produto is None:
            return {"erro": f"Produto {item['produto_id']} não encontrado"}
        if produto["estoque"] < item["quantidade"]:
            return {"erro": f"Estoque insuficiente para {produto['nome']}"}
        total += produto["preco"] * item["quantidade"]

    try:
        cursor.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
            (usuario_id, total),
        )
        pedido_id = cursor.lastrowid

        for item in itens:
            produto = cursor.execute(
                "SELECT preco FROM produtos WHERE id = ?",
                (item["produto_id"],),
            ).fetchone()
            cursor.execute(
                """
                INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario)
                VALUES (?, ?, ?, ?)
                """,
                (pedido_id, item["produto_id"], item["quantidade"], produto["preco"]),
            )
            cursor.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (item["quantidade"], item["produto_id"]),
            )
        db.commit()
        return {"pedido_id": pedido_id, "total": total}
    except Exception:
        db.rollback()
        raise


def _order_rows(query, params=()):
    rows = get_db().execute(query, params).fetchall()
    result = []
    for row in rows:
        pedido = {
            "id": row["id"],
            "usuario_id": row["usuario_id"],
            "status": row["status"],
            "total": row["total"],
            "criado_em": row["criado_em"],
            "itens": [],
        }
        itens = get_db().execute(
            """
            SELECT ip.produto_id, p.nome AS produto_nome, ip.quantidade, ip.preco_unitario
            FROM itens_pedido ip
            LEFT JOIN produtos p ON p.id = ip.produto_id
            WHERE ip.pedido_id = ?
            """,
            (row["id"],),
        ).fetchall()
        for item in itens:
            pedido["itens"].append({
                "produto_id": item["produto_id"],
                "produto_nome": item["produto_nome"] or "Desconhecido",
                "quantidade": item["quantidade"],
                "preco_unitario": item["preco_unitario"],
            })
        result.append(pedido)
    return result


def find_by_user(usuario_id):
    return _order_rows("SELECT * FROM pedidos WHERE usuario_id = ?", (usuario_id,))


def find_all():
    return _order_rows("SELECT * FROM pedidos")


def update_status(pedido_id, novo_status):
    get_db().execute(
        "UPDATE pedidos SET status = ? WHERE id = ?",
        (novo_status, pedido_id),
    )
    get_db().commit()
    return True

