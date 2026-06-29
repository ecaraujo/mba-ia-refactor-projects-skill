from src.middlewares.error_handler import AppError
from src.models import user_model


def list_users():
    return {"dados": user_model.find_all(), "sucesso": True}, 200


def get_user(user_id):
    usuario = user_model.find_by_id(user_id)
    if not usuario:
        raise AppError("Usuário não encontrado", 404)
    return {"dados": usuario, "sucesso": True}, 200


def create_user(dados):
    if not dados:
        raise AppError("Dados inválidos", 400)
    nome = dados.get("nome", "")
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not nome or not email or not senha:
        raise AppError("Nome, email e senha são obrigatórios", 400)
    user_id = user_model.create(nome, email, senha)
    return {"dados": {"id": user_id}, "sucesso": True}, 201


def login(dados):
    dados = dados or {}
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not email or not senha:
        raise AppError("Email e senha são obrigatórios", 400)
    usuario = user_model.login(email, senha)
    if not usuario:
        raise AppError("Email ou senha inválidos", 401, {"erro": "Email ou senha inválidos", "sucesso": False})
    return {"dados": usuario, "sucesso": True, "mensagem": "Login OK"}, 200

