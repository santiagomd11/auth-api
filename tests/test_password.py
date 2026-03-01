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


def _auth_header(tokens):
    return {"Authorization": f"Bearer {tokens['access_token']}"}


def test_change_password_success(client, db):
    tokens = _register_and_login(client)
    resp = client.post("/auth/change-password", headers=_auth_header(tokens), json={
        "current_password": "password123",
        "new_password": "newpassword456",
    })
    assert resp.status_code == 200

    resp = client.post("/auth/login", json={
        "username": "testuser",
        "password": "newpassword456",
    })
    assert resp.status_code == 200


def test_change_password_wrong_current(client, db):
    tokens = _register_and_login(client)
    resp = client.post("/auth/change-password", headers=_auth_header(tokens), json={
        "current_password": "wrongpassword",
        "new_password": "newpassword456",
    })
    assert resp.status_code == 401


def test_change_password_too_short(client, db):
    tokens = _register_and_login(client)
    resp = client.post("/auth/change-password", headers=_auth_header(tokens), json={
        "current_password": "password123",
        "new_password": "short",
    })
    assert resp.status_code == 400


def test_change_password_requires_auth(client, db):
    resp = client.post("/auth/change-password", json={
        "current_password": "password123",
        "new_password": "newpassword456",
    })
    assert resp.status_code == 401
