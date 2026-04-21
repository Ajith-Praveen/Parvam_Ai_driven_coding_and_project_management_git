from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# initialized here, bound to app in factory

db = SQLAlchemy()
login_manager = LoginManager()
