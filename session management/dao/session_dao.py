import redis
import json
from typing import Optional
from models.session import UserSession

class SessionDAO:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.KEY_PREFIX = "session:"
        self.DEFAULT_TTL = 1800
    
    def save_session(self, session: UserSession, ttl: int = None) -> bool:
        """Save session to Redis with TTL"""
        try:
            key = f"{self.KEY_PREFIX}{session.session_id}"
            session_data = json.dumps(session.to_dict())
            self.redis.setex(key, ttl or self.DEFAULT_TTL, session_data)
            return True
        except Exception as e:
            print(f"Error saving session: {e}")
            return False


    def get_session(self, session_id: str) -> Optional[UserSession]:
        """Get session from Redis by session_id"""
        try:
            key = f"{self.KEY_PREFIX}{session_id}"
            session_data = self.redis.get(key)
            if not session_data:
                return None

            session_dict = json.loads(session_data.decode('utf-8'))
            return UserSession.from_dict(session_id, session_dict)
            
        except Exception as e:
            print(f"Error getting session: {e}")
            return None
    
    def delete_session(self, session_id: str) -> bool:
        """Delete session from Redis (logout)"""
        try:
            key = f"{self.KEY_PREFIX}{session_id}"
            result = self.redis.delete(key)
            return result > 0
        except Exception as e:
            print(f"Error deleting session: {e}")
            return False

    def extend_session(self, session_id: str, additional_seconds: int = None) -> bool:
        """Extend session TTL (user activity detected)"""
        try:
            key = f"{self.KEY_PREFIX}{session_id}"
            if not self.redis.exists(key):
                return False
            
            ttl = additional_seconds or self.DEFAULT_TTL
            current_ttl = self.redis.ttl(key)
            if current_ttl > self.DEFAULT_TTL * 2:
                ttl = 7 * 24 * 3600

            result = self.redis.expire(key, ttl)
            return result
            
        except Exception as e:
            print(f"Error extending session: {e}")
            return False