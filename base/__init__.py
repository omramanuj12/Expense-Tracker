import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from werkzeug.security import generate_password_hash  # [NEW] Import Hashing

# Initialize Extensions
db = SQLAlchemy()
login_manager = LoginManager()


def create_app():
    # 1. Setup Correct Paths
    base_dir = os.path.abspath(os.path.dirname(__file__))
    project_root = os.path.abspath(os.path.join(base_dir, '..'))
    template_path = os.path.join(project_root, 'templates')
    static_path = os.path.join(project_root, 'static')

    # 2. Initialize Flask
    app = Flask(__name__, template_folder=template_path, static_folder=static_path)

    # 3. App Configuration
    app.secret_key = 'qazwsxedcrfvtgbyhnujjmikolp123456'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:root@localhost:3306/expense_tracker'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # 4. Initialize Plugins
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(user_id):
        from base.com.vo.user_vo import UserVO
        return UserVO.query.get(int(user_id))

    with app.app_context():
        # Import Models
        from base.com.vo import user_vo, category_vo, expense_vo
        from base.com.vo.user_vo import UserVO

        # Create Tables
        db.create_all()

        # ==========================================================
        # 5. STATIC ADMIN SEEDING (WITH HASHING)
        # ==========================================================
        if not UserVO.query.filter_by(role='admin').first():
            print("⚠️ No Admin found. Creating default 'admin' user...")

            # [NEW] Hash the password before saving!
            hashed_password = generate_password_hash('123', method='pbkdf2:sha256')

            admin = UserVO(
                username='admin',
                password=hashed_password,  # Save the Hash, not '123'
                role='admin'
            )

            db.session.add(admin)
            db.session.commit()
            print("✅ Admin created successfully! (User: admin / Pass: 123)")
        else:
            print("ℹ️ Admin already exists. Skipping creation.")
        # ==========================================================

        # 6. Register Blueprints
        from base.com.controller.auth_controller import auth_bp
        from base.com.controller.expense_user_controller import user_bp

        app.register_blueprint(auth_bp)
        app.register_blueprint(user_bp)

    return app