from flask_restful import Resource, request
from ..models.models import *
from ..schemas.schemas import UserSchema, UserProfileSchema

class UserView(Resource):
    def get(self, user_id):
        print(f"Fetching user with ID: {user_id}")
        if user_id == 0:
            users = User.query.all()
            return [UserSchema.dump(user) for user in users], 200
        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404
        return UserSchema.dump(user), 200
    
class CreateUser(Resource):
    def post(self):
        data = request.get_json()
        email = data.get('email')
        password_hash = data.get('password_hash')
        role = data.get('role')

        if not email or not password_hash or not role:
            return {'message': 'Missing required fields'}, 400

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return {'message': 'User with this email already exists'}, 400

        new_user = User(status='active', email=email, password_hash=password_hash, role=role)
        db.session.add(new_user)
        db.session.commit()

        new_user_profile = UserProfile(
            user_id=new_user.user_id,
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', ''),
            date_of_birth=data.get('date_of_birth', '2000-01-01'),
            address=data.get('address', ''),
            phone_number=data.get('phone_number', '')
        )
        db.session.add(new_user_profile)
        db.session.commit()

        return UserSchema.dump(new_user), 201

class EditUser(Resource):
    def put(self, user_id):
        data = request.get_json()
        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404

        user.status = data.get('status', user.status)
        user.email = data.get('email', user.email)
        user.role = data.get('role', user.role)

        db.session.commit()

        profile = UserProfile.query.filter_by(user_id=user_id).first()
        if profile:
            profile.first_name = data.get('first_name', profile.first_name)
            profile.last_name = data.get('last_name', profile.last_name)
            profile.date_of_birth = data.get('date_of_birth', profile.date_of_birth)
            profile.address = data.get('address', profile.address)
            profile.phone_number = data.get('phone_number', profile.phone_number)

            db.session.commit()

        return UserSchema.dump(user), 200

class DeleteUser(Resource):
    def delete(self, user_id):
        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404

        profile = UserProfile.query.filter_by(user_id=user_id).first()
        if profile:
            db.session.delete(profile)

        db.session.delete(user)
        db.session.commit()

        return {'message': 'User deleted successfully'}, 200