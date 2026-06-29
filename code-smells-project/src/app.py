from flask import Flask, jsonify
from flask_cors import CORS

from src.config import settings
from src.database import register_database
from src.middlewares.error_handler import register_error_handlers
from src.routes.admin_routes import admin_bp
from src.routes.order_routes import order_bp
from src.routes.product_routes import product_bp
from src.routes.report_routes import report_bp
from src.routes.user_routes import user_bp


def create_app():
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=settings.SECRET_KEY,
        DEBUG=settings.DEBUG,
        DATABASE_PATH=settings.DATABASE_PATH,
        ADMIN_TOKEN=settings.ADMIN_TOKEN,
    )

    CORS(app)
    register_error_handlers(app)
    register_database(app)

    app.register_blueprint(product_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(order_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(admin_bp)

    @app.get("/")
    def index():
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": "1.0.0",
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        })

    return app
