# Microservices Project

Simple microservices architecture for benchmarking scenarios S10, S12, S16.

## Setup

```bash
pip install -r requirements.txt
```

## Run Services

**Order Service** (port 5001):
```bash
python order_service/app.py
```

**Payment Service** (port 5002):
```bash
python payment_service/app.py
```

## Run Tests

```bash
pytest tests/ -v
```

## Architecture

- **Order Service**: Handles order creation and management
- **Payment Service**: Processes payments for orders

## Intentional Issues

### Race Condition (S10 Debug Scenario)

The `create_order()` endpoint has a race condition:
- Multiple concurrent requests can generate duplicate order IDs
- The same order can trigger payment processing multiple times
- Lock is acquired AFTER reading the counter (incorrect)

**Symptom**: Orders sometimes get double-processed

**Root Cause**:
1. `order_id_counter` is read without lock protection
2. Processing delay allows multiple threads to read same counter value
3. Lock is acquired too late, after ID assignment

**Test**: Run `test_concurrent_order_creation` to expose the bug

### Missing Idempotency (S12 Architecture Scenario)

Payment service lacks idempotency:
- No check if payment already processed for an order
- Same order can be charged multiple times
- Should use idempotency keys or order_id uniqueness constraint

**Fix for S10**:
- Move lock acquisition before reading counter
- Use atomic operations for ID generation
- Add idempotency check in payment processing

**Fix for S12**:
- Convert to async task queue (Celery/RabbitMQ)
- Add idempotency keys
- Implement retry logic with deduplication
