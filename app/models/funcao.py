from app import db


class Funcao(db.Model):
    """Função concedida a um usuário: 'cadastrar', 'editar' ou 'excluir'."""
    __tablename__ = 'funcoes'

    usuario_id = db.Column(db.Integer, primary_key=True, autoincrement=False)
    funcao = db.Column(db.String(30), primary_key=True)