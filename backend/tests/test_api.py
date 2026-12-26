import pytest
from fastapi.testclient import TestClient

import app.database as database
from app.database import init_db


@pytest.fixture(autouse=True)
def _fresh_db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    init_db()


@pytest.fixture()
def client():
    from app.main import app
    return TestClient(app, raise_server_exceptions=False)


def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_login_creates_user(client):
    resp = client.post("/api/auth/login", json={"name": "Alice", "email": "alice@example.com"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Alice"
    assert data["email"] == "alice@example.com"
    assert "id" in data


def test_login_same_email_returns_same_id(client):
    resp1 = client.post("/api/auth/login", json={"name": "Alice", "email": "alice@example.com"})
    resp2 = client.post("/api/auth/login", json={"name": "Alice Updated", "email": "ALICE@example.com"})
    assert resp1.json()["id"] == resp2.json()["id"]
    assert resp2.json()["name"] == "Alice Updated"


def test_login_blank_name_rejected(client):
    resp = client.post("/api/auth/login", json={"name": "   ", "email": "a@b.com"})
    assert resp.status_code == 422


def test_login_bad_email_rejected(client):
    resp = client.post("/api/auth/login", json={"name": "Bob", "email": "not-an-email"})
    assert resp.status_code == 422


def test_login_missing_fields(client):
    resp = client.post("/api/auth/login", json={})
    assert resp.status_code == 422


def test_reinit_wipes_data(client):
    client.post("/api/auth/login", json={"name": "Alice", "email": "alice@example.com"})
    init_db()
    resp = client.post("/api/auth/login", json={"name": "Alice", "email": "alice@example.com"})
    assert resp.json()["id"] == 1
