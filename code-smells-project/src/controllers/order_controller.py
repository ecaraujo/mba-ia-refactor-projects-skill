from src.middlewares.error_handler import AppError
from src.models import order_model
from src.utils.validators import STATUS_PEDIDO_VALIDOS


def create_order(dados):
    if not dados:
        raise AppError("Dados inválidos", 400)
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        raise AppError("Usuario ID é obrigatório", 400)
    if not itens:
        raise AppError("Pedido deve ter pelo menos 1 item", 400)
    for item in itens:
        if "produto_id" not in item or "quantidade" not in item:
            raise AppError("Item deve conter produto_id e quantidade", 400)
        if item["quantidade"] <= 0:
            raise AppError("Quantidade deve ser positiva", 400)

    resultado = order_model.create(usuario_id, itens)
    if "erro" in resultado:
        raise AppError(resultado["erro"], 400, {"erro": resultado["erro"], "sucesso": False})
    return {"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}, 201


def list_user_orders(usuario_id):
    return {"dados": order_model.find_by_user(usuario_id), "sucesso": True}, 200


def list_orders():
    return {"dados": order_model.find_all(), "sucesso": True}, 200


def update_order_status(pedido_id, dados):
    novo_status = (dados or {}).get("status", "")
    if novo_status not in STATUS_PEDIDO_VALIDOS:
        raise AppError("Status inválido", 400)
    order_model.update_status(pedido_id, novo_status)
    return {"sucesso": True, "mensagem": "Status atualizado"}, 200

