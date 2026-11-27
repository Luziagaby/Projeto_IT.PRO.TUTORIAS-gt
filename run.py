import os
from app import create_app, db
from flask_talisman import Talisman

app = create_app()


csp = {
    'default-src': ["'self'"],
    'style-src': ["'self'", "'unsafe-inline'", 'https://cdn.jsdelivr.net', 'https://fonts.googleapis.com'],
    'font-src': ["'self'", 'https://fonts.gstatic.com', 'https://cdn.jsdelivr.net'],
    'script-src': ["'self'", 'https://cdn.jsdelivr.net'],
    'img-src': ["'self'", 'data:', 'https:'],
    'frame-src': ["'self'", 'https://www.youtube.com', 'https://www.youtube-nocookie.com'],
    'connect-src': ["'self'"],
}
Talisman(app, force_https=os.environ.get('FLASK_ENV') == 'production', content_security_policy=csp, frame_options='SAMEORIGIN')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1')
