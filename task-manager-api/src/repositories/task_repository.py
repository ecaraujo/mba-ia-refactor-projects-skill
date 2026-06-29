from sqlalchemy.orm import joinedload

from database import db
from models.category import Category
from models.task import Task
from models.user import User


def find_all():
    return Task.query.options(joinedload(Task.user), joinedload(Task.category)).all()


def find_by_id(task_id):
    return db.session.get(Task, task_id)


def add(task):
    db.session.add(task)
    db.session.commit()
    return task


def commit():
    db.session.commit()


def rollback():
    db.session.rollback()


def delete(task):
    db.session.delete(task)
    db.session.commit()


def find_user(user_id):
    return db.session.get(User, user_id)


def find_category(category_id):
    return db.session.get(Category, category_id)


def search(query="", status="", priority=None, user_id=None):
    tasks = Task.query
    if query:
        tasks = tasks.filter(
            db.or_(
                Task.title.like(f"%{query}%"),
                Task.description.like(f"%{query}%"),
            )
        )
    if status:
        tasks = tasks.filter(Task.status == status)
    if priority is not None:
        tasks = tasks.filter(Task.priority == priority)
    if user_id is not None:
        tasks = tasks.filter(Task.user_id == user_id)
    return tasks.all()


def count_by_status(status):
    return Task.query.filter_by(status=status).count()


def count():
    return Task.query.count()

