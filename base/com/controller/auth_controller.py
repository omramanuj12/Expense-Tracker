from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from datetime import datetime
from werkzeug.security import check_password_hash  # [NEW] Import Hashing

from base.com.dao.category_dao import CategoryDAO
from base.com.dao.user_dao import UserDAO
from base import db

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/')
def home():
    return redirect(url_for('auth.login'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user_dao = UserDAO()
        user = user_dao.get_user_by_username(username)

        # [NEW] Verify using Hash instead of direct comparison
        if user and check_password_hash(user.password, password):

            # 1. Check if Suspended
            if not user.is_active_user:
                flash("Your account has been suspended.")
                return redirect(url_for('auth.login'))

            # 2. Update Last Login
            user.last_login = datetime.utcnow()
            db.session.commit()

            # 3. Login
            login_user(user)
            if user.role == 'admin':
                return redirect(url_for('user.admin_dashboard'))
            return redirect(url_for('user.dashboard'))
        else:
            flash("Invalid credentials")

    return render_template('auth/login.html')


# Register and Logout routes remain the same...
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user_dao = UserDAO()
        # The DAO now handles hashing automatically!
        user_dao.create_user(request.form['username'], request.form['password'])

        new_user = user_dao.get_user_by_username(request.form['username'])
        CategoryDAO().seed_defaults(new_user.id)

        flash("Registration successful! Please login.")
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))