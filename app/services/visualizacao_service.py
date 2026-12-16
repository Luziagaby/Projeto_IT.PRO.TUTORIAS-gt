from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError

from app import db
from app.models.visualizacao import Visualizacao


class VisualizacaoService:
    """Contagem de visualizações por tutorial, via SQLAlchemy (tabela visualizacoes)."""

    @staticmethod
    def registrar(tutorial_id):
        # Incremento atômico no banco (evita perder contagens em acessos simultâneos).
        resultado = db.session.execute(
            update(Visualizacao)
            .where(Visualizacao.tutorial_id == tutorial_id)
            .values(total=Visualizacao.total + 1)
        )
        if resultado.rowcount == 0:
            try:
                db.session.add(Visualizacao(tutorial_id=tutorial_id, total=1))
                db.session.flush()
            except IntegrityError:
                # Outra requisição criou a linha primeiro: apenas incrementa.
                db.session.rollback()
                db.session.execute(
                    update(Visualizacao)
                    .where(Visualizacao.tutorial_id == tutorial_id)
                    .values(total=Visualizacao.total + 1)
                )
        db.session.commit()

    @staticmethod
    def remover(tutorial_id):
        db.session.execute(delete(Visualizacao).where(Visualizacao.tutorial_id == tutorial_id))
        db.session.commit()

    @staticmethod
    def totais():
        linhas = db.session.execute(select(Visualizacao.tutorial_id, Visualizacao.total))
        return {tutorial_id: total for tutorial_id, total in linhas}