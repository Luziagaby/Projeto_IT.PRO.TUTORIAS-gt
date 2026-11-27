from app import db
from app.models.tutorial import Tutorial


class TutorialService:
    @staticmethod
    def cadastrar(dados):
        tutorial = Tutorial(**dados)
        db.session.add(tutorial)
        db.session.commit()
        return tutorial

    @staticmethod
    def listar(categoria=None, subcategoria=None):
        consulta = Tutorial.query
        if categoria:
            consulta = consulta.filter_by(categoria=categoria)
        if subcategoria:
            consulta = consulta.filter_by(subcategoria=subcategoria)
        return consulta.order_by(Tutorial.data_cadastro.desc()).all()

    @staticmethod
    def listar_todos():
        return Tutorial.query.order_by(Tutorial.data_cadastro.desc()).all()

    @staticmethod
    def buscar_por_id(tutorial_id):
        return db.session.get(Tutorial, tutorial_id)

    @staticmethod
    def filtrar_por_categoria(categoria):
        return Tutorial.query.filter_by(categoria=categoria).all()

    @staticmethod
    def pesquisar(termo):
        termo = termo.strip()
        padrao = f'%{termo}%'
        return Tutorial.query.filter(
            Tutorial.titulo.ilike(padrao) |
            Tutorial.categoria.ilike(padrao) |
            Tutorial.autor.ilike(padrao)
        ).order_by(Tutorial.data_cadastro.desc()).all()

    @staticmethod
    def atualizar(tutorial_id, dados):
        tutorial = TutorialService.buscar_por_id(tutorial_id)
        if tutorial is None:
            return None
        for chave, valor in dados.items():
            setattr(tutorial, chave, valor)
        db.session.commit()
        return tutorial

    @staticmethod
    def excluir(tutorial_id):
        tutorial = TutorialService.buscar_por_id(tutorial_id)
        if tutorial is None:
            return False
        db.session.delete(tutorial)
        db.session.commit()
        return True
