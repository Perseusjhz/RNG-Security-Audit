"""
Secure Risk Control Backend
Uses Cryptographically Secure Pseudo-Random Number Generator (CSPRNG)

Key Security Improvements:
1. Uses secrets module (Python's CSPRNG)
2. Sufficient entropy (256-bit tokens)
3. No predictable seeding
4. Token expiration
5. Rate limiting
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import secrets
import hashlib
import time
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # Secure random key
CORS(app)

# Simulated user database
users = {
    'alice': hashlib.sha256('password123'.encode()).hexdigest(),
    'bob': hashlib.sha256('qwerty'.encode()).hexdigest(),
    'admin': hashlib.sha256('admin'.encode()).hexdigest(),
}

# Active sessions with expiration
sessions = {}

# For demonstration: track tokens (but they're unpredictable now)
all_tokens = []

# Rate limiting
rate_limits = {}
RATE_LIMIT_WINDOW = 60  # seconds
MAX_REQUESTS = 10


def generate_secure_token(length=32):
    """
    Generate cryptographically secure token

    Uses Python's secrets module which:
    - Uses OS-provided CSPRNG (/dev/urandom on Unix, CryptGenRandom on Windows)
    - Has sufficient entropy (not predictable)
    - Cannot be reverse-engineered from outputs
    """
    # secrets.token_hex() generates a random hex string
    # Each byte has 8 bits of entropy
    return secrets.token_hex(length)


def check_rate_limit(identifier):
    """Simple rate limiting"""
    now = time.time()

    if identifier not in rate_limits:
        rate_limits[identifier] = []

    # Remove old requests
    rate_limits[identifier] = [
        t for t in rate_limits[identifier]
        if now - t < RATE_LIMIT_WINDOW
    ]

    # Check limit
    if len(rate_limits[identifier]) >= MAX_REQUESTS:
        return False

    # Add current request
    rate_limits[identifier].append(now)
    return True


def clean_expired_sessions():
    """Remove expired sessions"""
    now = time.time()
    expired = [
        token for token, data in sessions.items()
        if now - data['created_at'] > 3600  # 1 hour expiration
    ]

    for token in expired:
        del sessions[token]

    return len(expired)


@app.route('/')
def index():
    """API Information"""
    return jsonify({
        'api': 'Secure Session Management System',
        'security': 'Uses Cryptographically Secure PRNG (CSPRNG)',
        'endpoints': {
            'POST /login': 'Authenticate user (returns secure session token)',
            'GET /protected': 'Access protected resource (requires token)',
            'POST /reset-password': 'Request password reset token',
            'GET /tokens': 'Get token metadata (no actual tokens exposed)',
            'GET /security-info': 'Get security implementation details',
        },
        'protection': 'Tokens are unpredictable and cannot be forecasted'
    })


@app.route('/security-info', methods=['GET'])
def security_info():
    """Information about security implementation"""
    return jsonify({
        'rng_type': 'Cryptographically Secure PRNG (secrets module)',
        'entropy_source': 'Operating System (/dev/urandom or CryptGenRandom)',
        'token_length': '256 bits (64 hex characters)',
        'predictability': 'Computationally infeasible (2^256 possibilities)',
        'token_expiration': '1 hour',
        'rate_limiting': f'{MAX_REQUESTS} requests per {RATE_LIMIT_WINDOW} seconds',
        'security_features': [
            'CSPRNG (not predictable LCG)',
            'Sufficient entropy (256 bits)',
            'Token expiration',
            'Rate limiting',
            'No time-based seeding',
            'Secure session storage'
        ]
    })


@app.route('/login', methods=['POST'])
def login():
    """User login with secure token generation"""
    data = request.json
    username = data.get('username')
    password = data.get('password')

    # Rate limiting
    if not check_rate_limit(request.remote_addr):
        return jsonify({'error': 'Rate limit exceeded'}), 429

    if not username or not password:
        return jsonify({'error': 'Missing credentials'}), 400

    # Check credentials
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    if username not in users or users[username] != password_hash:
        return jsonify({'error': 'Invalid credentials'}), 401

    # Generate SECURE session token
    token = generate_secure_token(32)  # 64-character hex = 256 bits

    # Clean expired sessions
    clean_expired_sessions()

    # Store session
    sessions[token] = {
        'username': username,
        'created_at': time.time(),
        'expires_at': time.time() + 3600,  # 1 hour
        'ip': request.remote_addr
    }

    # Log metadata only (not the actual token)
    all_tokens.append({
        'username': username,
        'created_at': time.time(),
        'token_length': len(token),
        'entropy_bits': len(token) * 4,  # hex chars -> bits
        # NOTE: We don't store the actual token for security
    })

    return jsonify({
        'success': True,
        'token': token,
        'username': username,
        'expires_in': 3600,
        'message': f'Welcome {username}! Your session is secured with CSPRNG.'
    })


@app.route('/protected', methods=['GET'])
def protected():
    """Protected endpoint requiring valid session token"""
    token = request.headers.get('X-Session-Token')

    if not token:
        return jsonify({'error': 'No session token provided'}), 401

    if token not in sessions:
        return jsonify({'error': 'Invalid or expired token'}), 401

    session_data = sessions[token]

    # Check expiration
    if time.time() > session_data['expires_at']:
        del sessions[token]
        return jsonify({'error': 'Session expired'}), 401

    return jsonify({
        'message': f'Hello {session_data["username"]}!',
        'data': 'This is protected information.',
        'session_expires_in': int(session_data['expires_at'] - time.time())
    })


@app.route('/reset-password', methods=['POST'])
def reset_password():
    """Password reset with secure token"""
    data = request.json
    username = data.get('username')

    # Rate limiting
    if not check_rate_limit(f"reset_{request.remote_addr}"):
        return jsonify({'error': 'Too many reset requests'}), 429

    if not username or username not in users:
        # Don't reveal if user exists (security best practice)
        return jsonify({
            'success': True,
            'message': 'If the user exists, a reset email will be sent'
        })

    # Generate SECURE password reset token
    reset_token = generate_secure_token(32)

    # Log metadata
    all_tokens.append({
        'username': username,
        'type': 'password_reset',
        'created_at': time.time(),
        'token_length': len(reset_token)
    })

    return jsonify({
        'success': True,
        'reset_token': reset_token,
        'message': f'Secure password reset token generated',
        'expires_in': 900,  # 15 minutes
        'note': 'In production, this would be sent via email only'
    })


@app.route('/tokens', methods=['GET'])
def get_tokens():
    """
    Return token metadata (NOT actual tokens)
    This is safe because we only expose non-sensitive statistics
    """
    return jsonify({
        'total_tokens_generated': len(all_tokens),
        'active_sessions': len(sessions),
        'note': 'Actual tokens are not exposed for security',
        'recent_metadata': all_tokens[-5:]  # Last 5 metadata entries
    })


@app.route('/verify-prediction', methods=['POST'])
def verify_prediction():
    """
    Endpoint to test prediction attempts
    With CSPRNG, predictions should always fail
    """
    data = request.json
    predicted_token = data.get('predicted_token')

    # Generate actual next token
    actual_token = generate_secure_token(32)

    # They will NEVER match (unless by astronomical luck: 1 in 2^256)
    is_correct = (predicted_token == actual_token)

    return jsonify({
        'predicted': predicted_token,
        'match': is_correct,
        'message': 'Prediction failed (as expected with CSPRNG)' if not is_correct else 'IMPOSSIBLE MATCH!',
        'note': 'With CSPRNG, prediction success probability is 1 in 2^256'
    })


@app.route('/create-test-user', methods=['POST'])
def create_test_user():
    """Create test user with secure token"""
    data = request.json
    username = data.get('username')
    password = data.get('password', 'password123')

    if not username:
        return jsonify({'error': 'Username required'}), 400

    if username in users:
        return jsonify({'error': 'User already exists'}), 400

    # Create user
    users[username] = hashlib.sha256(password.encode()).hexdigest()

    # Generate SECURE session token
    token = generate_secure_token(32)

    sessions[token] = {
        'username': username,
        'created_at': time.time(),
        'expires_at': time.time() + 3600,
        'ip': request.remote_addr
    }

    all_tokens.append({
        'username': username,
        'created_at': time.time(),
        'token_length': len(token)
    })

    return jsonify({
        'success': True,
        'username': username,
        'token': token,
        'message': 'Test user created with cryptographically secure token'
    })


@app.route('/stats', methods=['GET'])
def stats():
    """System statistics (safe to expose)"""
    return jsonify({
        'total_users': len(users),
        'active_sessions': len(sessions),
        'tokens_generated': len(all_tokens),
        'security_level': 'CSPRNG (Cryptographically Secure)',
        'entropy_per_token': '256 bits'
    })


if __name__ == '__main__':
    print("=" * 70)
    print(" SECURE RISK CONTROL BACKEND (CSPRNG)")
    print("=" * 70)
    print(f"[+] Server started at: {datetime.now().isoformat()}")
    print(f"[+] Using Python secrets module (CSPRNG)")
    print(f"[+] Token entropy: 256 bits")
    print(f"[+] Security features enabled:")
    print("    ✓ Cryptographically secure RNG")
    print("    ✓ Token expiration (1 hour)")
    print("    ✓ Rate limiting")
    print("    ✓ Session cleanup")
    print("=" * 70)
    print("\n[+] Test Credentials:")
    print("    alice / password123")
    print("    bob / qwerty")
    print("    admin / admin")
    print("\n[+] API running on http://127.0.0.1:5001")
    print("=" * 70)
    print("\n[!] Attack tools should FAIL against this implementation")
    print("=" * 70)

    app.run(debug=True, host='0.0.0.0', port=5001)  # Different port
