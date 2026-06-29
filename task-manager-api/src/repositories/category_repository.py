from database import db
from models.category import Category
from models.task import Task


def find_all():
    return Category.query.all()


def find_by_id(category_id):
    return db.session.get(Category, category_id)


def add(category):
    db.session.add(category)
    db.session.commit()
    return category


def commit():
    db.session.commit()


def rollback():
    db.session.rollback()


def delete(category):
    db.session.delete(category)
    db.session.commit()


def task_count(category_id):
    return Task.query.filter_by(category_id=category_id).count()

