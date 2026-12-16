from app import db


class Cadastro(db.Model):
    """Quem cadastrou cada tutorial."""
    __tablename__ = 'cadastros'

    tutorial_id = db.Column(db.Integer, primary_key=True, autoincrement=False)
    usuario_id = db.Column(db.Integer, nullable=False)