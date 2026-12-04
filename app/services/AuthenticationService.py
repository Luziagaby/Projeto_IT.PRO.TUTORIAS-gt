from secrets import token_urlsafe

from flask import session
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.models.user import User


class AuthenticationService:
    @staticmethod
    def login_suap(dados):
        """Localiza (pelo e-mail) ou cria o usuário local e inicia a sessão.

        A tabela usuarios não tem a coluna suap_id, por isso o vínculo é por e-mail.
        """
        suap_id = str(
            dados.get('matricula') or
            dados.get('username') or
            dados.get('email') or ''
        ).strip()
        if not suap_id:
            return None

        email = (dados.get('email') or f'{suap_id}@suap.local').strip().lower()
        if len(email) > 160:
            return None

        usuario = User.query.filter(func.lower(User.email) == email).first()
        if usuario and not usuario.ativo:
            return None

        if not usuario:
            vinculo = dados.get('vinculo') or {}
            nome = (vinculo.get('nome') or dados.get('nome') or
                    dados.get('nome_usual') or suap_id)
            usuario = User(nome=nome.strip()[:120], email=email, tipo='colaborador')
            # senha_hash é obrigatória: grava o hash de uma senha aleatória.
            # A senha do SUAP nunca passa por esta aplicação.
            usuario.definir_senha(token_urlsafe(32))
            db.session.add(usuario)
            try:
                db.session.commit()
            except SQLAlchemyError:
                db.session.rollback()
                return None

        session.clear()
        session['usuario_id'] = usuario.id
        return usuario
