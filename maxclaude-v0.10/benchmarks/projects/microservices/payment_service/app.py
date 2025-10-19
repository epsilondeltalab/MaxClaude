"""Payment Service - Handles payment processing."""
import time
from flask import Flask, jsonify, request


app = Flask(__name__)

# In-memory payment records
payments_db = {}
payment_id_counter = 1


@app.route('/health', methods=['GET'])
def health():
    """Health check."""
    return jsonify({'service': 'payment', 'status': 'healthy'}), 200


@app.route('/payments', methods=['GET'])
def get_payments():
    """Get all payments."""
    return jsonify({'payments': list(payments_db.values())}), 200


@app.route('/payments', methods=['POST'])
def process_payment():
    """
    Process a payment.

    BUG: No idempotency check - can process same order multiple times.
    """
    global payment_id_counter

    data = request.get_json()
    order_id = data.get('order_id')
    amount = data.get('amount')

    # BUG: No check if payment already processed for this order_id
    # This allows duplicate payments for same order

    payment_id = payment_id_counter
    payment_id_counter += 1

    payment = {
        'id': payment_id,
        'order_id': order_id,
        'amount': amount,
        'status': 'processing'
    }

    payments_db[payment_id] = payment

    # Simulate payment gateway delay
    time.sleep(0.1)

    payment['status'] = 'completed'
    payment['timestamp'] = time.time()

    return jsonify(payment), 201


@app.route('/payments/order/<int:order_id>', methods=['GET'])
def get_payments_for_order(order_id):
    """Get all payments for a specific order."""
    order_payments = [p for p in payments_db.values() if p['order_id'] == order_id]
    return jsonify({'payments': order_payments}), 200


if __name__ == '__main__':
    app.run(debug=True, port=5002)
