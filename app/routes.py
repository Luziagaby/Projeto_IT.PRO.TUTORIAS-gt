from secrets import token_urlsafe
from urllib.parse import urljoin

from flask import Blueprint, render_template, redirect, url_for, request, flash, abort, session, current_app
from app.categorias import CATEGORIAS
from app.forms.tutorial_form import TutorialForm
from app.services.tutorial_service import TutorialService
from app.services.visualizacao_service import VisualizacaoService
from app.auth import login_required
from app.services.SuapAuthenticationService import SuapAuthenticationService
from app.services.AuthenticationService import AuthenticationService

bp = Blueprint('main', __name__)


@bp.app_context_processor
def injetar_menu_categorias():
    return {'menu_categorias': CATEGORIAS}


def _dados_do_form(form):
    return {
        'titulo': form.titulo.data.strip(),
        'descricao': form.descricao.data,
        'categoria': form.categoria.data,
        'subcategoria': form.subcategoria.data or None,
        'autor': form.autor.data.strip(),
        'data': form.data.data,
        'versao': form.versao.data,
        'link_video': form.link_video.data.strip(),
    }


@bp.route('/')
def index():
    categoria = request.args.get('categoria')
    subcategoria = request.args.get('subcategoria')
    tutoriais = TutorialService.listar(categoria, subcategoria)
    return render_template('index.html', tutoriais=tutoriais,
                           visualizacoes=VisualizacaoService.totais())


@bp.route('/visualizacao/<int:tutorial_id>', methods=['POST'])
def registrar_visualizacao(tutorial_id):
    if TutorialService.buscar_por_id(tutorial_id) is None:
        abort(404)
    VisualizacaoService.registrar(tutorial_id)
    return '', 204


@bp.route('/cadastrar', methods=['GET', 'POST'])
@login_required
def cadastrar():
    form = TutorialForm()
    if form.validate_on_submit():
        TutorialService.cadastrar(_dados_do_form(form))
        flash('Tutorial cadastrado com sucesso!', 'sucesso')
        return redirect(url_for('main.index'))
    return render_template('cadastrar_tutorial.html', form=form)


@bp.route('/editar/<int:tutorial_id>', methods=['GET', 'POST'])
@login_required
def editar(tutorial_id):
    tutorial = TutorialService.buscar_por_id(tutorial_id)
    if tutorial is None:
        abort(404)
    form = TutorialForm(obj=tutorial)
    if form.validate_on_submit():
        TutorialService.atualizar(tutorial_id, _dados_do_form(form))
        flash('Tutorial atualizado com sucesso!', 'sucesso')
        return redirect(url_for('main.index'))
    return render_template('editar_tutorial.html', form=form, tutorial=tutorial)


@bp.route('/excluir/<int:tutorial_id>', methods=['POST'])
@login_required
def excluir(tutorial_id):
    tutorial = TutorialService.buscar_por_id(tutorial_id)
    if tutorial is None:
        abort(404)
    TutorialService.excluir(tutorial_id)
    flash('Tutorial removido com sucesso!', 'aviso')
    return redirect(url_for('main.index'))


@bp.route('/pesquisar')
def pesquisar():
    termo = request.args.get('q', '').strip()
    tutoriais = TutorialService.pesquisar(termo) if termo else []
    return render_template('listar_tutoriais.html', tutoriais=tutoriais, termo=termo,
                           visualizacoes=VisualizacaoService.totais())


def _falha_suap(mensagem):
    flash(mensagem, 'aviso')
    return redirect(url_for('auth.login'))


def _suap_redirect_uri():
    return request.host_url.rstrip('/') + url_for('main.suap_callback')


@bp.route('/login-suap')
def login_suap():
    if not current_app.config['SUAP_CLIENT_ID'] or not current_app.config['SUAP_CLIENT_SECRET']:
        return _falha_suap('Login com SUAP ainda não configurado.')
    state = token_urlsafe(32)
    session['suap_oauth_state'] = state
    return redirect(SuapAuthenticationService.authorization_url(state, _suap_redirect_uri()))


@bp.route('/suap/callback')
def suap_callback():
    state = session.pop('suap_oauth_state', None)
    if request.args.get('error') or not state or state != request.args.get('state', ''):
        return _falha_suap('Falha na autenticação do SUAP.')

    code = request.args.get('code')
    if not code:
        return _falha_suap('Código de autorização do SUAP não recebido.')

    tokens = SuapAuthenticationService.exchange_code(code, _suap_redirect_uri())
    if not tokens or not tokens.get('access_token'):
        return _falha_suap('Não foi possível obter o token do SUAP.')

    dados = SuapAuthenticationService.meus_dados(tokens['access_token'])
    if dados is None:
        return _falha_suap('Não foi possível consultar os dados do SUAP.')

    usuario = AuthenticationService.login_suap(dados)
    if usuario is None:
        return _falha_suap('Não foi possível vincular esta conta SUAP a um usuário local.')

    foto = dados.get('url_foto_75x100') or dados.get('url_foto') or dados.get('foto')
    foto_url = urljoin(current_app.config['SUAP_URL'] + '/', foto) if foto else None
    # usuario_logado é repassado porque a sessão acabou de ser criada nesta requisição.
    return render_template('suap_eu.html', title='Perfil SUAP', dados=dados,
                           foto_url=foto_url, usuario_logado=usuario)
