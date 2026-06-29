from src.models import report_model


def sales_report():
    return {"dados": report_model.sales_report(), "sucesso": True}, 200

