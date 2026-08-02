
from flask_restful import Resource, request
from ..models.models import *
from ..schemas.schemas import UserSchema

from datetime import datetime, timedelta, timezone
import os
import jwt
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()


def paginate(query, serializer):
    """Return a bounded, metadata-rich page from a SQLAlchemy query."""
    page = max(request.args.get('page', 1, type=int) or 1, 1)
    per_page = min(max(request.args.get('per_page', 10, type=int) or 10, 1), 100)
    result = query.paginate(page=page, per_page=per_page, error_out=False)
    return {
        'items': [serializer(item) for item in result.items],
        'pagination': {
            'page': result.page,
            'per_page': result.per_page,
            'total': result.total,
            'pages': result.pages,
            'has_next': result.has_next,
            'has_prev': result.has_prev,
        }
    }

def generate_token(user):
    key = os.getenv("SECRET_KEY")
    if not key:
        raise ValueError("SECRET_KEY environment variable is not set")
        
    now = datetime.now(timezone.utc)
    payload = {
        'user_id': user.user_id,
        'email': user.email,
        'role': user.role,
        'iat': int(now.timestamp()),
        'exp': int((now + timedelta(hours=1)).timestamp())
    }
    
    return jwt.encode(payload, key, algorithm='HS256')

def decode_token(token):
    key = os.getenv("SECRET_KEY")
    if not key:
        raise ValueError("SECRET_KEY environment variable is not set")
    try:
        payload = jwt.decode(token, key, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return "Token has expired"
    except jwt.InvalidTokenError:
        return "Invalid token"


class UserAuthView(Resource):
    def post(self):
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')


        if not email or not password:
            return {'message': 'Missing required fields'}, 400

        user = User.query.filter_by(email=email).first()
        if not user:
            return {'message': 'Invalid email or password'}, 401

        if not Bcrypt().check_password_hash(user.password_hash, password):
            return {'message': 'Invalid email or password'}, 401

        token = generate_token(user)   

        return {'token': token, 'user': UserSchema.dump(user)}, 200



        # return UserSchema.dump(user), 200

class UserView(Resource):
    def get(self, user_id):
        print(f"Fetching user with ID: {user_id}")
        if user_id == 0:
            users = User.query.order_by(User.user_id)
            return paginate(users, UserSchema.dump), 200
        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404
        return UserSchema.dump(user), 200
    
class CreateUser(Resource):
    def post(self):
        data = request.get_json()
        email = data.get('email')
        status = data.get('status', 'active')
        password = data.get('password')
        role = data.get('role')

        authorization = request.headers.get('Authorization', '')
        if not authorization.startswith('Bearer '):
            return {'message': 'Authentication token is required'}, 401

        token = authorization.split(' ', 1)[1]
        print(f"Received token: {token}")

        token_payload = decode_token(token)
        if isinstance(token_payload, str):
            return {'message': token_payload}, 401

        print(f"Decoded token payload: {token_payload}")

        if token_payload.get('role') != 'Admin':
            return {'message': 'Admin privileges are required to create a user'}, 403


        password_hash = Bcrypt().generate_password_hash(password).decode('utf-8')


        if not email or not password_hash or not role:
            return {'message': 'Missing required fields'}, 400

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return {'message': 'User with this email already exists'}, 400

        new_user = User(status=status, email=email, password_hash=password_hash, role=role)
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


class RegisterUser(Resource):
    """Create a public reader account without granting staff privileges."""
    def post(self):
        data = request.get_json() or {}
        email = data.get('email')
        password = data.get('password')
        role = data.get('role', 'student')

        if not email or not password:
            return {'message': 'Email and password are required'}, 400
        if role not in ('student', 'librarian'):
            return {'message': 'Choose a valid registration role'}, 400

        if User.query.filter_by(email=email).first():
            return {'message': 'User with this email already exists'}, 400

        user = User(
            status='active',
            email=email,
            password_hash=Bcrypt().generate_password_hash(password).decode('utf-8'),
            role=role
        )
        db.session.add(user)
        db.session.flush()

        db.session.add(UserProfile(
            user_id=user.user_id,
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', ''),
            date_of_birth=data.get('date_of_birth', '2000-01-01'),
            address=data.get('address', ''),
            phone_number=data.get('phone_number', '')
        ))
        db.session.commit()
        return UserSchema.dump(user), 201

class EditUser(Resource):
    def put(self, user_id):
        data = request.get_json()
        authorization = request.headers.get('Authorization', '')
        if not authorization.startswith('Bearer '):
            return {'message': 'Authentication token is required'}, 401

        token = authorization.split(' ', 1)[1]
        print(f"Received token: {token}")

        token_payload = decode_token(token)
        if isinstance(token_payload, str):
            return {'message': token_payload}, 401

        print(f"Decoded token payload: {token_payload}")

        if token_payload.get('role') != 'Admin':
            return {'message': 'Admin privileges are required to edit a user'}, 403



        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404

        user.status = data.get('status', user.status)
        user.email = data.get('email', user.email)
        user.role = data.get('role', user.role)
        password = data.get('password')
        if password:
            hashed_password = Bcrypt().generate_password_hash(password).decode('utf-8')
        else:
            return {'message': 'Password is required for updating user'}, 400
            
        user.password_hash = hashed_password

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

        authorization = request.headers.get('Authorization', '')
        if not authorization.startswith('Bearer '):
            return {'message': 'Authentication token is required'}, 401

        token = authorization.split(' ', 1)[1]
        print(f"Received token: {token}")

        token_payload = decode_token(token)
        if isinstance(token_payload, str):
            return {'message': token_payload}, 401

        print(f"Decoded token payload: {token_payload}")

        if token_payload.get('role') != 'Admin':
            return {'message': 'Admin privileges are required to delete a user'}, 403


        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404

        profile = UserProfile.query.filter_by(user_id=user_id).first()
        if profile:
            db.session.delete(profile)

        db.session.delete(user)
        db.session.commit()

        return {'message': 'User deleted successfully'}, 200
