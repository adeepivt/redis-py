import redis
from flask import Flask

app = Flask(__name__)

# Connect to Redis
redis_client = redis.Redis(
    host='localhost',
    port=6379, 
    db=0, 
    decode_responses=True 
)


@app.route('/test-redis')
def test_redis():
    try:
        redis_client.set("test_key", "Hello Redis!")
        value = redis_client.get("test_key")
        
        return f"Success! Redis returned: {value}"
    except Exception as e:
        return f"Redis connection failed: {e}"

@app.route('/explore-redis')
def explore_redis():
    """Let's explore different Redis data types"""

    redis_client.set("user_name", "John Doe")
    name = redis_client.get("user_name")
    
    user_session = {
        "user_id": "123",
        "username": "john_doe", 
        "email": "john@email.com",
        "login_time": "2025-09-08 18:40"
    }
    
    redis_client.hset("session:abc123", mapping=user_session)
    retrieved_session = redis_client.hgetall("session:abc123")

    username = redis_client.hget("session:abc123", "username")
    
    return {
        "string_example": name,
        "hash_example": retrieved_session,
        "single_field": username
    }


if __name__ == '__main__':
    app.run(debug=True)
