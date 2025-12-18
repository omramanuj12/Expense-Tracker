from datetime import datetime

from flask_login import UserMixin

from base import db


class UserVO(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')  # 'admin' or 'user'

    is_active_user = db.Column(db.Boolean, default=True) # True = Active, False = Banned
    last_login = db.Column(db.DateTime, default=None) # Stores timestamp of last login