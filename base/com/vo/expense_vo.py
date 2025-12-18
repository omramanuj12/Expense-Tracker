from datetime import datetime

from base import db


class ExpenseVO(db.Model):
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(255), nullable=False)

    # [NEW] Stores 'income' or 'expense'
    type = db.Column(db.String(20), default='expense')

    date = db.Column(db.DateTime, default=datetime.utcnow)

    # Foreign Keys
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Relationship to fetch Category Name and Color easily
    category = db.relationship('CategoryVO', backref='expenses')

    def to_dict(self):
        return {
            'id': self.id,
            'amount': self.amount,
            'description': self.description,
            'type': self.type,
            'date': self.date,
            'category': self.category.name if self.category else "Unknown"
        }
