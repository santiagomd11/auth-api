import jwt
from datetime import datetime, timedelta, timezone
from app.models import User


def _admin_token(app):
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "sub": 1,
            "username": "admin",
            "role": "admin",
            "type": "access",
            "iat": now,
            "exp": now + timedelta(hours=1),
        },
        app.config["SECRET_KEY"],
        algorithm="HS256",
    )


def _seed_users(db):
    admin = User(username="admin", email="admin@example.com", role="admin")
    admin.set_password("adminpass123")
    user1 = User(username="alice", email="alice@example.com")
    user1.set_password("alicepass123")
    user2 = User(username="bob", email="bob@example.com")
    user2.set_password("bobpass123")
    db.session.add_all([admin, user1, user2])
    db.session.commit()


def test_list_users(client, db, app):
    _seed_users(db)
    token = _admin_token(app)
    resp = client.get("/api/admin/users", headers={
        "Authorization": f"Bearer {token}",
    })
    assert resp.status_code == 200
    users = resp.get_json()["users"]
    assert len(users) == 3


def test_get_single_user(client, db, app):
    _seed_users(db)
    token = _admin_token(app)
    resp = client.get("/api/admin/users/2", headers={
        "Authorization": f"Bearer {token}",
    })
    assert resp.status_code == 200
    assert resp.get_json()["user"]["username"] == "alice"


def test_get_nonexistent_user(client, db, app):
    _seed_users(db)
    token = _admin_token(app)
    resp = client.get("/api/admin/users/999", headers={
        "Authorization": f"Bearer {token}",
    })
    assert resp.status_code == 404


def test_update_user_role(client, db, app):
    _seed_users(db)
    token = _admin_token(app)
    resp = client.put("/api/admin/users/2/role", headers={
        "Authorization": f"Bearer {token}",
    }, json={"role": "admin"})
    assert resp.status_code == 200
    assert resp.get_json()["user"]["role"] == "admin"


def test_update_role_invalid_value(client, db, app):
    _seed_users(db)
    token = _admin_token(app)
    resp = client.put("/api/admin/users/2/role", headers={
        "Authorization": f"Bearer {token}",
    }, json={"role": "superadmin"})
    assert resp.status_code == 400


def test_update_role_user_not_found(client, db, app):
    _seed_users(db)
    token = _admin_token(app)
    resp = client.put("/api/admin/users/999/role", headers={
        "Authorization": f"Bearer {token}",
    }, json={"role": "admin"})
    assert resp.status_code == 404


def test_regular_user_cannot_list_users(client, db, app):
    _seed_users(db)
    now = datetime.now(timezone.utc)
    user_token = jwt.encode(
        {
            "sub": 2,
            "username": "alice",
            "role": "user",
            "type": "access",
            "iat": now,
            "exp": now + timedelta(hours=1),
        },
        app.config["SECRET_KEY"],
        algorithm="HS256",
    )
    resp = client.get("/api/admin/users", headers={
        "Authorization": f"Bearer {user_token}",
    })
    assert resp.status_code == 403
