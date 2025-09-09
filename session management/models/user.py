from datetime import datetime

class User:
    def __init__(self, user_id: str, username: str, email: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        user = cls(
            user_id=data['user_id'],
            username=data['username'],
            email=data['email']
        )
        user.created_at = data.get('created_at', datetime.now().isoformat())
        return user