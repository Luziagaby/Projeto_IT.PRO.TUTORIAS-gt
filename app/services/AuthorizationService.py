from flask import abort, request
from flask_login import current_user


PERMISSOES_ROTAS = {
    "area_plus": ["PLUS"],
    "area_usuarios": ["PADRAO", "PLUS"],
}


def autorizar(lista_permissoes):
    """Interrompe a requisição quando o usuário não possui o perfil exigido."""
    if not current_user.is_authenticated:
        abort(403)

    if current_user.role not in lista_permissoes:
        abort(403)


def verificar_autorizacao():
    """Verifica automaticamente as permissões configuradas para o endpoint."""
    lista_permissoes = PERMISSOES_ROTAS.get(request.endpoint)

    if lista_permissoes is not None:
        autorizar(lista_permissoes)