# Flask Auth API

A REST API for user authentication and role-based access control. Built with Flask, SQLAlchemy, and JWT tokens.

## What it does

- User registration and login
- JWT access and refresh tokens
- Role-based permissions (user/admin)
- Admin panel for managing users and roles
- Password changes
- Rate limiting on auth endpoints

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt
```

## Running

```bash
python run.py
```

The API starts on `http://localhost:5000`. Check `GET /health` to make sure it's up.

## Tests

```bash
pytest
```

There are 48 tests covering registration, login, tokens, roles, password changes, refresh flow, admin operations, and integration scenarios.

## Docker

Run the API:

```bash
docker compose up api
```

Run the tests:

```bash
docker compose up test
```

## API endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | /auth/register | No | Create a new user |
| POST | /auth/login | No | Log in and get tokens |
| POST | /auth/refresh | No | Refresh an access token |
| PUT | /auth/change-password | Yes | Change your password |
| GET | /api/profile | Yes | Get your profile |
| GET | /api/admin/dashboard | Admin | Admin dashboard |
| GET | /api/admin/users | Admin | List all users |
| GET | /api/admin/users/:id | Admin | Get a user by ID |
| PUT | /api/admin/users/:id/role | Admin | Change a user's role |
| GET | /health | No | Health check |

## Tech stack

- Python 3.11
- Flask 3.0
- SQLAlchemy (SQLite)
- PyJWT
- bcrypt
- flask-limiter
