from flask import Blueprint, jsonify, request

from src.controllers import admin_controller, health_controller


admin_bp = Blueprint("admin", __name__)


@admin_bp.get("/health")
def health_check():
    body, status = health_controller.health()
    return jsonify(body), status


@admin_bp.post("/admin/reset-db")
def reset_database():
    body, status = admin_controller.reset_database(request.headers)
    return jsonify(body), status


@admin_bp.post("/admin/query")
def executar_query():
    body, status = admin_controller.execute_query(request.headers, request.get_json(silent=True))
    return jsonify(body), status

