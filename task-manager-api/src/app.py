from flask import Flask
from flask_cors import CORS

from database import db
from src.config import settings
from src.middlewares.error_handler import register_error_handlers
from src.routes.report_routes import report_bp
from src.routes.task_routes import task_bp
from src.routes.user_routes import user_bp
from src.utils.time import utc_now


def create_app():
    app = Flask(__name__)
    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=settings.SQLALCHEMY_DATABASE_URI,
        SQLALCHEMY_TRACK_MODIFICATIONS=settings.SQLALCHEMY_TRACK_MODIFICATIONS,
        SECRET_KEY=settings.SECRET_KEY,
        AUTH_TOKEN_MAX_AGE_SECONDS=settings.AUTH_TOKEN_MAX_AGE_SECONDS,
    )

    CORS(app)
    db.init_app(app)
    register_error_handlers(app)
    app.register_blueprint(task_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(report_bp)

    @app.get("/health")
    def health():
        return {"status": "ok", "timestamp": str(utc_now())}

    @app.get("/")
    def index():
        return {"message": "Task Manager API", "version": "1.0"}

    with app.app_context():
        db.create_all()

    return app
