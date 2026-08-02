import os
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
    DATABASE_URL = os.environ.get('DATABASE_URL', 'postgresql:///library-db')
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
    db.init_app(app)
    migrate.init_app(app, db)
    app.register_blueprint(v1)
    return app