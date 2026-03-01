import jwt
from datetime import datetime, timedelta, timezone


def _make_token(app, role="user", user_id=1, username="testuser"):
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "sub": user_id,
            "username": username,
            "role": role,
            "type": "access",
            "iat": now,
            "exp": now + timedelta(hours=1),
        },
        app.config["SECRET_KEY"],
        algorithm="HS256",
    )


def test_admin_can_access_admin_route(client, db, app):
    token = _make_token(app, role="admin")
    resp = client.get("/api/admin/dashboard", headers={
        "Authorization": f"Bearer {token}",
    })
    assert resp.status_code == 200


def test_user_cannot_access_admin_route(client, db, app):
    token = _make_token(app, role="user")
    resp = client.get("/api/admin/dashboard", headers={
        "Authorization": f"Bearer {token}",
    })
    assert resp.status_code == 403


def test_unauthenticated_cannot_access_admin_route(client, db):
    resp = client.get("/api/admin/dashboard")
    assert resp.status_code == 401


def test_user_can_access_own_profile(client, db, app):
    token = _make_token(app, role="user")
    resp = client.get("/api/profile", headers={
        "Authorization": f"Bearer {token}",
    })
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["role"] == "user"
