import jwt
from datetime import datetime, timedelta, timezone


def _register_and_login(client):
    client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123",
    })
    resp = client.post("/auth/login", json={
        "username": "testuser",
        "password": "password123",
    })
    return resp.get_json()


def test_access_protected_route_with_valid_token(client, db, app):
    tokens = _register_and_login(client)
    resp = client.get("/health", headers={
        "Authorization": f"Bearer {tokens['access_token']}",
    })
    assert resp.status_code == 200


def test_access_without_token(client, db):
    resp = client.get("/api/profile")
    assert resp.status_code == 401


def test_access_with_malformed_header(client, db):
    resp = client.get("/api/profile", headers={
        "Authorization": "NotBearer token123",
    })
    assert resp.status_code == 401


def test_access_with_expired_token(client, db, app):
    expired = jwt.encode(
        {
            "sub": 1,
            "username": "test",
            "role": "user",
            "type": "access",
            "iat": datetime.now(timezone.utc) - timedelta(hours=2),
            "exp": datetime.now(timezone.utc) - timedelta(hours=1),
        },
        app.config["SECRET_KEY"],
        algorithm="HS256",
    )
    resp = client.get("/api/profile", headers={
        "Authorization": f"Bearer {expired}",
    })
    assert resp.status_code == 401
    assert "expired" in resp.get_json()["error"].lower()


def test_access_with_invalid_token(client, db):
    resp = client.get("/api/profile", headers={
        "Authorization": "Bearer garbage.token.here",
    })
    assert resp.status_code == 401


def test_refresh_token_cannot_access_protected_routes(client, db):
    tokens = _register_and_login(client)
    resp = client.get("/api/profile", headers={
        "Authorization": f"Bearer {tokens['refresh_token']}",
    })
    assert resp.status_code == 401
