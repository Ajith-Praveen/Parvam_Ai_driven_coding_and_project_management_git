import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'change-this-secret'
    USE_SQLITE = os.environ.get('USE_SQLITE', '1')
    DATABASE_URL = os.environ.get('DATABASE_URL')

    if USE_SQLITE == '1' or not DATABASE_URL:
        SQLALCHEMY_DATABASE_URI = DATABASE_URL or ('sqlite:///' + str(BASE_DIR / 'student_portal.db'))
    else:
        SQLALCHEMY_DATABASE_URI = DATABASE_URL or 'mysql+pymysql://root:password@localhost/student_portal_db'

    SQLALCHEMY_TRACK_MODIFICATIONS = False
