from flask_restful import Resource
from ..models.models import *

class UserView(Resource):
    def get(self, user_id):
        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404
        return {
            'user_id': user.user_id,
            'status': user.status,
            'email': user.email,
            'role': user.role,
            'name': f"{user.profile.first_name} {user.profile.last_name}" if user.profile else None,
        }, 200