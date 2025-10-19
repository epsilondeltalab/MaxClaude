# REST API Project

Flask REST API for benchmarking scenarios S5, S8, S14.

## Setup

```bash
pip install -r requirements.txt
```

## Run API

```bash
python app.py
```

Server runs on `http://localhost:5000`

## Run Tests

```bash
pytest tests/ -v
```

## Endpoints

- `GET /health` - Health check
- `GET /users` - List all users
- `GET /users/<id>` - Get specific user
- `POST /users` - Create new user
- `PUT /users/<id>` - Update user
- `DELETE /users/<id>` - Delete user

## Intentional Issues

- Missing validation in `create_user()` (for S7 error handling scenario)
- Missing `status` field in API responses (for S8 API update scenario)
- No authentication (for S5 JWT authentication scenario)
- Undocumented (for S14 documentation scenario)
