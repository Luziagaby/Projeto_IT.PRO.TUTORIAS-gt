import json
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from flask import current_app


class SuapAuthenticationService:
    @staticmethod
    def authorization_url(state, redirect_uri):
        params = urlencode({
            'response_type': 'code',
            'client_id': current_app.config['SUAP_CLIENT_ID'],
            'redirect_uri': redirect_uri,
            'state': state,
        })
        return f"{current_app.config['SUAP_URL']}/o/authorize/?{params}"

    @staticmethod
    def exchange_code(code, redirect_uri):
        data = urlencode({
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': redirect_uri,
            'client_id': current_app.config['SUAP_CLIENT_ID'],
            'client_secret': current_app.config['SUAP_CLIENT_SECRET'],
        }).encode()
        return SuapAuthenticationService._requisitar(Request(
            f"{current_app.config['SUAP_URL']}/o/token/",
            data=data,
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
        ))

    @staticmethod
    def meus_dados(access_token):
        return SuapAuthenticationService._requisitar(Request(
            f"{current_app.config['SUAP_URL']}/api/rh/meus-dados/",
            headers={
                'Authorization': f'Bearer {access_token}',
                'Accept': 'application/json',
            },
        ))

    @staticmethod
    def _requisitar(requisicao):
        """Retorna o JSON da resposta como dicionário, ou None em caso de falha."""
        try:
            with urlopen(requisicao, timeout=15) as response:
                dados = json.load(response)
        except (OSError, HTTPException, ValueError):
            return None
        return dados if isinstance(dados, dict) else None
