from datetime import timedelta

from models.category import Category
from models.task import Task
from src.middlewares.error_handler import AppError
from src.repositories import category_repository, user_repository
from src.utils.time import utc_now


def summary_report():
    all_tasks = Task.query.all()
    now = utc_now()
    seven_days_ago = now - timedelta(days=7)
    overdue_list = []
    for task in all_tasks:
        if task.is_overdue():
            overdue_list.append({
                "id": task.id,
                "title": task.title,
                "due_date": str(task.due_date),
                "days_overdue": (now - task.due_date).days,
            })

    users = user_repository.find_all()
    user_stats = []
    for user in users:
        user_tasks = user_repository.tasks_for_user(user.id)
        total = len(user_tasks)
        completed = sum(1 for task in user_tasks if task.status == "done")
        user_stats.append({
            "user_id": user.id,
            "user_name": user.name,
            "total_tasks": total,
            "completed_tasks": completed,
            "completion_rate": round((completed / total) * 100, 2) if total > 0 else 0,
        })

    return {
        "generated_at": str(now),
        "overview": {
            "total_tasks": Task.query.count(),
            "total_users": len(users),
            "total_categories": Category.query.count(),
        },
        "tasks_by_status": {
            "pending": Task.query.filter_by(status="pending").count(),
            "in_progress": Task.query.filter_by(status="in_progress").count(),
            "done": Task.query.filter_by(status="done").count(),
            "cancelled": Task.query.filter_by(status="cancelled").count(),
        },
        "tasks_by_priority": {
            "critical": Task.query.filter_by(priority=1).count(),
            "high": Task.query.filter_by(priority=2).count(),
            "medium": Task.query.filter_by(priority=3).count(),
            "low": Task.query.filter_by(priority=4).count(),
            "minimal": Task.query.filter_by(priority=5).count(),
        },
        "overdue": {"count": len(overdue_list), "tasks": overdue_list},
        "recent_activity": {
            "tasks_created_last_7_days": Task.query.filter(Task.created_at >= seven_days_ago).count(),
            "tasks_completed_last_7_days": Task.query.filter(Task.status == "done", Task.updated_at >= seven_days_ago).count(),
        },
        "user_productivity": user_stats,
    }, 200


def user_report(user_id):
    user = user_repository.find_by_id(user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)
    tasks = user_repository.tasks_for_user(user_id)
    done = sum(1 for task in tasks if task.status == "done")
    pending = sum(1 for task in tasks if task.status == "pending")
    in_progress = sum(1 for task in tasks if task.status == "in_progress")
    cancelled = sum(1 for task in tasks if task.status == "cancelled")
    overdue = sum(1 for task in tasks if task.is_overdue())
    high_priority = sum(1 for task in tasks if task.priority <= 2)
    total = len(tasks)
    return {
        "user": {"id": user.id, "name": user.name, "email": user.email},
        "statistics": {
            "total_tasks": total,
            "done": done,
            "pending": pending,
            "in_progress": in_progress,
            "cancelled": cancelled,
            "overdue": overdue,
            "high_priority": high_priority,
            "completion_rate": round((done / total) * 100, 2) if total > 0 else 0,
        },
    }, 200


def list_categories():
    result = []
    for category in category_repository.find_all():
        data = category.to_dict()
        data["task_count"] = category_repository.task_count(category.id)
        result.append(data)
    return result, 200


def create_category(data):
    if not data:
        raise AppError("Dados inválidos", 400)
    name = data.get("name")
    if not name:
        raise AppError("Nome é obrigatório", 400)
    category = Category(name=name, description=data.get("description", ""), color=data.get("color", "#000000"))
    try:
        category_repository.add(category)
        return category.to_dict(), 201
    except Exception:
        category_repository.rollback()
        raise AppError("Erro ao criar categoria", 500)


def update_category(category_id, data):
    category = category_repository.find_by_id(category_id)
    if not category:
        raise AppError("Categoria não encontrada", 404)
    if "name" in data:
        category.name = data["name"]
    if "description" in data:
        category.description = data["description"]
    if "color" in data:
        category.color = data["color"]
    try:
        category_repository.commit()
        return category.to_dict(), 200
    except Exception:
        category_repository.rollback()
        raise AppError("Erro ao atualizar", 500)


def delete_category(category_id):
    category = category_repository.find_by_id(category_id)
    if not category:
        raise AppError("Categoria não encontrada", 404)
    try:
        category_repository.delete(category)
        return {"message": "Categoria deletada"}, 200
    except Exception:
        category_repository.rollback()
        raise AppError("Erro ao deletar", 500)

