from sqlalchemy import delete, select

from app import db
from app.models.cadastro import Cadastro


class CadastroService:
    """Guarda quem cadastrou cada tutorial (tabela cadastros, via SQLAlchemy)."""

    @staticmethod
    def registrar(tutorial_id, usuario_id):
        cadastro = db.session.get(Cadastro, tutorial_id)
        if cadastro is None:
            db.session.add(Cadastro(tutorial_id=tutorial_id, usuario_id=usuario_id))
        else:
            cadastro.usuario_id = usuario_id
        db.session.commit()

    @staticmethod
    def donos():
        """{tutorial_id: usuario_id}. Tutoriais antigos não aparecem aqui."""
        linhas = db.session.execute(select(Cadastro.tutorial_id, Cadastro.usuario_id))
        return {tutorial_id: usuario_id for tutorial_id, usuario_id in linhas}

    @staticmethod
    def remover(tutorial_id):
        db.session.execute(delete(Cadastro).where(Cadastro.tutorial_id == tutorial_id))
        db.session.commit()