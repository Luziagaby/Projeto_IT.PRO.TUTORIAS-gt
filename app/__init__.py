import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from config import Config


db = SQLAlchemy()
migrate = Migrate()
csrf = CSRFProtect()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.config.setdefault('SESSION_COOKIE_HTTPONLY', True)
    app.config.setdefault('SESSION_COOKIE_SAMESITE', 'Lax')
    app.config['SESSION_COOKIE_SECURE'] = os.environ.get('FLASK_ENV') == 'production'

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # Garante que todos os modelos sejam registrados antes de db.create_all/migrations.
    from app import models  # noqa: F401
    from app.routes import bp as routes_bp
    from app.auth import bp as auth_bp
    app.register_blueprint(routes_bp)
    app.register_blueprint(auth_bp)
    return app
