import os
import sqlite3
from contextlib import closing

from app.models.user import User
from app.services.visualizacao_service import VisualizacaoService

FUNCOES = ('cadastrar', 'editar', 'excluir')


class PermissaoService:
    """Administradores e funções de cada usuário.

    - Administrador: e-mail listado em ADMIN_EMAILS no .env (separados por vírgula)
      ou usuário com tipo = 'admin' na tabela usuarios. Pode tudo.
    - Demais usuários: funções 'cadastrar', 'editar' e 'excluir' concedidas pelo
      administrador, guardadas em instance/visualizacoes.db (tabela funcoes).
      Editar e excluir valem apenas para os vídeos que a própria pessoa cadastrou.
    - O MySQL não é alterado.
    """

    @staticmethod
    def _conectar():
        conexao = VisualizacaoService._conectar()
        existe = lambda nome: conexao.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (nome,)
        ).fetchone() is not None
        nova = not existe('funcoes')
        conexao.execute(
            'CREATE TABLE IF NOT EXISTS funcoes '
            '(usuario_id INTEGER NOT NULL, funcao TEXT NOT NULL, PRIMARY KEY (usuario_id, funcao))'
        )
        if nova:
            # Quem já tinha permissão de cadastro (ou tinha conta antes) mantém "cadastrar".
            if existe('permissoes'):
                ids = [linha[0] for linha in conexao.execute('SELECT usuario_id FROM permissoes')]
            else:
                ids = [u.id for u in User.query.with_entities(User.id).all()]
            with conexao:
                conexao.executemany(
                    "INSERT OR IGNORE INTO funcoes (usuario_id, funcao) VALUES (?, 'cadastrar')",
                    [(i,) for i in ids],
                )
        return conexao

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
        with closing(PermissaoService._conectar()) as conexao:
            return {f for (f,) in conexao.execute(
                'SELECT funcao FROM funcoes WHERE usuario_id = ?', (usuario.id,))}

    @staticmethod
    def pode_cadastrar(usuario):
        return 'cadastrar' in PermissaoService.funcoes_de(usuario)

    @staticmethod
    def todas():
        """{usuario_id: {funções}} de todos os usuários."""
        resultado = {}
        with closing(PermissaoService._conectar()) as conexao:
            for usuario_id, funcao in conexao.execute('SELECT usuario_id, funcao FROM funcoes'):
                resultado.setdefault(usuario_id, set()).add(funcao)
        return resultado

    @staticmethod
    def definir(usuario_id, funcoes):
        funcoes = {f for f in funcoes if f in FUNCOES}
        with closing(PermissaoService._conectar()) as conexao, conexao:
            conexao.execute('DELETE FROM funcoes WHERE usuario_id = ?', (usuario_id,))
            conexao.executemany(
                'INSERT INTO funcoes (usuario_id, funcao) VALUES (?, ?)',
                [(usuario_id, f) for f in funcoes],
            )
