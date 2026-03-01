def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "healthy"


def test_app_is_testing(app):
    assert app.config["TESTING"] is True


def test_404_returns_json(client):
    resp = client.get("/nonexistent")
    assert resp.status_code == 404
