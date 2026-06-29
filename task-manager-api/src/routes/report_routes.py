from flask import Blueprint, jsonify, request

from src.controllers import report_controller
from src.middlewares.auth import require_auth


report_bp = Blueprint("reports", __name__)


@report_bp.get("/reports/summary")
@require_auth
def summary_report():
    body, status = report_controller.summary_report()
    return jsonify(body), status


@report_bp.get("/reports/user/<int:user_id>")
@require_auth
def user_report(user_id):
    body, status = report_controller.user_report(user_id)
    return jsonify(body), status


@report_bp.get("/categories")
@require_auth
def get_categories():
    body, status = report_controller.list_categories()
    return jsonify(body), status


@report_bp.post("/categories")
@require_auth
def create_category():
    body, status = report_controller.create_category(request.get_json(silent=True))
    return jsonify(body), status


@report_bp.put("/categories/<int:cat_id>")
@require_auth
def update_category(cat_id):
    body, status = report_controller.update_category(cat_id, request.get_json(silent=True) or {})
    return jsonify(body), status


@report_bp.delete("/categories/<int:cat_id>")
@require_auth
def delete_category(cat_id):
    body, status = report_controller.delete_category(cat_id)
    return jsonify(body), status
