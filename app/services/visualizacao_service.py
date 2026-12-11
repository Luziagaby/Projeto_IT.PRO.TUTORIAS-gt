import os
import sqlite3
from contextlib import closing

from flask import current_app


class VisualizacaoService:
    """Contagem interna em instance/visualizacoes.db (SQLite), sem alterar o MySQL."""

    @staticmethod
    def _conectar():
        os.makedirs(current_app.instance_path, exist_ok=True)
        conexao = sqlite3.connect(os.path.join(current_app.instance_path, 'visualizacoes.db'))
        conexao.execute(
            'CREATE TABLE IF NOT EXISTS visualizacoes '
            '(tutorial_id INTEGER PRIMARY KEY, total INTEGER NOT NULL)'
        )
        return conexao

    @staticmethod
    def registrar(tutorial_id):
        with closing(VisualizacaoService._conectar()) as conexao, conexao:
            conexao.execute(
                'INSERT INTO visualizacoes (tutorial_id, total) VALUES (?, 1) '
                'ON CONFLICT(tutorial_id) DO UPDATE SET total = total + 1',
                (tutorial_id,),
            )

    @staticmethod
    def remover(tutorial_id):
        with closing(VisualizacaoService._conectar()) as conexao, conexao:
            conexao.execute('DELETE FROM visualizacoes WHERE tutorial_id = ?', (tutorial_id,))

    @staticmethod
    def totais():
        with closing(VisualizacaoService._conectar()) as conexao:
            return dict(conexao.execute('SELECT tutorial_id, total FROM visualizacoes'))
