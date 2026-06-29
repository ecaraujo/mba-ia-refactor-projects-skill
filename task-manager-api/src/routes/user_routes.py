from flask import Blueprint, jsonify, request

from src.controllers import user_controller
from src.middlewares.auth import require_auth


user_bp = Blueprint("users", __name__)


@user_bp.get("/users")
@require_auth
def get_users():
    body, status = user_controller.list_users()
    return jsonify(body), status


@user_bp.get("/users/<int:user_id>")
@require_auth
def get_user(user_id):
    body, status = user_controller.get_user(user_id)
    return jsonify(body), status


@user_bp.post("/users")
def create_user():
    body, status = user_controller.create_user(request.get_json(silent=True))
    return jsonify(body), status


@user_bp.put("/users/<int:user_id>")
@require_auth
def update_user(user_id):
    body, status = user_controller.update_user(user_id, request.get_json(silent=True))
    return jsonify(body), status


@user_bp.delete("/users/<int:user_id>")
@require_auth
def delete_user(user_id):
    body, status = user_controller.delete_user(user_id)
    return jsonify(body), status


@user_bp.get("/users/<int:user_id>/tasks")
@require_auth
def get_user_tasks(user_id):
    body, status = user_controller.get_user_tasks(user_id)
    return jsonify(body), status


@user_bp.post("/login")
def login():
    body, status = user_controller.login(request.get_json(silent=True))
    return jsonify(body), status
