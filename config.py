import os
from urllib.parse import quote_plus
import certifi

# Lê o arquivo .env da raiz do projeto (requer python-dotenv).
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'))
except ImportError:
    pass


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'troque-esta-chave-no-ambiente-de-producao')

    DB_NAME = os.environ.get('DB_NAME', '2026-info3m')
    DB_USERNAME = os.environ.get('DB_USERNAME', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'labinfo')
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', '3306')

    SQLALCHEMY_DATABASE_URI = (
        f'mysql+pymysql://{DB_USERNAME}:{quote_plus(DB_PASSWORD)}'
        f'@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = (
        {"connect_args": {"ssl": {"ca": certifi.where()}}}
        if os.environ.get('DB_SSL') == '1' else {}
    )
    WTF_CSRF_TIME_LIMIT = 3600

    # Login com SUAP (OAuth 2.0)
    SUAP_URL = os.environ.get('SUAP_URL', 'https://suap.ifrn.edu.br').rstrip('/')
    SUAP_CLIENT_ID = os.environ.get('SUAP_CLIENT_ID', '')
    SUAP_CLIENT_SECRET = os.environ.get('SUAP_CLIENT_SECRET', '')
