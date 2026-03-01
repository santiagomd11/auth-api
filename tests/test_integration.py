def test_full_registration_login_profile_flow(client, db):
    resp = client.post("/auth/register", json={
        "username": "flowuser",
        "email": "flow@example.com",
        "password": "password123",
    })
    assert resp.status_code == 201

    resp = client.post("/auth/login", json={
        "username": "flowuser",
        "password": "password123",
    })
    assert resp.status_code == 200
    tokens = resp.get_json()

    resp = client.get("/api/profile", headers={
        "Authorization": f"Bearer {tokens['access_token']}",
    })
    assert resp.status_code == 200
    assert resp.get_json()["username"] == "flowuser"
    assert resp.get_json()["role"] == "user"


def test_full_admin_flow(client, db):
    from app.models import User

    admin = User(username="admin", email="admin@example.com", role="admin")
    admin.set_password("adminpass123")
    db.session.add(admin)
    db.session.commit()

    resp = client.post("/auth/login", json={
        "username": "admin",
        "password": "adminpass123",
    })
    admin_tokens = resp.get_json()

    client.post("/auth/register", json={
        "username": "newuser",
        "email": "new@example.com",
        "password": "password123",
    })

    headers = {"Authorization": f"Bearer {admin_tokens['access_token']}"}

    resp = client.get("/api/admin/users", headers=headers)
    assert resp.status_code == 200
    assert len(resp.get_json()["users"]) == 2

    resp = client.put("/api/admin/users/2/role", headers=headers, json={"role": "admin"})
    assert resp.status_code == 200
    assert resp.get_json()["user"]["role"] == "admin"


def test_limiter_not_active_in_tests(app):
    assert app.config["TESTING"] is True
