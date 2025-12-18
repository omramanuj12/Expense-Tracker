from base import db
from sqlalchemy import func
from base.com.vo.user_vo import UserVO
from base.com.vo.expense_vo import ExpenseVO


class AdminDAO:
    def get_system_stats(self):
        total_users = UserVO.query.filter(UserVO.role != 'admin').count()
        total_transactions = ExpenseVO.query.count()
        total_money = db.session.query(func.sum(ExpenseVO.amount)).scalar() or 0.0
        return total_users, total_transactions, total_money

    # [UPDATED] Accepts a search query
    def get_all_users(self, search_query=None):
        query = UserVO.query.filter(UserVO.role != 'admin')

        if search_query:
            # Filters by username matching the search
            search = f"%{search_query}%"
            query = query.filter(UserVO.username.like(search))

        return query.all()

    # [NEW] Toggle User Status (Ban/Unban)
    def toggle_user_status(self, user_id):
        user = UserVO.query.get(user_id)
        if user:
            user.is_active_user = not user.is_active_user  # Flip the boolean
            db.session.commit()
            return user.is_active_user
        return None

    def delete_user(self, user_id):
        user = UserVO.query.get(user_id)
        if user:
            from base.com.vo.expense_vo import ExpenseVO
            from base.com.vo.category_vo import CategoryVO
            ExpenseVO.query.filter_by(user_id=user_id).delete()
            CategoryVO.query.filter_by(user_id=user_id).delete()
            db.session.delete(user)
            db.session.commit()
            return True
        return False

    def get_user_by_id(self, user_id):
        return UserVO.query.get(user_id)