from flask import Blueprint, render_template, redirect, url_for, request, flash, abort
from app.categorias import CATEGORIAS
from app.forms.tutorial_form import TutorialForm
from app.services.tutorial_service import TutorialService
from app.auth import login_required

bp = Blueprint('main', __name__)


@bp.app_context_processor
def injetar_menu_categorias():
    print('jkhgjhg')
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
    return render_template('index.html', tutoriais=tutoriais)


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
    return render_template('listar_tutoriais.html', tutoriais=tutoriais, termo=termo)
