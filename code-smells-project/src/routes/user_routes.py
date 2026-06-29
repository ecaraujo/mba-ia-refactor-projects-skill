from flask import Blueprint, jsonify, request

from src.controllers import user_controller


user_bp = Blueprint("users", __name__)


@user_bp.get("/usuarios")
def listar_usuarios():
    body, status = user_controller.list_users()
    return jsonify(body), status


@user_bp.get("/usuarios/<int:id>")
def buscar_usuario(id):
    body, status = user_controller.get_user(id)
    return jsonify(body), status


@user_bp.post("/usuarios")
def criar_usuario():
    body, status = user_controller.create_user(request.get_json(silent=True))
    return jsonify(body), status


@user_bp.post("/login")
def login():
    body, status = user_controller.login(request.get_json(silent=True))
    return jsonify(body), status

