# Benchmark Test Projects Summary

Created: 2025-01-18

## Overview

Three minimal test projects for MaxClaude benchmark scenarios. All projects are functional with passing tests and intentional bugs/gaps for specific scenarios.

---

## Project 1: simple-python

**Location**: `C:\Users\wuser\MaxClaude-v0.09\benchmarks\projects\simple-python\`

**Purpose**: Basic Python project for simple and medium scenarios

**Used by scenarios**: S1, S2, S3, S4, S13

### Files
- `calculator.py` - Calculator module with basic operations
- `tests/test_calculator.py` - Existing tests (12 tests, all passing)
- `requirements.txt` - pytest, pytest-cov

### Intentional Issues
1. **S1 - Add Function**: Missing `fibonacci(n)` function
2. **S2 - Fix Bug**: `paginate()` has off-by-one error (line 37)
3. **S3 - Add Logging**: No logging present in any functions
4. **S4 - Refactor**: `process_data()` has complex nested conditionals (lines 42-56)
5. **S13 - Write Tests**: No tests for `paginate()` or `process_data()`

### Test Results
```
12 passed in 0.17s
```

---

## Project 2: rest-api

**Location**: `C:\Users\wuser\MaxClaude-v0.09\benchmarks\projects\rest-api\`

**Purpose**: Flask REST API for medium/complex scenarios

**Used by scenarios**: S5, S8, S14

### Files
- `app.py` - Flask application with CRUD endpoints
- `models.py` - User model and in-memory database
- `tests/test_api.py` - API tests (9 tests, all passing)
- `requirements.txt` - flask, pytest, pytest-cov

### Endpoints
- `GET /health` - Health check
- `GET /users` - List all users
- `GET /users/<id>` - Get specific user
- `POST /users` - Create new user
- `PUT /users/<id>` - Update user
- `DELETE /users/<id>` - Delete user

### Intentional Issues
1. **S5 - JWT Authentication**: No authentication/authorization present
2. **S7 - Error Handling**: `create_user()` missing validation (line 30-31)
3. **S8 - API Update**: Missing `status` field in responses (need to add to model and endpoints)
4. **S14 - Documentation**: No API documentation

### Test Results
```
9 passed in 0.36s
```

---

## Project 3: microservices

**Location**: `C:\Users\wuser\MaxClaude-v0.09\benchmarks\projects\microservices\`

**Purpose**: Microservices architecture for complex debugging scenarios

**Used by scenarios**: S10, S12, S16

### Structure
```
microservices/
├── order_service/
│   └── app.py          # Order processing service (port 5001)
├── payment_service/
│   └── app.py          # Payment processing service (port 5002)
├── tests/
│   └── test_services.py
├── requirements.txt
└── README.md
```

### Services

**Order Service** (port 5001):
- `GET /health` - Health check
- `GET /orders` - List orders
- `POST /orders` - Create order (has race condition bug)

**Payment Service** (port 5002):
- `GET /health` - Health check
- `GET /payments` - List payments
- `POST /payments` - Process payment (missing idempotency)
- `GET /payments/order/<id>` - Get payments for order

### Intentional Issues

1. **S10 - Race Condition Bug**:
   - Location: `order_service/app.py` line 35
   - Issue: `order_id_counter` read BEFORE lock acquisition
   - Symptom: Concurrent requests can get duplicate order IDs
   - Fix required: Move lock before counter read

2. **S12 - Architecture Change**:
   - Current: Synchronous order → payment processing
   - Required: Async task queue (Celery/RabbitMQ)
   - Missing: Idempotency keys in payment service
   - Missing: Retry logic with deduplication

3. **S16 - Merge Conflicts**:
   - Can be simulated with concurrent changes to both services

### Test Results
```
7 passed in 1.18s
```

---

## Setup Instructions

### For all projects:

1. Navigate to project directory
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run tests:
   ```bash
   pytest tests/ -v
   ```

### For microservices - Running services:

**Terminal 1** (Order Service):
```bash
cd microservices
python order_service/app.py
```

**Terminal 2** (Payment Service):
```bash
cd microservices
python payment_service/app.py
```

---

## Quality Metrics Baseline

### simple-python
- Tests: 12 passing
- Coverage: Partial (basic operations covered, utility functions not)
- Complexity: Moderate (`process_data` is intentionally complex)

### rest-api
- Tests: 9 passing
- Coverage: Good (all CRUD operations)
- Missing: Authentication, validation, documentation

### microservices
- Tests: 7 passing
- Coverage: Basic (health checks and simple operations)
- Known bugs: Race condition, missing idempotency

---

## Verification Status

All three projects:
- Created successfully
- Dependencies installable via requirements.txt
- Tests run and pass
- Intentional bugs/gaps documented
- Ready for benchmark scenarios

**Created**: 2025-01-18
**Verified**: All tests passing on Python 3.13.5, pytest 8.3.5
