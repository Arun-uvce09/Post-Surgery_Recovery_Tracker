from flask_bcrypt import Bcrypt
from flask import Flask

# flask_uploads can be incompatible with newer werkzeug versions; import defensively
try:
    from flask_uploads import configure_uploads, UploadSet, DOCUMENTS
    FLASK_UPLOADS_AVAILABLE = True
except Exception:
    configure_uploads = None
    UploadSet = None
    DOCUMENTS = None
    FLASK_UPLOADS_AVAILABLE = False
from backend.routes.auth import auth_bp
from backend.routes.admin import admin_bp
from backend.routes.user import user_bp
from backend.routes.chat import chat_bp
from backend.routes.reports import reports_bp
from backend.models.models import init_db, init_recovery_db

app = Flask(__name__,
            template_folder='../frontend/templates',
            static_folder='../frontend/static')

app.secret_key = 'your_secret_key'
bcrypt = Bcrypt(app)

if FLASK_UPLOADS_AVAILABLE:
    docs = UploadSet('docs', DOCUMENTS)
    app.config['UPLOADED_DOCS_DEST'] = 'backend/static/uploads'
    configure_uploads(app, docs)
else:
    # If flask-uploads isn't available or incompatible, skip upload setup.
    docs = None

init_db()
init_recovery_db()

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(user_bp)
app.register_blueprint(chat_bp)
app.register_blueprint(reports_bp)

if __name__ == '__main__':
    app.run(debug=True)
