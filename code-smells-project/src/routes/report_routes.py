from flask import Blueprint, jsonify

from src.controllers import report_controller


report_bp = Blueprint("reports", __name__)


@report_bp.get("/relatorios/vendas")
def relatorio_vendas():
    body, status = report_controller.sales_report()
    return jsonify(body), status

