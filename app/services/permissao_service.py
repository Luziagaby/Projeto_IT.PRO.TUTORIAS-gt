import os

from sqlalchemy import delete, select

from app import db
from app.models.funcao import Funcao

FUNCOES = ('cadastrar', 'editar', 'excluir')


class PermissaoService:
    """Administradores e funções de cada usuário.

    - Administrador: e-mail listado em ADMIN_EMAILS no .env (separados por vírgula)
      ou usuário com tipo = 'admin' na tabela usuarios. Pode tudo.
    - Demais usuários: funções 'cadastrar', 'editar' e 'excluir' concedidas pelo
      administrador, guardadas na tabela funcoes (SQLAlchemy).
      Editar e excluir valem apenas para os vídeos que a própria pessoa cadastrou.
    """

    @staticmethod
    def _emails_admin():
        return {e.strip().lower() for e in os.environ.get('ADMIN_EMAILS', '').split(',') if e.strip()}

    @staticmethod
    def email_e_admin(email):
        return (email or '').strip().lower() in PermissaoService._emails_admin()

    @staticmethod
    def e_admin(usuario):
        if usuario is None:
            return False
        return usuario.tipo == 'admin' or PermissaoService.email_e_admin(usuario.email)

    @staticmethod
    def funcoes_de(usuario):
        """Conjunto de funções do usuário (administrador tem todas)."""
        if usuario is None:
            return set()
        if PermissaoService.e_admin(usuario):
            return set(FUNCOES)
        linhas = db.session.execute(select(Funcao.funcao).where(Funcao.usuario_id == usuario.id))
        return {f for (f,) in linhas}

    @staticmethod
    def pode_cadastrar(usuario):
        return 'cadastrar' in PermissaoService.funcoes_de(usuario)

    @staticmethod
    def todas():
        """{usuario_id: {funções}} de todos os usuários."""
        resultado = {}
        for usuario_id, funcao in db.session.execute(select(Funcao.usuario_id, Funcao.funcao)):
            resultado.setdefault(usuario_id, set()).add(funcao)
        return resultado

    @staticmethod
    def definir(usuario_id, funcoes):
        funcoes = {f for f in funcoes if f in FUNCOES}
        db.session.execute(delete(Funcao).where(Funcao.usuario_id == usuario_id))
        db.session.add_all([Funcao(usuario_id=usuario_id, funcao=f) for f in funcoes])
        db.session.commit()