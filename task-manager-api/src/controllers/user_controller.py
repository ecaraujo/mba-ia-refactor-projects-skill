import re

from models.user import User
from src.middlewares.error_handler import AppError
from src.repositories import user_repository
from src.services import auth_service


VALID_ROLES = ["user", "admin", "manager"]


def list_users():
    result = []
    for user in user_repository.find_all():
        result.append({
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "active": user.active,
            "created_at": str(user.created_at),
            "task_count": len(user.tasks),
        })
    return result, 200


def get_user(user_id):
    user = user_repository.find_by_id(user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)
    data = user.to_dict()
    data["tasks"] = [task.to_dict() for task in user_repository.tasks_for_user(user_id)]
    return data, 200


def create_user(data):
    if not data:
        raise AppError("Dados inválidos", 400)
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "user")
    if not name:
        raise AppError("Nome é obrigatório", 400)
    if not email:
        raise AppError("Email é obrigatório", 400)
    if not password:
        raise AppError("Senha é obrigatória", 400)
    if not re.match(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$", email):
        raise AppError("Email inválido", 400)
    if len(password) < 4:
        raise AppError("Senha deve ter no mínimo 4 caracteres", 400)
    if user_repository.find_by_email(email):
        raise AppError("Email já cadastrado", 409)
    if role not in VALID_ROLES:
        raise AppError("Role inválido", 400)

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    try:
        user_repository.add(user)
        return user.to_dict(), 201
    except Exception:
        user_repository.rollback()
        raise AppError("Erro ao criar usuário", 500)


def update_user(user_id, data):
    user = user_repository.find_by_id(user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)
    if not data:
        raise AppError("Dados inválidos", 400)
    if "name" in data:
        user.name = data["name"]
    if "email" in data:
        if not re.match(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$", data["email"]):
            raise AppError("Email inválido", 400)
        existing = user_repository.find_by_email(data["email"])
        if existing and existing.id != user_id:
            raise AppError("Email já cadastrado", 409)
        user.email = data["email"]
    if "password" in data:
        if len(data["password"]) < 4:
            raise AppError("Senha muito curta", 400)
        user.set_password(data["password"])
    if "role" in data:
        if data["role"] not in VALID_ROLES:
            raise AppError("Role inválido", 400)
        user.role = data["role"]
    if "active" in data:
        user.active = data["active"]
    try:
        user_repository.commit()
        return user.to_dict(), 200
    except Exception:
        user_repository.rollback()
        raise AppError("Erro ao atualizar", 500)


def delete_user(user_id):
    user = user_repository.find_by_id(user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)
    try:
        for task in user_repository.tasks_for_user(user_id):
            user_repository.db.session.delete(task)
        user_repository.delete(user)
        return {"message": "Usuário deletado com sucesso"}, 200
    except Exception:
        user_repository.rollback()
        raise AppError("Erro ao deletar", 500)


def get_user_tasks(user_id):
    user = user_repository.find_by_id(user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)
    return [task.to_dict() | {"overdue": task.is_overdue()} for task in user_repository.tasks_for_user(user_id)], 200


def login(data):
    if not data:
        raise AppError("Dados inválidos", 400)
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        raise AppError("Email e senha são obrigatórios", 400)
    user = user_repository.find_by_email(email)
    if not user or not user.check_password(password):
        raise AppError("Credenciais inválidas", 401)
    if not user.active:
        raise AppError("Usuário inativo", 403)
    return {
        "message": "Login realizado com sucesso",
        "user": user.to_dict(),
        "token": auth_service.create_token(user.id),
    }, 200
