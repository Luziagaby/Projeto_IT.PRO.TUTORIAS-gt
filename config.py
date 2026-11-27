import os
from urllib.parse import quote_plus
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
SQLITE_DATABASE_PATH = BASE_DIR / "instance" / "app.sqlite3"



class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'troque-esta-chave-no-ambiente-de-producao')
    SUAP_URL = os.getenv('SUAP_URL', 'https://suap.ifrn.edu.br')
    SUAP_CLIENT_ID = os.getenv('SUAP_CLIENT_ID')
    SUAP_CLIENT_SECRET = os.getenv('SUAP_CLIENT_SECRET')
    DB_NAME = os.environ.get('DB_NAME', '2026-info3m')
    DB_USERNAME = os.environ.get('DB_USERNAME', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'labinfo')
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', '3306')
    CURRENT_DATABASE = os.getenv("CURRENT_DATABASE", "sqlite").lower()

    SQLALCHEMY_DATABASE_URI = (
        f'mysql+pymysql://{DB_USERNAME}:{quote_plus(DB_PASSWORD)}'
        f'@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_TIME_LIMIT = 3600

    if CURRENT_DATABASE == "sqlite":
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{SQLITE_DATABASE_PATH}"
    elif CURRENT_DATABASE == "mysql":
        SQLALCHEMY_DATABASE_URI = f"mysql+mysqlconnector://{DB_USERNAME}:{quote_plus(DB_PASSWORD)}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    elif CURRENT_DATABASE == "postgresql":
        SQLALCHEMY_DATABASE_URI = f"postgresql://{DB_USERNAME}:{quote_plus(DB_PASSWORD)}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
