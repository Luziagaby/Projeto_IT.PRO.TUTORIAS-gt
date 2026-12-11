from functools import wraps
from urllib.parse import urljoin, urlparse

from flask import Blueprint, render_template, redirect, url_for, flash, session, request
from sqlalchemy import func

from app import db
from app.forms.login_form import LoginForm
from app.forms.registro_form import RegistroForm
from app.models.user import User
from app.services.permissao_service import PermissaoService

bp = Blueprint('auth', __name__, url_prefix='/auth')


def usuario_atual():
    user_id = session.get('usuario_id')
    if not user_id:
        return None
    usuario = db.session.get(User, user_id)
    if usuario is None or not usuario.ativo:
        session.pop('usuario_id', None)
        return None
    return usuario


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if usuario_atual() is None:
            flash('Entre na sua conta de colaborador para cadastrar ou administrar tutoriais.', 'aviso')
            return redirect(url_for('auth.login', next=request.url))
        return view(*args, **kwargs)
    return wrapped_view


def _destino_seguro(destino):
    if not destino:
        return url_for('main.index')
    base = urlparse(request.host_url)
    alvo = urlparse(urljoin(request.host_url, destino))
    if alvo.scheme in ('http', 'https') and base.netloc == alvo.netloc:
        return destino
    return url_for('main.index')


@bp.app_context_processor
def injetar_usuario():
    usuario = usuario_atual()
    return {
        'usuario_logado': usuario,
        'e_admin': PermissaoService.e_admin(usuario),
        'pode_cadastrar': PermissaoService.pode_cadastrar(usuario),
    }


@bp.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if usuario_atual():
        return redirect(url_for('main.index'))
    form = RegistroForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if PermissaoService.email_e_admin(email):
            flash('Este e-mail é de administrador e não pode ser cadastrado aqui. Entre pelo SUAP.', 'aviso')
            return render_template('auth/cadastro.html', form=form)
        existente = User.query.filter(func.lower(User.email) == email).first()
        if existente:
            flash('Já existe uma conta cadastrada com esse e-mail.', 'aviso')
            return render_template('auth/cadastro.html', form=form)
        usuario = User(nome=form.nome.data.strip(), email=email, tipo='colaborador')
        usuario.definir_senha(form.senha.data)
        db.session.add(usuario)
        db.session.commit()
        session.clear()
        session['usuario_id'] = usuario.id
        flash('Conta criada com sucesso! Peça a um administrador a permissão para cadastrar tutoriais.', 'sucesso')
        return redirect(url_for('main.index'))
    return render_template('auth/cadastro.html', form=form)


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if usuario_atual():
        return redirect(url_for('main.index'))
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        usuario = User.query.filter(func.lower(User.email) == email).first()
        if usuario and PermissaoService.e_admin(usuario):
            flash('Administradores entram somente pelo botão "Entrar com SUAP".', 'aviso')
            return render_template('auth/login.html', form=form)
        if usuario and usuario.ativo and usuario.verificar_senha(form.senha.data):
            session.clear()
            session['usuario_id'] = usuario.id
            flash(f'Bem-vindo(a), {usuario.nome}!', 'sucesso')
            return redirect(_destino_seguro(request.args.get('next')))
        flash('E-mail ou senha incorretos.', 'aviso')
    return render_template('auth/login.html', form=form)


@bp.route('/sair', methods=['POST'])
def logout():
    session.clear()
    flash('Você saiu da sua conta.', 'sucesso')
    return redirect(url_for('main.index'))
