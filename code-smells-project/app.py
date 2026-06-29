from src.app import create_app
from src.config import settings


app = create_app()

def _legacy_index_disabled():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": "1.0.0",
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health"
        }
    })

def _legacy_reset_database_disabled():
    raise RuntimeError("Legacy reset endpoint is disabled; use src.controllers.admin_controller")
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200

def _legacy_executar_query_disabled():
    raise RuntimeError("Legacy query endpoint is disabled; use src.controllers.admin_controller")
    dados = {}
    query = ""
    if not query:
        return jsonify({"erro": "Query não informada"}), 400

    db = None
    cursor = None
    try:
        raise RuntimeError("Legacy arbitrary SQL execution is disabled")
        if query.strip().upper().startswith("SELECT"):
            rows = cursor.fetchall()
            result = [dict(row) for row in rows]
            return jsonify({"dados": result, "sucesso": True}), 200
        else:
            db.commit()
            return jsonify({"mensagem": "Query executada", "sucesso": True}), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

if __name__ == "__main__":
    print("=" * 50)
    print("SERVIDOR INICIADO")
    print(f"Rodando em http://localhost:{settings.PORT}")
    print("=" * 50)

    app.run(host=settings.HOST, port=settings.PORT, debug=settings.DEBUG)
