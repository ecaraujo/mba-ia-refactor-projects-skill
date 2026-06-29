from database import db
from models.task import Task
from models.user import User


def find_all():
    return User.query.all()


def find_by_id(user_id):
    return db.session.get(User, user_id)


def find_by_email(email):
    return User.query.filter_by(email=email).first()


def add(user):
    db.session.add(user)
    db.session.commit()
    return user


def commit():
    db.session.commit()


def rollback():
    db.session.rollback()


def delete(user):
    db.session.delete(user)
    db.session.commit()


def tasks_for_user(user_id):
    return Task.query.filter_by(user_id=user_id).all()

