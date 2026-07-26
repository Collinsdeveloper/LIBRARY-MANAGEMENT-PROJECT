from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db= SQLAlchemy()
migrate = Migrate()


from .v1.models.models import *

def create_app():
    """Create a Flask application instance."""
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql:///library-db'
    db.init_app(app)
    migrate.init_app(app, db)
    return app