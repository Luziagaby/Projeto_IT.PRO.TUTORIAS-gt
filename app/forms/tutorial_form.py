from urllib.parse import urlparse, parse_qs
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, DateField, SelectField, SubmitField
from wtforms.validators import DataRequired, Optional, ValidationError, Length
from app.categorias import CATEGORIAS

OPCOES_CATEGORIA = [('', 'Selecione...')] + [(c, c) for c in CATEGORIAS]
OPCOES_SUBCATEGORIA = [('', 'Selecione...')] + [(sub, sub) for subs in CATEGORIAS.values() for sub in subs]


class TutorialForm(FlaskForm):
    titulo = StringField('Título', validators=[DataRequired(), Length(max=200)])
    descricao = TextAreaField('Descrição', validators=[Optional()])
    categoria = SelectField('Categoria', choices=OPCOES_CATEGORIA, validators=[DataRequired(message='Escolha uma categoria.')])
    subcategoria = SelectField('Subcategoria', choices=OPCOES_SUBCATEGORIA, validators=[Optional()])
    autor = StringField('Autor', validators=[DataRequired(), Length(max=150)])
    data = DateField('Data', validators=[DataRequired()], format='%Y-%m-%d')
    versao = StringField('Versão', validators=[Optional(), Length(max=20)])
    link_video = StringField('Link do Vídeo', validators=[DataRequired(), Length(max=500)])
    submit = SubmitField('Salvar')

    def validate_subcategoria(self, field):
        if field.data and field.data not in CATEGORIAS.get(self.categoria.data, []):
            raise ValidationError('Essa subcategoria não pertence à categoria escolhida.')

    def validate_link_video(self, field):
        url = urlparse(field.data.strip())
        host = (url.hostname or '').lower()
        dominios_validos = {'youtube.com', 'www.youtube.com', 'm.youtube.com', 'youtu.be', 'www.youtube-nocookie.com', 'youtube-nocookie.com'}
        if url.scheme not in {'http', 'https'} or host not in dominios_validos:
            raise ValidationError('Informe um link válido do YouTube.')
        video_id = parse_qs(url.query).get('v', [''])[0]
        if host.endswith('youtu.be'):
            video_id = url.path.strip('/').split('/')[0]
        elif not video_id:
            partes = [p for p in url.path.split('/') if p]
            if len(partes) >= 2 and partes[0] in {'embed', 'shorts', 'live'}:
                video_id = partes[1]
        if not video_id or len(video_id) > 20:
            raise ValidationError('Não foi possível identificar o vídeo nesse link do YouTube.')
