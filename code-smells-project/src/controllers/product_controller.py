from src.middlewares.error_handler import AppError
from src.models import product_model
from src.utils.validators import parse_float, validate_product_payload


def list_products():
    produtos = product_model.find_all()
    return {"dados": produtos, "sucesso": True}, 200


def get_product(product_id):
    produto = product_model.find_by_id(product_id)
    if not produto:
        raise AppError("Produto não encontrado", 404, {"erro": "Produto não encontrado", "sucesso": False})
    return {"dados": produto, "sucesso": True}, 200


def create_product(dados):
    error = validate_product_payload(dados)
    if error:
        raise AppError(error, 400)
    product_id = product_model.create(
        dados["nome"],
        dados.get("descricao", ""),
        dados["preco"],
        dados["estoque"],
        dados.get("categoria", "geral"),
    )
    return {"dados": {"id": product_id}, "sucesso": True, "mensagem": "Produto criado"}, 201


def update_product(product_id, dados):
    if not product_model.find_by_id(product_id):
        raise AppError("Produto não encontrado", 404)
    error = validate_product_payload(dados)
    if error:
        raise AppError(error, 400)
    product_model.update(
        product_id,
        dados["nome"],
        dados.get("descricao", ""),
        dados["preco"],
        dados["estoque"],
        dados.get("categoria", "geral"),
    )
    return {"sucesso": True, "mensagem": "Produto atualizado"}, 200


def delete_product(product_id):
    if not product_model.find_by_id(product_id):
        raise AppError("Produto não encontrado", 404)
    product_model.delete(product_id)
    return {"sucesso": True, "mensagem": "Produto deletado"}, 200


def search_products(args):
    resultados = product_model.search(
        args.get("q", ""),
        args.get("categoria"),
        parse_float(args.get("preco_min")),
        parse_float(args.get("preco_max")),
    )
    return {"dados": resultados, "total": len(resultados), "sucesso": True}, 200

