from app import db


class Visualizacao(db.Model):
    __tablename__ = 'visualizacoes'

    tutorial_id = db.Column(db.Integer, primary_key=True, autoincrement=False)
    total = db.Column(db.Integer, nullable=False, default=0)