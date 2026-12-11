from datetime import date
from functools import wraps
from secrets import token_urlsafe
from urllib.parse import urljoin

from flask import Blueprint, render_template, redirect, url_for, request, flash, abort, session, current_app
from app.categorias import CATEGORIAS
from app.forms.tutorial_form import TutorialForm
from app.services.tutorial_service import TutorialService
from app.services.visualizacao_service import VisualizacaoService
from datetime import timedelta

from app import db
from app.auth import login_required, usuario_atual
from app.models.user import User
from app.services.cadastro_service import CadastroService
from app.services.permissao_service import PermissaoService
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


@bp.app_template_filter('horario_local')
def horario_local(momento):
    """data_cadastro é gravada em UTC; o Brasil (sem horário de verão) está em UTC-3."""
    return momento - timedelta(hours=3) if momento else None


def _contexto_dono(tutoriais):
    """Nome de quem cadastrou cada tutorial e quais o usuário logado pode alterar."""
    donos = CadastroService.donos()
    ids = {donos[t.id] for t in tutoriais if t.id in donos}
    nomes = {}
    if ids:
        nomes = {u.id: u.nome for u in User.query.filter(User.id.in_(ids)).all()}
    cadastrado_por = {t.id: nomes.get(donos[t.id]) for t in tutoriais if t.id in donos}

    usuario = usuario_atual()
    pode_editar, pode_excluir = set(), set()
    if usuario is not None:
        funcoes = PermissaoService.funcoes_de(usuario)
        admin = PermissaoService.e_admin(usuario)
        for t in tutoriais:
            # Não administradores só mexem nos próprios vídeos (e precisam da função).
            meu = admin or donos.get(t.id) == usuario.id
            if meu and 'editar' in funcoes:
                pode_editar.add(t.id)
            if meu and 'excluir' in funcoes:
                pode_excluir.add(t.id)
    return cadastrado_por, pode_editar, pode_excluir


def _pode(funcao, tutorial_id):
    usuario = usuario_atual()
    if funcao not in PermissaoService.funcoes_de(usuario):
        return False
    return PermissaoService.e_admin(usuario) or CadastroService.donos().get(tutorial_id) == usuario.id


ORDENACOES = {
    'recentes': 'Adicionados recentemente',
    'data_nova': 'Data do vídeo: mais recente',
    'data_antiga': 'Data do vídeo: mais antiga',
    'mais_vistos': 'Mais assistidos',
    'menos_vistos': 'Menos assistidos',
}


def _ordenar(tutoriais, ordem, visualizacoes):
    # A lista já chega ordenada por data de cadastro (mais recentes primeiro).
    # sorted() é estável, então os empates mantêm essa ordem.
    if ordem == 'data_nova':
        return sorted(tutoriais, key=lambda t: t.data or date.min, reverse=True)
    if ordem == 'data_antiga':
        return sorted(tutoriais, key=lambda t: t.data or date.max)
    if ordem == 'mais_vistos':
        return sorted(tutoriais, key=lambda t: visualizacoes.get(t.id, 0), reverse=True)
    if ordem == 'menos_vistos':
        return sorted(tutoriais, key=lambda t: visualizacoes.get(t.id, 0))
    return tutoriais


@bp.route('/')
def index():
    categoria = request.args.get('categoria')
    subcategoria = request.args.get('subcategoria')
    tutoriais = TutorialService.listar(categoria, subcategoria)
    visualizacoes = VisualizacaoService.totais()
    ordem = request.args.get('ordem', 'recentes')
    if ordem not in ORDENACOES:
        ordem = 'recentes'
    tutoriais = _ordenar(tutoriais, ordem, visualizacoes)
    cadastrado_por, pode_editar, pode_excluir = _contexto_dono(tutoriais)
    return render_template('index.html', tutoriais=tutoriais,
                           visualizacoes=visualizacoes,
                           cadastrado_por=cadastrado_por,
                           pode_editar=pode_editar, pode_excluir=pode_excluir,
                           ordem=ordem, ordenacoes=ORDENACOES)


@bp.route('/visualizacao/<int:tutorial_id>', methods=['POST'])
def registrar_visualizacao(tutorial_id):
    if TutorialService.buscar_por_id(tutorial_id) is None:
        abort(404)
    VisualizacaoService.registrar(tutorial_id)
    return '', 204


@bp.route('/cadastrar', methods=['GET', 'POST'])
@login_required
def cadastrar():
    if not PermissaoService.pode_cadastrar(usuario_atual()):
        flash('Você ainda não tem permissão para cadastrar vídeos. Peça a um administrador.', 'aviso')
        return redirect(url_for('main.index'))
    form = TutorialForm()
    if form.validate_on_submit():
        tutorial = TutorialService.cadastrar(_dados_do_form(form))
        CadastroService.registrar(tutorial.id, usuario_atual().id)
        flash('Tutorial cadastrado com sucesso!', 'sucesso')
        return redirect(url_for('main.index'))
    return render_template('cadastrar_tutorial.html', form=form)


@bp.route('/editar/<int:tutorial_id>', methods=['GET', 'POST'])
@login_required
def editar(tutorial_id):
    tutorial = TutorialService.buscar_por_id(tutorial_id)
    if tutorial is None:
        abort(404)
    if not _pode('editar', tutorial_id):
        flash('Você não tem permissão para editar este tutorial. Peça a um administrador.', 'aviso')
        return redirect(url_for('main.index'))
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
    if not _pode('excluir', tutorial_id):
        flash('Você não tem permissão para excluir este tutorial. Peça a um administrador.', 'aviso')
        return redirect(url_for('main.index'))
    TutorialService.excluir(tutorial_id)
    CadastroService.remover(tutorial_id)
    VisualizacaoService.remover(tutorial_id)
    flash('Tutorial removido com sucesso!', 'aviso')
    return redirect(url_for('main.index'))


@bp.route('/pesquisar')
def pesquisar():
    termo = request.args.get('q', '').strip()
    tutoriais = TutorialService.pesquisar(termo) if termo else []
    cadastrado_por, pode_editar, pode_excluir = _contexto_dono(tutoriais)
    return render_template('listar_tutoriais.html', tutoriais=tutoriais, termo=termo,
                           visualizacoes=VisualizacaoService.totais(),
                           cadastrado_por=cadastrado_por,
                           pode_editar=pode_editar, pode_excluir=pode_excluir)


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


def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not PermissaoService.e_admin(usuario_atual()):
            flash('Esta área é exclusiva para administradores.', 'aviso')
            return redirect(url_for('main.index'))
        return view(*args, **kwargs)
    return wrapped_view


@bp.route('/admin/usuarios')
@login_required
@admin_required
def admin_usuarios():
    usuarios = User.query.order_by(User.nome).all()
    return render_template('admin_usuarios.html', usuarios=usuarios,
                           funcoes=PermissaoService.todas(),
                           admins={u.id for u in usuarios if PermissaoService.e_admin(u)})


@bp.route('/admin/usuarios/<int:usuario_id>/funcoes', methods=['POST'])
@login_required
@admin_required
def admin_funcoes(usuario_id):
    usuario = db.session.get(User, usuario_id)
    if usuario is None:
        abort(404)
    PermissaoService.definir(usuario_id, request.form.getlist('funcoes'))
    flash(f'Funções de {usuario.nome} atualizadas.', 'sucesso')
    return redirect(url_for('main.admin_usuarios'))
