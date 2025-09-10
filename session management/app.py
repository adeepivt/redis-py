from flask import Flask, request, jsonify, make_response, render_template, url_for, redirect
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

@app.route('/')
def home():
    session_id = request.cookies.get('session_id')
    if session_id:
        user_session = session_dao.get_session(session_id)
        if user_session and session_dao.get_session(session_id):
            return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    """Login endpoint"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    remember_me = data.get('remember_me', False)

    if username in USERS and USERS[username]['password'] == password:
        user_data = USERS[username]
        
        session = UserSession(user_data['user_id'], {
            'username': username,
            'email': user_data['email'],
            'login_time': UserSession(user_data['user_id']).created_at
        })
        
        ttl = 7*24*3600 if remember_me else 1800
        success = session_dao.save_session(session, ttl)
        
        if success:
            response = make_response(jsonify({
                'success': True,
                'message': 'Login successful',
                'session_id': session.session_id
            }))
            response.set_cookie('session_id', session.session_id, max_age=1800)
            print("Cookies stored in response:", request.cookies)
            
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


@app.route('/dashboard')
def dashboard():
    """Dashboard page - requires session"""

    session_id = request.cookies.get('session_id')
    
    if not session_id:
        return render_template('login.html', error="Please login first")
    
    session = session_dao.get_session(session_id)
    if not session:
        return render_template('login.html', error="Session expired, please login again")
    
    return render_template('dashboard.html', session_data=session.session_data)


if __name__ == '__main__':
    app.run(debug=True, port=5000)