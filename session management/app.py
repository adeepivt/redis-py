from flask import Flask, request, jsonify, make_response
import redis
from models.user import User
from models.session import UserSession  
from dao.session_dao import SessionDAO

app = Flask(__name__)

redis_client = redis.Redis(host='localhost', port=6379, db=0)
session_dao = SessionDAO(redis_client)

USERS = {
    "john": {"user_id": "123", "username": "john", "email": "john@example.com", "password": "password123"},
    "jane": {"user_id": "456", "username": "jane", "email": "jane@example.com", "password": "password456"}
}

@app.route('/login', methods=['POST'])
def login():
    """Login endpoint"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if username in USERS and USERS[username]['password'] == password:
        user_data = USERS[username]
        
        session = UserSession(user_data['user_id'], {
            'username': username,
            'email': user_data['email'],
            'login_time': UserSession(user_data['user_id']).created_at
        })
        
        success = session_dao.save_session(session)
        
        if success:
            response = make_response(jsonify({
                'success': True,
                'message': 'Login successful',
                'session_id': session.session_id
            }))
            response.set_cookie('session_id', session.session_id, max_age=1800)
            return response
        else:
            return jsonify({'success': False, 'message': 'Session creation failed'}), 500
    else:
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/profile', methods=['GET'])
def get_profile():
    """Get user profile - requires valid session"""

    session_id = request.cookies.get('session_id') or request.headers.get('Session-ID')
    if not session_id:
        return jsonify({'success': False, 'message': 'No session provided'}), 401
    
    session = session_dao.get_session(session_id)
    if not session:
        return jsonify({'success': False, 'message': 'Session invalid or expired'}), 401

    session_dao.extend_session(session_id)

    return jsonify({
        'success': True,
        'user_id': session.user_id,
        'session_data': session.session_data,
        'message': 'Profile retrieved successfully'
    })

@app.route('/logout', methods=['POST'])
def logout():
    """Logout endpoint - deletes session"""
    session_id = request.cookies.get('session_id') or request.headers.get('Session-ID')
    
    if not session_id:
        return jsonify({'success': False, 'message': 'No session to logout'}), 400

    success = session_dao.delete_session(session_id)
    
    response = make_response(jsonify({
        'success': True,
        'message': 'Logged out successfully'
    }))

    response.set_cookie('session_id', '', expires=0)
    
    return response

if __name__ == '__main__':
    app.run(debug=True, port=5000)