from functools import wraps

from flask import g, request

from src.middlewares.error_handler import AppError
from src.repositories import user_repository
from src.services import auth_service


def require_auth(view):
    @wraps(view)
    def authenticated_view(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")
        scheme, separator, token = authorization.partition(" ")
        if not separator or scheme.lower() != "bearer" or not token.strip():
            raise AppError("Token de autenticação obrigatório", 401)

        user = user_repository.find_by_id(auth_service.verify_token(token.strip()))
        if not user or not user.active:
            raise AppError("Usuário inválido ou inativo", 401)

        g.current_user = user
        return view(*args, **kwargs)

    return authenticated_view
