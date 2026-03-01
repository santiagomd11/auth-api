import json


def test_register_success(client, db):
    resp = client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123",
    })
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["user"]["username"] == "testuser"
    assert data["user"]["role"] == "user"


def test_register_missing_fields(client, db):
    resp = client.post("/auth/register", json={
        "username": "ab",
        "email": "invalid",
        "password": "short",
    })
    assert resp.status_code == 400
    errors = resp.get_json()["error"]
    assert len(errors) == 3


def test_register_duplicate_username(client, db):
    payload = {
        "username": "alice",
        "email": "alice@example.com",
        "password": "password123",
    }
    client.post("/auth/register", json=payload)

    payload["email"] = "alice2@example.com"
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 409


def test_register_duplicate_email(client, db):
    payload = {
        "username": "bob",
        "email": "bob@example.com",
        "password": "password123",
    }
    client.post("/auth/register", json=payload)

    payload["username"] = "bob2"
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 409


def test_register_empty_body(client, db):
    resp = client.post("/auth/register", data="", content_type="application/json")
    assert resp.status_code == 400
