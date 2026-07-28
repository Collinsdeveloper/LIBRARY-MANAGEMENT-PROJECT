class UserSchema:
    @staticmethod
    def dump(user):
        return {
            'user_id': user.user_id,
            'status': user.status,
            'email': user.email,
            'role': user.role,
            'name': f"{user.profile.first_name} {user.profile.last_name}" if user.profile else None,
        }
