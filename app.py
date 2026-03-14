import os
from flask import Flask, render_template
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate
from config import Config
from greatflow.models import db, User
from greatflow.routes.auth import auth_bp
from greatflow.routes.dashboard import dashboard_bp
from greatflow.routes.admin import admin_bp
from greatflow.utils.logger import system_logger

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    csrf = CSRFProtect(app)
    migrate = Migrate(app, db)

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(admin_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('index.html', error="Page not found"), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('index.html', error="Internal server error"), 500

    # Initialize database (only for SQLite if no migrations)
    # In production with migrations, we use 'flask db upgrade' in build.sh
    with app.app_context():
        if 'sqlite' in app.config['SQLALCHEMY_DATABASE_URI']:
            if not os.path.exists('instance/greatflow.db'):
                db.create_all()
                system_logger.info("SQLite Database initialized via db.create_all().")
            else:
                system_logger.info("SQLite Database already exists.")

    return app

app = create_app()

if __name__ == "__main__":
    # In production, you would use a proper WSGI server like Gunicorn
    # For this task, we'll run it with Flask's built-in server

    # Check for essential environment variables
    essential_vars = ['GOOGLE_CLIENT_ID', 'GOOGLE_CLIENT_SECRET', 'OPENAI_API_KEY']
    missing_vars = [var for var in essential_vars if not os.environ.get(var) and not app.config.get(var)]

    if missing_vars:
        system_logger.error(f"Missing essential environment variables: {', '.join(missing_vars)}")
        # In a real production app, we might want to exit here
        # For now, we'll just log it

    # Note: OAuth requires HTTPS or a workaround for local development
    if os.environ.get('FLASK_ENV') == 'development' or not os.environ.get('PRODUCTION'):
        os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
        system_logger.info("Running with OAUTHLIB_INSECURE_TRANSPORT=1")

    app.run(host='0.0.0.0', port=5000, debug=True)
