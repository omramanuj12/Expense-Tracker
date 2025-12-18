from werkzeug.security import generate_password_hash

from base import db
from base.com.vo.user_vo import UserVO

class UserDAO:
    def get_user_by_username(self, username):
        return UserVO.query.filter_by(username=username).first()

    def create_user(self, username, password, role='user'):
        # is_active_user defaults to True automatically based on UserVO
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = UserVO(username=username, password=hashed_password, role=role)
        db.session.add(new_user)
        db.session.commit()