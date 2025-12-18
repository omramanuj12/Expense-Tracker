from datetime import datetime, timedelta

from base import db
from base.com.vo.expense_vo import ExpenseVO


class ExpenseDAO:
    def add_expense(self, expense_vo):
        """Saves a new transaction to the database"""
        db.session.add(expense_vo)
        db.session.commit()

    def delete_expense(self, expense_id, user_id):
        """Deletes a transaction if it belongs to the user"""
        expense = ExpenseVO.query.filter_by(id=expense_id, user_id=user_id).first()
        if expense:
            db.session.delete(expense)
            db.session.commit()
            return True
        return False

    def get_dashboard_stats(self, user_id, filter_type='all'):
        """
        Calculates Income, Expense, Balance, and Category Stats
        based on the selected date filter.
        """
        # 1. Start building the query
        query = ExpenseVO.query.filter_by(user_id=user_id)

        # 2. Apply Date Logic
        now = datetime.utcnow()
        if filter_type == 'month':
            # Last 30 Days
            start_date = now - timedelta(days=30)
            query = query.filter(ExpenseVO.date >= start_date)
        elif filter_type == '3months':
            # Last 90 Days
            start_date = now - timedelta(days=90)
            query = query.filter(ExpenseVO.date >= start_date)
        elif filter_type == 'year':
            # Last 365 Days
            start_date = now - timedelta(days=365)
            query = query.filter(ExpenseVO.date >= start_date)

        # Execute query to get list of transactions
        expenses = query.order_by(ExpenseVO.date.desc()).all()

        # 3. Calculate Totals
        total_income = sum(e.amount for e in expenses if e.type == 'income')
        total_expense = sum(e.amount for e in expenses if e.type == 'expense')
        balance = total_income - total_expense

        # 4. Prepare Category Progress Bars & Charts (EXPENSES ONLY)
        # We group expenses by category to see where money is going
        cat_map = {}
        for e in expenses:
            if e.type == 'expense':
                if e.category_id not in cat_map:
                    cat_map[e.category_id] = {'spent': 0, 'obj': e.category}
                cat_map[e.category_id]['spent'] += e.amount

        stats = []
        chart_labels = []
        chart_values = []

        for cat_id, data in cat_map.items():
            cat = data['obj']
            spent = data['spent']

            # Calculate % of budget used (Handle division by zero)
            percent = (spent / cat.budget_limit * 100) if cat.budget_limit > 0 else 0

            # Add to the Progress Bar List
            stats.append({
                'name': cat.name,
                'limit': cat.budget_limit,
                'spent': spent,
                'percent': min(percent, 100),  # Cap at 100% so CSS doesn't break
                'color': cat.color_code
            })

            # Add to the Pie Chart Data
            chart_labels.append(cat.name)
            chart_values.append(spent)

        return total_income, total_expense, balance, stats, expenses, chart_labels, chart_values
