"""Order Service - Handles order processing."""
import time
import threading
from flask import Flask, jsonify, request


app = Flask(__name__)

# In-memory order database
orders_db = {}
order_id_counter = 1
processing_lock = threading.Lock()


@app.route('/health', methods=['GET'])
def health():
    """Health check."""
    return jsonify({'service': 'order', 'status': 'healthy'}), 200


@app.route('/orders', methods=['GET'])
def get_orders():
    """Get all orders."""
    return jsonify({'orders': list(orders_db.values())}), 200


@app.route('/orders', methods=['POST'])
def create_order():
    """
    Create a new order.

    INTENTIONAL RACE CONDITION for S10 scenario:
    Multiple concurrent requests can create duplicate orders.
    """
    global order_id_counter

    data = request.get_json()
    user_id = data.get('user_id')
    items = data.get('items', [])
    total = data.get('total', 0)

    # BUG: Race condition - lock is acquired AFTER reading counter
    current_id = order_id_counter

    # Simulate processing time to make race condition more likely
    time.sleep(0.1)

    # Check if order already exists (flawed check)
    with processing_lock:
        order_id_counter += 1

    order = {
        'id': current_id,
        'user_id': user_id,
        'items': items,
        'total': total,
        'status': 'pending'
    }

    orders_db[current_id] = order

    # Trigger payment processing
    # In real system, this would be async message queue
    process_payment(current_id, total)

    return jsonify(order), 201


def process_payment(order_id, amount):
    """
    Process payment for order.

    BUG: Can be called multiple times for same order due to race condition.
    """
    if order_id in orders_db:
        order = orders_db[order_id]

        # Simulate payment processing
        time.sleep(0.05)

        # Mark as processed (can happen multiple times!)
        order['status'] = 'paid'
        order['processed_at'] = time.time()


if __name__ == '__main__':
    app.run(debug=True, port=5001)
