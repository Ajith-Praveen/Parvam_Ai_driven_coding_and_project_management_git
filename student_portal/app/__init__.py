from flask import Flask
from .config import Config
from .extensions import db, login_manager


def create_app(config_class: object = None):
    app = Flask(__name__, template_folder='../templates', static_folder='../static')

    if config_class:
        app.config.from_object(config_class)
    else:
        app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    with app.app_context():
        # register blueprints
        from .auth.routes import auth_bp
        from .main.routes import main_bp
        from .students.routes import students_bp
        from .reports.routes import reports_bp

        app.register_blueprint(auth_bp, url_prefix='/auth')
        app.register_blueprint(main_bp)
        app.register_blueprint(students_bp, url_prefix='/students')
        app.register_blueprint(reports_bp, url_prefix='/reports')

        # create database tables
        db.create_all()

    return app
