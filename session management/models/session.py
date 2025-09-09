from datetime import datetime
import secrets

class UserSession:
    def __init__(self, user_id: str, session_data: dict = None):
        self.session_id = secrets.token_urlsafe(32)
        self.user_id = user_id
        self.session_data = session_data or {}
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            'session_id': self.session_id,
            'user_id': self.user_id,
            'session_data': self.session_data,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, session_id: str, data: dict):
        session = cls.__new__(cls) 
        session.session_id = session_id
        session.user_id = data['user_id']
        session.session_data = data.get('session_data', {})
        session.created_at = data.get('created_at', datetime.now().isoformat())
        return session