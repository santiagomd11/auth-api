def _register(client, username="testuser", email="test@example.com", password="password123"):
    return client.post("/auth/register", json={
        "username": username,
        "email": email,
        "password": password,
    })


def test_login_success(client, db):
    _register(client)
    resp = client.post("/auth/login", json={
        "username": "testuser",
        "password": "password123",
    })
    assert resp.status_code == 200
    data = resp.get_json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user"]["username"] == "testuser"


def test_login_wrong_password(client, db):
    _register(client)
    resp = client.post("/auth/login", json={
        "username": "testuser",
        "password": "wrongpassword",
    })
    assert resp.status_code == 401


def test_login_nonexistent_user(client, db):
    resp = client.post("/auth/login", json={
        "username": "ghost",
        "password": "whatever123",
    })
    assert resp.status_code == 401


def test_login_missing_fields(client, db):
    resp = client.post("/auth/login", json={"username": "testuser"})
    assert resp.status_code == 400


def test_login_deactivated_user(client, db):
    from app.models import User
    _register(client)
    user = User.query.filter_by(username="testuser").first()
    user.is_active = False
    db.session.commit()

    resp = client.post("/auth/login", json={
        "username": "testuser",
        "password": "password123",
    })
    assert resp.status_code == 403
