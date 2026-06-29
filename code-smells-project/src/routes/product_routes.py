from flask import Blueprint, jsonify, request

from src.controllers import product_controller


product_bp = Blueprint("products", __name__)


@product_bp.get("/produtos")
def listar_produtos():
    body, status = product_controller.list_products()
    return jsonify(body), status


@product_bp.get("/produtos/busca")
def buscar_produtos():
    body, status = product_controller.search_products(request.args)
    return jsonify(body), status


@product_bp.get("/produtos/<int:id>")
def buscar_produto(id):
    body, status = product_controller.get_product(id)
    return jsonify(body), status


@product_bp.post("/produtos")
def criar_produto():
    body, status = product_controller.create_product(request.get_json(silent=True))
    return jsonify(body), status


@product_bp.put("/produtos/<int:id>")
def atualizar_produto(id):
    body, status = product_controller.update_product(id, request.get_json(silent=True))
    return jsonify(body), status


@product_bp.delete("/produtos/<int:id>")
def deletar_produto(id):
    body, status = product_controller.delete_product(id)
    return jsonify(body), status

