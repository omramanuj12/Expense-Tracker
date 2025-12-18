from base import db


class CategoryVO(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    budget_limit = db.Column(db.Float, default=0.0)
    color_code = db.Column(db.String(20), default="#FFFFFF")
    # [NEW] Column to distinguish between Income and Expense categories
    type = db.Column(db.String(20), default='expense')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'limit': self.budget_limit,
            'color': self.color_code,
            'type': self.type
        }
