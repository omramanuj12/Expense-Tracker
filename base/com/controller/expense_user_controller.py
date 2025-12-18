import csv
import io

from flask import Blueprint, render_template, request, redirect, url_for, flash, make_response
from flask_login import login_required, current_user

from base.com.dao.admin_dao import AdminDAO  # [NEW] Import AdminDAO
from base.com.dao.category_dao import CategoryDAO
from base.com.dao.expense_dao import ExpenseDAO
from base.com.vo.expense_vo import ExpenseVO

user_bp = Blueprint('user', __name__)


# ==========================================
# USER DASHBOARD ROUTES
# ==========================================

@user_bp.route('/dashboard')
@login_required
def dashboard():
    # 1. Security Check: Redirect Admins to their own dashboard
    if current_user.role == 'admin':
        return redirect(url_for('user.admin_dashboard'))

    # 2. Get Filter from URL (e.g. ?filter=month)
    filter_type = request.args.get('filter', 'all')

    expense_dao = ExpenseDAO()
    category_dao = CategoryDAO()

    # 3. Get Stats & Data
    income, expense, balance, stats, transactions, c_labels, c_values = expense_dao.get_dashboard_stats(current_user.id,
                                                                                                        filter_type)

    # 4. Get Categories Separately for Dynamic Dropdown
    expense_cats = category_dao.get_by_type(current_user.id, 'expense')
    income_cats = category_dao.get_by_type(current_user.id, 'income')

    return render_template('user/dashboard.html',
                           income=income,
                           expense=expense,
                           balance=balance,
                           stats=stats,
                           expenses=transactions,
                           chart_labels=c_labels,
                           chart_values=c_values,
                           current_filter=filter_type,
                           current_user=current_user,
                           expense_cats=expense_cats,
                           income_cats=income_cats)


@user_bp.route('/add_expense', methods=['POST'])
@login_required
def add_expense():
    amount = request.form.get('amount')
    description = request.form.get('description')
    category_id = request.form.get('category_id')
    trans_type = request.form.get('type')  # 'income' or 'expense'

    if amount and category_id:
        new_expense = ExpenseVO(
            amount=float(amount),
            description=description,
            category_id=int(category_id),
            type=trans_type,
            user_id=current_user.id
        )
        ExpenseDAO().add_expense(new_expense)
        flash("Transaction added successfully!")

    return redirect(url_for('user.dashboard'))


@user_bp.route('/delete/<int:id>')
@login_required
def delete_expense(id):
    if ExpenseDAO().delete_expense(id, current_user.id):
        flash("Transaction deleted.")
    else:
        flash("Error deleting transaction.")
    return redirect(url_for('user.dashboard'))


@user_bp.route('/export')
@login_required
def export_csv():
    dao = ExpenseDAO()
    # Re-use the stats function to get all transactions for export
    _, _, _, _, expenses, _, _ = dao.get_dashboard_stats(current_user.id, 'all')

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Type', 'Category', 'Description', 'Amount'])

    for e in expenses:
        writer.writerow([e.date.strftime('%Y-%m-%d'), e.type, e.category.name, e.description, e.amount])

    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=finance_report.csv"
    response.headers["Content-type"] = "text/csv"
    return response


# ==========================================
# ADMIN DASHBOARD ROUTES
# ==========================================

@user_bp.route('/admin')
@login_required
def admin_dashboard():
    # Security: Ensure only admins can see this
    if current_user.role != 'admin':
        return redirect(url_for('user.dashboard'))

    # [NEW] Get Search Query from URL (e.g., /admin?q=john)
    search_query = request.args.get('q', '')

    admin_dao = AdminDAO()

    # 1. Get System Stats
    total_users, total_trans, total_money = admin_dao.get_system_stats()

    # 2. Get User List
    all_users = admin_dao.get_all_users()

    return render_template('admin/dashboard.html',
                           current_user=current_user,
                           count_users=total_users,
                           count_trans=total_trans,
                           total_volume=total_money,
                           users=all_users,
                           search_query=search_query) # Pass back to keep input filled)


# [NEW] Route to Suspend/Activate User
@user_bp.route('/admin/toggle_status/<int:user_id>')
@login_required
def admin_toggle_status(user_id):
    if current_user.role != 'admin': return redirect(url_for('user.dashboard'))

    admin_dao = AdminDAO()
    new_status = admin_dao.toggle_user_status(user_id)

    status_msg = "activated" if new_status else "suspended"
    flash(f"User account {status_msg}.")
    return redirect(url_for('user.admin_dashboard'))


@user_bp.route('/admin/delete_user/<int:user_id>')
@login_required
def admin_delete_user(user_id):
    # Security Check
    if current_user.role != 'admin':
        return redirect(url_for('user.dashboard'))

    admin_dao = AdminDAO()
    if admin_dao.delete_user(user_id):
        flash("User and their data deleted successfully.")
    else:
        flash("Error deleting user.")

    return redirect(url_for('user.admin_dashboard'))


# NEW ADMIN ROUTE: VIEW USER DETAILS
# ==========================================

@user_bp.route('/admin/user/<int:user_id>')
@login_required
def admin_view_user(user_id):
    # Security Check
    if current_user.role != 'admin':
        return redirect(url_for('user.dashboard'))

    admin_dao = AdminDAO()
    expense_dao = ExpenseDAO()

    # 1. Get User Profile
    target_user = admin_dao.get_user_by_id(user_id)

    if not target_user:
        flash("User not found.")
        return redirect(url_for('user.admin_dashboard'))

    # 2. Get that User's Stats (Re-using existing logic!)
    # We pass the target_user.id instead of current_user.id
    income, expense, balance, _, transactions, _, _ = expense_dao.get_dashboard_stats(target_user.id, 'all')

    return render_template('admin/user_details.html',
                           target_user=target_user,
                           income=income,
                           expense=expense,
                           balance=balance,
                           transactions=transactions)


