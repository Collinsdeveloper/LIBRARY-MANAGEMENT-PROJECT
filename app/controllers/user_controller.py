from flask_restful import Resource
from ..models.models import *
from ..schemas.user_schema import UserSchema

class UserView(Resource):
    def get(self, user_id):
        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404

        return UserSchema.dump(user), 200