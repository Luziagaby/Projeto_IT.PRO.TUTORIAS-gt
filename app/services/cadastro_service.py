import sqlite3
from contextlib import closing

from app.services.visualizacao_service import VisualizacaoService


class CadastroService:
    """Guarda quem cadastrou cada tutorial, no mesmo arquivo SQLite das visualizações
    (instance/visualizacoes.db). A tabela tutoriais do MySQL não é alterada."""

    @staticmethod
    def _conectar():
        conexao = VisualizacaoService._conectar()
        conexao.execute(
            'CREATE TABLE IF NOT EXISTS cadastros '
            '(tutorial_id INTEGER PRIMARY KEY, usuario_id INTEGER NOT NULL)'
        )
        return conexao

    @staticmethod
    def registrar(tutorial_id, usuario_id):
        with closing(CadastroService._conectar()) as conexao, conexao:
            conexao.execute(
                'INSERT OR REPLACE INTO cadastros (tutorial_id, usuario_id) VALUES (?, ?)',
                (tutorial_id, usuario_id),
            )

    @staticmethod
    def donos():
        """{tutorial_id: usuario_id}. Tutoriais antigos não aparecem aqui."""
        with closing(CadastroService._conectar()) as conexao:
            return dict(conexao.execute('SELECT tutorial_id, usuario_id FROM cadastros'))

    @staticmethod
    def remover(tutorial_id):
        with closing(CadastroService._conectar()) as conexao, conexao:
            conexao.execute('DELETE FROM cadastros WHERE tutorial_id = ?', (tutorial_id,))
