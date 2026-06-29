from datetime import datetime

from models.task import Task
from src.middlewares.error_handler import AppError
from src.repositories import task_repository
from src.utils.time import utc_now


VALID_STATUSES = ["pending", "in_progress", "done", "cancelled"]


def _task_details(task, include_names=False):
    data = task.to_dict()
    data["overdue"] = task.is_overdue()
    if include_names:
        data["user_name"] = task.user.name if task.user else None
        data["category_name"] = task.category.name if task.category else None
    return data


def list_tasks():
    return [_task_details(task, include_names=True) for task in task_repository.find_all()], 200


def get_task(task_id):
    task = task_repository.find_by_id(task_id)
    if not task:
        raise AppError("Task não encontrada", 404)
    return _task_details(task), 200


def create_task(data):
    if not data:
        raise AppError("Dados inválidos", 400)
    title = data.get("title")
    if not title:
        raise AppError("Título é obrigatório", 400)
    if len(title) < 3:
        raise AppError("Título muito curto", 400)
    if len(title) > 200:
        raise AppError("Título muito longo", 400)

    status = data.get("status", "pending")
    priority = data.get("priority", 3)
    user_id = data.get("user_id")
    category_id = data.get("category_id")

    if status not in VALID_STATUSES:
        raise AppError("Status inválido", 400)
    if priority < 1 or priority > 5:
        raise AppError("Prioridade deve ser entre 1 e 5", 400)
    if user_id and not task_repository.find_user(user_id):
        raise AppError("Usuário não encontrado", 404)
    if category_id and not task_repository.find_category(category_id):
        raise AppError("Categoria não encontrada", 404)

    task = Task(
        title=title,
        description=data.get("description", ""),
        status=status,
        priority=priority,
        user_id=user_id,
        category_id=category_id,
    )
    due_date = data.get("due_date")
    if due_date:
        try:
            task.due_date = datetime.strptime(due_date, "%Y-%m-%d")
        except ValueError:
            raise AppError("Formato de data inválido. Use YYYY-MM-DD", 400)
    tags = data.get("tags")
    if tags:
        task.tags = ",".join(tags) if isinstance(tags, list) else tags

    try:
        task_repository.add(task)
        return task.to_dict(), 201
    except Exception:
        task_repository.rollback()
        raise AppError("Erro ao criar task", 500)


def update_task(task_id, data):
    task = task_repository.find_by_id(task_id)
    if not task:
        raise AppError("Task não encontrada", 404)
    if not data:
        raise AppError("Dados inválidos", 400)

    if "title" in data:
        if len(data["title"]) < 3:
            raise AppError("Título muito curto", 400)
        if len(data["title"]) > 200:
            raise AppError("Título muito longo", 400)
        task.title = data["title"]
    if "description" in data:
        task.description = data["description"]
    if "status" in data:
        if data["status"] not in VALID_STATUSES:
            raise AppError("Status inválido", 400)
        task.status = data["status"]
    if "priority" in data:
        if data["priority"] < 1 or data["priority"] > 5:
            raise AppError("Prioridade deve ser entre 1 e 5", 400)
        task.priority = data["priority"]
    if "user_id" in data:
        if data["user_id"] and not task_repository.find_user(data["user_id"]):
            raise AppError("Usuário não encontrado", 404)
        task.user_id = data["user_id"]
    if "category_id" in data:
        if data["category_id"] and not task_repository.find_category(data["category_id"]):
            raise AppError("Categoria não encontrada", 404)
        task.category_id = data["category_id"]
    if "due_date" in data:
        if data["due_date"]:
            try:
                task.due_date = datetime.strptime(data["due_date"], "%Y-%m-%d")
            except ValueError:
                raise AppError("Formato de data inválido", 400)
        else:
            task.due_date = None
    if "tags" in data:
        task.tags = ",".join(data["tags"]) if isinstance(data["tags"], list) else data["tags"]

    task.updated_at = utc_now()
    try:
        task_repository.commit()
        return task.to_dict(), 200
    except Exception:
        task_repository.rollback()
        raise AppError("Erro ao atualizar", 500)


def delete_task(task_id):
    task = task_repository.find_by_id(task_id)
    if not task:
        raise AppError("Task não encontrada", 404)
    try:
        task_repository.delete(task)
        return {"message": "Task deletada com sucesso"}, 200
    except Exception:
        task_repository.rollback()
        raise AppError("Erro ao deletar", 500)


def search_tasks(args):
    try:
        priority = int(args.get("priority")) if args.get("priority") else None
        user_id = int(args.get("user_id")) if args.get("user_id") else None
    except ValueError:
        raise AppError("Parâmetros inválidos", 400)
    status = args.get("status", "")
    if status and status not in VALID_STATUSES:
        raise AppError("Status inválido", 400)
    tasks = task_repository.search(args.get("q", ""), status, priority, user_id)
    return [task.to_dict() for task in tasks], 200


def task_stats():
    total = task_repository.count()
    done = task_repository.count_by_status("done")
    tasks = task_repository.find_all()
    overdue_count = sum(1 for task in tasks if task.is_overdue())
    return {
        "total": total,
        "pending": task_repository.count_by_status("pending"),
        "in_progress": task_repository.count_by_status("in_progress"),
        "done": done,
        "cancelled": task_repository.count_by_status("cancelled"),
        "overdue": overdue_count,
        "completion_rate": round((done / total) * 100, 2) if total > 0 else 0,
    }, 200

