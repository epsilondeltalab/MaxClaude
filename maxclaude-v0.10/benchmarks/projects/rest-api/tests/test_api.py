"""Tests for REST API."""
import pytest
from app import app, users_db


@pytest.fixture
def client():
    """Create test client."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        # Reset database before each test
        users_db.clear()
        users_db.update({
            1: {'id': 1, 'name': 'Alice Smith', 'email': 'alice@example.com'},
            2: {'id': 2, 'name': 'Bob Jones', 'email': 'bob@example.com'},
        })
        yield client


class TestHealthEndpoint:
    """Test health check."""

    def test_health(self, client):
        response = client.get('/health')
        assert response.status_code == 200
        assert response.json['status'] == 'healthy'


class TestUserEndpoints:
    """Test user CRUD operations."""

    def test_get_users(self, client):
        response = client.get('/users')
        assert response.status_code == 200
        assert len(response.json['users']) == 2

    def test_get_user_exists(self, client):
        response = client.get('/users/1')
        assert response.status_code == 200
        assert response.json['name'] == 'Alice Smith'

    def test_get_user_not_found(self, client):
        response = client.get('/users/999')
        assert response.status_code == 404

    def test_create_user(self, client):
        new_user = {
            'name': 'Charlie Brown',
            'email': 'charlie@example.com'
        }
        response = client.post('/users', json=new_user)
        assert response.status_code == 201
        assert response.json['name'] == 'Charlie Brown'
        assert 'id' in response.json

    def test_update_user(self, client):
        update_data = {'name': 'Alice Updated'}
        response = client.put('/users/1', json=update_data)
        assert response.status_code == 200
        assert response.json['name'] == 'Alice Updated'

    def test_update_user_not_found(self, client):
        response = client.put('/users/999', json={'name': 'Test'})
        assert response.status_code == 404

    def test_delete_user(self, client):
        response = client.delete('/users/1')
        assert response.status_code == 204

        # Verify deletion
        response = client.get('/users/1')
        assert response.status_code == 404

    def test_delete_user_not_found(self, client):
        response = client.delete('/users/999')
        assert response.status_code == 404
