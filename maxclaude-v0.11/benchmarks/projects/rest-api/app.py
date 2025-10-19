"""Simple Flask REST API for benchmarking."""
from flask import Flask, jsonify, request
from models import User, users_db


app = Flask(__name__)


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'}), 200


@app.route('/users', methods=['GET'])
def get_users():
    """Get all users."""
    return jsonify({'users': list(users_db.values())}), 200


@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get a specific user."""
    user = users_db.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify(user), 200


@app.route('/users', methods=['POST'])
def create_user():
    """Create a new user."""
    data = request.get_json()

    # Missing validation (for S7 error handling scenario)
    name = data['name']
    email = data['email']

    user_id = max(users_db.keys()) + 1 if users_db else 1
    user = User(user_id, name, email)
    users_db[user_id] = user.to_dict()

    return jsonify(user.to_dict()), 201


@app.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Update a user."""
    if user_id not in users_db:
        return jsonify({'error': 'User not found'}), 404

    data = request.get_json()
    user = users_db[user_id]

    if 'name' in data:
        user['name'] = data['name']
    if 'email' in data:
        user['email'] = data['email']

    # Missing 'status' field (for S8 API update scenario)

    return jsonify(user), 200


@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user."""
    if user_id not in users_db:
        return jsonify({'error': 'User not found'}), 404

    del users_db[user_id]
    return '', 204


if __name__ == '__main__':
    app.run(debug=True, port=5000)
