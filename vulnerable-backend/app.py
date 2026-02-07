"""
Vulnerable Risk Control Backend
Simulates a session management system with weak RNG

WARNING: This is INTENTIONALLY VULNERABLE for educational purposes.
DO NOT use in production!
"""

from flask import Flask, request, jsonify, session
from flask_cors import CORS
import time
import hashlib
from weak_rng import WeakLCG
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'vulnerable_secret_key_do_not_use'  # Also weak!
CORS(app)

# Global RNG instance (seeded at server start - VULNERABLE!)
# In a real attack, the attacker would try to guess when the server started
server_start_time = int(time.time())
rng = WeakLCG(seed=server_start_time)

# Simulated user database
users = {
    'alice': hashlib.sha256('password123'.encode()).hexdigest(),
    'bob': hashlib.sha256('qwerty'.encode()).hexdigest(),
    'admin': hashlib.sha256('admin'.encode()).hexdigest(),
}

# Active sessions (token -> username)
sessions = {}

# For demonstration: store all generated tokens
all_tokens = []


@app.route('/')
def index():
    """API Information"""
    return jsonify({
        'api': 'Vulnerable Session Management System',
        'warning': 'INTENTIONALLY INSECURE - Educational Use Only',
        'endpoints': {
            'POST /login': 'Authenticate user (returns session token)',
            'GET /protected': 'Access protected resource (requires token)',
            'GET /reset-password': 'Request password reset token',
            'GET /tokens': 'Get all generated tokens (for attack demo)',
            'GET /server-info': 'Get server information',
        },
        'vulnerability': 'Predictable RNG allows session hijacking'
    })


@app.route('/server-info', methods=['GET'])
def server_info():
    """
    VULNERABILITY: Leaking server start time helps attacker guess seed!
    """
    return jsonify({
        'server_start_time': server_start_time,
        'server_start_readable': datetime.fromtimestamp(server_start_time).isoformat(),
        'current_time': int(time.time()),
        'rng_type': 'Linear Congruential Generator (LCG)',
        'warning': 'This information helps attackers recover RNG state!'
    })


@app.route('/login', methods=['POST'])
def login():
    """
    User login endpoint
    Returns a session token generated with weak RNG
    """
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Missing credentials'}), 400

    # Check credentials
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    if username not in users or users[username] != password_hash:
        return jsonify({'error': 'Invalid credentials'}), 401

    # Generate session token using WEAK RNG
    token = rng.generate_token(32)  # 32-character hex token

    # Store session
    sessions[token] = {
        'username': username,
        'created_at': time.time(),
        'token': token
    }

    # Log token for attack demonstration
    all_tokens.append({
        'token': token,
        'username': username,
        'timestamp': time.time(),
        'rng_state_after': rng.get_state()
    })

    return jsonify({
        'success': True,
        'token': token,
        'username': username,
        'message': f'Welcome {username}! Your session token is generated with weak RNG.'
    })


@app.route('/protected', methods=['GET'])
def protected():
    """
    Protected endpoint requiring valid session token
    """
    token = request.headers.get('X-Session-Token')

    if not token:
        return jsonify({'error': 'No session token provided'}), 401

    if token not in sessions:
        return jsonify({'error': 'Invalid or expired token'}), 401

    session_data = sessions[token]
    return jsonify({
        'message': f'Hello {session_data["username"]}!',
        'data': 'This is protected information.',
        'session_created': session_data['created_at']
    })


@app.route('/reset-password', methods=['POST'])
def reset_password():
    """
    Password reset endpoint
    Generates a reset token with weak RNG
    """
    data = request.json
    username = data.get('username')

    if not username or username not in users:
        return jsonify({'error': 'User not found'}), 404

    # Generate password reset token (VULNERABLE!)
    reset_token = rng.generate_token(32)

    # Log token
    all_tokens.append({
        'token': reset_token,
        'username': username,
        'type': 'password_reset',
        'timestamp': time.time(),
        'rng_state_after': rng.get_state()
    })

    return jsonify({
        'success': True,
        'reset_token': reset_token,
        'message': f'Password reset token for {username}',
        'warning': 'In production, this would be sent via email'
    })


@app.route('/tokens', methods=['GET'])
def get_tokens():
    """
    DEBUG ENDPOINT: Returns all generated tokens
    This simulates an attacker observing tokens through various means:
    - Network sniffing
    - Log files
    - Database leaks
    - Multiple account creation
    """
    limit = request.args.get('limit', type=int, default=10)

    return jsonify({
        'total_tokens': len(all_tokens),
        'tokens': all_tokens[-limit:],  # Return last N tokens
        'note': 'An attacker can collect these by creating accounts or observing traffic'
    })


@app.route('/verify-prediction', methods=['POST'])
def verify_prediction():
    """
    Endpoint to verify if a predicted token is correct
    This simulates an attacker testing their predictions
    """
    data = request.json
    predicted_token = data.get('predicted_token')

    # Generate the actual next token
    actual_token = rng.generate_token(32)

    # Log it
    all_tokens.append({
        'token': actual_token,
        'type': 'verification',
        'timestamp': time.time()
    })

    is_correct = (predicted_token == actual_token)

    return jsonify({
        'predicted': predicted_token,
        'actual': actual_token,
        'match': is_correct,
        'message': 'PREDICTION SUCCESS!' if is_correct else 'Prediction failed'
    })


@app.route('/create-test-user', methods=['POST'])
def create_test_user():
    """
    Helper endpoint to create test accounts
    This simulates an attacker creating multiple accounts to collect tokens
    """
    data = request.json
    username = data.get('username')
    password = data.get('password', 'password123')

    if not username:
        return jsonify({'error': 'Username required'}), 400

    if username in users:
        return jsonify({'error': 'User already exists'}), 400

    # Create user
    users[username] = hashlib.sha256(password.encode()).hexdigest()

    # Generate session token
    token = rng.generate_token(32)
    sessions[token] = {
        'username': username,
        'created_at': time.time(),
        'token': token
    }

    all_tokens.append({
        'token': token,
        'username': username,
        'timestamp': time.time(),
        'rng_state_after': rng.get_state()
    })

    return jsonify({
        'success': True,
        'username': username,
        'token': token,
        'message': 'Test user created with weak RNG token'
    })


@app.route('/stats', methods=['GET'])
def stats():
    """System statistics"""
    return jsonify({
        'total_users': len(users),
        'active_sessions': len(sessions),
        'tokens_generated': len(all_tokens),
        'server_uptime_seconds': int(time.time() - server_start_time),
        'rng_current_state': rng.get_state()
    })


if __name__ == '__main__':
    print("=" * 70)
    print(" VULNERABLE RISK CONTROL BACKEND")
    print("=" * 70)
    print(f"[!] Server started at: {datetime.fromtimestamp(server_start_time).isoformat()}")
    print(f"[!] RNG seeded with: {server_start_time}")
    print(f"[!] WARNING: This system uses WEAK RNG - For education only!")
    print("=" * 70)
    print("\n[+] Test Credentials:")
    print("    alice / password123")
    print("    bob / qwerty")
    print("    admin / admin")
    print("\n[+] API running on http://127.0.0.1:5000")
    print("=" * 70)

    app.run(debug=True, host='0.0.0.0', port=5000)
