from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()


from .models.models import *
from .controllers import version_1 as v1

def create_app():
    """Create a Flask application instance."""
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql:///library-db'
    db.init_app(app)
    migrate.init_app(app, db)
    app.register_blueprint(v1)
    return app