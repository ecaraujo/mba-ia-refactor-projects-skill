from flask import Blueprint, jsonify, request

from src.controllers import task_controller
from src.middlewares.auth import require_auth


task_bp = Blueprint("tasks", __name__)


@task_bp.get("/tasks")
@require_auth
def get_tasks():
    body, status = task_controller.list_tasks()
    return jsonify(body), status


@task_bp.get("/tasks/<int:task_id>")
@require_auth
def get_task(task_id):
    body, status = task_controller.get_task(task_id)
    return jsonify(body), status


@task_bp.post("/tasks")
@require_auth
def create_task():
    body, status = task_controller.create_task(request.get_json(silent=True))
    return jsonify(body), status


@task_bp.put("/tasks/<int:task_id>")
@require_auth
def update_task(task_id):
    body, status = task_controller.update_task(task_id, request.get_json(silent=True))
    return jsonify(body), status


@task_bp.delete("/tasks/<int:task_id>")
@require_auth
def delete_task(task_id):
    body, status = task_controller.delete_task(task_id)
    return jsonify(body), status


@task_bp.get("/tasks/search")
@require_auth
def search_tasks():
    body, status = task_controller.search_tasks(request.args)
    return jsonify(body), status


@task_bp.get("/tasks/stats")
@require_auth
def task_stats():
    body, status = task_controller.task_stats()
    return jsonify(body), status
