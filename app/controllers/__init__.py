from flask_restful import Api
from flask import Blueprint

from .user_controller import UserView

version_1 = Blueprint('api_v1', __name__)
api = Api(version_1)
api.add_resource(UserView, '/users/<int:user_id>')
