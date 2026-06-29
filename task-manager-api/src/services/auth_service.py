from flask import current_app
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from src.middlewares.error_handler import AppError


TOKEN_SALT = "task-manager-auth"


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=TOKEN_SALT)


def create_token(user_id):
    return _serializer().dumps({"sub": user_id})


def verify_token(token):
    try:
        payload = _serializer().loads(
            token,
            max_age=current_app.config["AUTH_TOKEN_MAX_AGE_SECONDS"],
        )
    except SignatureExpired as error:
        raise AppError("Token expirado", 401) from error
    except BadSignature as error:
        raise AppError("Token inválido", 401) from error

    user_id = payload.get("sub") if isinstance(payload, dict) else None
    if not isinstance(user_id, int):
        raise AppError("Token inválido", 401)
    return user_id
