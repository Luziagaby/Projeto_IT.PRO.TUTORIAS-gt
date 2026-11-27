from datetime import date, datetime
from urllib.parse import urlparse, parse_qs
from app import db


class Tutorial(db.Model):
    __tablename__ = 'tutoriais'

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    categoria = db.Column(db.String(100), nullable=False)
    subcategoria = db.Column(db.String(100), nullable=True)
    autor = db.Column(db.String(150), nullable=False)
    data = db.Column(db.Date, nullable=False, default=date.today)
    versao = db.Column(db.String(20), nullable=True)
    link_video = db.Column(db.String(500), nullable=False)
    data_cadastro = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def get_embed_url(self):
        url = urlparse(self.link_video or '')
        host = (url.hostname or '').lower()
        video_id = ''
        if host in {'youtu.be', 'www.youtu.be'}:
            video_id = url.path.strip('/').split('/')[0]
        elif host.endswith('youtube.com') or host.endswith('youtube-nocookie.com'):
            video_id = parse_qs(url.query).get('v', [''])[0]
            if not video_id:
                partes = [p for p in url.path.split('/') if p]
                if len(partes) >= 2 and partes[0] in {'embed', 'shorts', 'live'}:
                    video_id = partes[1]
        if not video_id:
            return ''
        return f'https://www.youtube-nocookie.com/embed/{video_id}'

    def to_dict(self):
        return {
            'id': self.id, 'titulo': self.titulo, 'descricao': self.descricao,
            'categoria': self.categoria, 'subcategoria': self.subcategoria,
            'autor': self.autor,
            'data': self.data.strftime('%Y-%m-%d') if self.data else None,
            'versao': self.versao, 'link_video': self.link_video,
        }

    def __repr__(self):
        return f'<Tutorial {self.titulo}>'
