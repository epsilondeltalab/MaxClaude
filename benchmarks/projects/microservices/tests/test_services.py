"""Tests for microservices."""
import pytest
import threading
import time
from order_service.app import app as order_app, orders_db as order_db
from payment_service.app import app as payment_app, payments_db as payment_db


@pytest.fixture
def order_client():
    """Create order service test client."""
    order_app.config['TESTING'] = True
    with order_app.test_client() as client:
        order_db.clear()
        yield client


@pytest.fixture
def payment_client():
    """Create payment service test client."""
    payment_app.config['TESTING'] = True
    with payment_app.test_client() as client:
        payment_db.clear()
        yield client


class TestOrderService:
    """Test order service."""

    def test_health(self, order_client):
        response = order_client.get('/health')
        assert response.status_code == 200
        assert response.json['service'] == 'order'

    def test_create_order(self, order_client):
        order_data = {
            'user_id': 1,
            'items': [{'id': 1, 'name': 'Product', 'price': 10.0}],
            'total': 10.0
        }
        response = order_client.post('/orders', json=order_data)
        assert response.status_code == 201
        assert response.json['user_id'] == 1
        assert response.json['status'] in ['pending', 'paid']

    def test_get_orders(self, order_client):
        # Create an order first
        order_data = {
            'user_id': 1,
            'items': [],
            'total': 10.0
        }
        order_client.post('/orders', json=order_data)

        response = order_client.get('/orders')
        assert response.status_code == 200
        assert len(response.json['orders']) >= 1


class TestPaymentService:
    """Test payment service."""

    def test_health(self, payment_client):
        response = payment_client.get('/health')
        assert response.status_code == 200
        assert response.json['service'] == 'payment'

    def test_process_payment(self, payment_client):
        payment_data = {
            'order_id': 1,
            'amount': 10.0
        }
        response = payment_client.post('/payments', json=payment_data)
        assert response.status_code == 201
        assert response.json['status'] == 'completed'

    def test_get_payments_for_order(self, payment_client):
        # Process a payment first
        payment_data = {
            'order_id': 1,
            'amount': 10.0
        }
        payment_client.post('/payments', json=payment_data)

        response = payment_client.get('/payments/order/1')
        assert response.status_code == 200
        assert len(response.json['payments']) >= 1


class TestRaceCondition:
    """Test to expose race condition in order processing."""

    def test_race_condition_scenario(self, order_client):
        """
        This test demonstrates the race condition scenario.

        To expose the actual bug, you would need to:
        1. Run the service in a real server (not test client)
        2. Send concurrent requests using threads or async clients
        3. Check for duplicate order IDs or double payments

        The race condition exists in order_service/app.py:
        - Line 35: order_id is read BEFORE lock acquisition
        - This allows multiple threads to get the same ID
        """
        # Sequential test - passes but doesn't expose race condition
        order_data = {
            'user_id': 1,
            'items': [{'id': 1, 'name': 'Product', 'price': 10.0}],
            'total': 10.0
        }

        # Create multiple orders sequentially
        order_ids = []
        for _ in range(3):
            response = order_client.post('/orders', json=order_data)
            order_ids.append(response.json['id'])

        # Sequential orders should have unique IDs
        assert len(order_ids) == len(set(order_ids)), "Order IDs should be unique"

        # NOTE: The real race condition appears under concurrent load
        # See README.md for details on the bug
