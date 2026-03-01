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


def test_refresh_returns_new_access_token(client, db):
    tokens = _register_and_login(client)
    resp = client.post("/auth/refresh", json={
        "refresh_token": tokens["refresh_token"],
    })
    assert resp.status_code == 200
    data = resp.get_json()
    assert "access_token" in data


def test_refreshed_token_works_for_protected_routes(client, db):
    tokens = _register_and_login(client)
    resp = client.post("/auth/refresh", json={
        "refresh_token": tokens["refresh_token"],
    })
    new_token = resp.get_json()["access_token"]

    resp = client.get("/api/profile", headers={
        "Authorization": f"Bearer {new_token}",
    })
    assert resp.status_code == 200
    assert resp.get_json()["username"] == "testuser"


def test_refresh_with_expired_token(client, db, app):
    expired_refresh = jwt.encode(
        {
            "sub": 1,
            "username": "testuser",
            "role": "user",
            "type": "refresh",
            "iat": datetime.now(timezone.utc) - timedelta(days=2),
            "exp": datetime.now(timezone.utc) - timedelta(days=1),
        },
        app.config["SECRET_KEY"],
        algorithm="HS256",
    )
    resp = client.post("/auth/refresh", json={
        "refresh_token": expired_refresh,
    })
    assert resp.status_code == 401


def test_refresh_with_invalid_token(client, db):
    resp = client.post("/auth/refresh", json={
        "refresh_token": "not.a.real.token",
    })
    assert resp.status_code == 401


def test_refresh_with_access_token_rejected(client, db):
    tokens = _register_and_login(client)
    resp = client.post("/auth/refresh", json={
        "refresh_token": tokens["access_token"],
    })
    assert resp.status_code == 401


def test_refresh_missing_token(client, db):
    resp = client.post("/auth/refresh", json={})
    assert resp.status_code == 400


def test_refresh_deactivated_user(client, db):
    from app.models import User
    tokens = _register_and_login(client)

    user = User.query.filter_by(username="testuser").first()
    user.is_active = False
    db.session.commit()

    resp = client.post("/auth/refresh", json={
        "refresh_token": tokens["refresh_token"],
    })
    assert resp.status_code == 401
