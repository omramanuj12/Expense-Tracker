from base import db
from base.com.vo.category_vo import CategoryVO


class CategoryDAO:
    def seed_defaults(self, user_id):
        # 1. Expense Categories
        expenses = [
            ('Food', 500, '#F87171'),
            ('Travel', 300, '#60A5FA'),
            ('Utilities', 200, '#34D399'),
            ('Entertainment', 150, '#FBBF24')
        ]
        for name, limit, color in expenses:
            cat = CategoryVO(name=name, budget_limit=limit, color_code=color, type='expense', user_id=user_id)
            db.session.add(cat)

        # 2. Income Categories [NEW]
        incomes = [
            ('Salary', 0, '#10B981'),
            ('Freelance', 0, '#3B82F6'),
            ('Investments', 0, '#8B5CF6'),
            ('Gifts', 0, '#EC4899')
        ]
        for name, limit, color in incomes:
            cat = CategoryVO(name=name, budget_limit=limit, color_code=color, type='income', user_id=user_id)
            db.session.add(cat)

        db.session.commit()

    def get_all(self, user_id):
        return CategoryVO.query.filter_by(user_id=user_id).all()

    # [NEW] Helper to fetch only 'income' or only 'expense' lists
    def get_by_type(self, user_id, cat_type):
        return CategoryVO.query.filter_by(user_id=user_id, type=cat_type).all()
