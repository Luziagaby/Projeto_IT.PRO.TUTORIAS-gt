import pymysql
from config import Config


conexao = pymysql.connect(
    host=Config.DB_HOST,
    port=int(Config.DB_PORT),
    user=Config.DB_USERNAME,
    password=Config.DB_PASSWORD,
    charset='utf8mb4',
)
try:
    with conexao.cursor() as cursor:
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{Config.DB_NAME}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
    conexao.commit()
finally:
    conexao.close()


from app import create_app, db
import app.models  

app = create_app()
with app.app_context():
    db.create_all()
print(f"Banco '{Config.DB_NAME}' e tabelas prontos!")

