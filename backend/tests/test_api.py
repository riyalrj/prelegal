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


def _signup(client, name="Alice", email="alice@example.com", password="password123"):
    return client.post(
        "/api/auth/signup",
        json={"name": name, "email": email, "password": password},
    )


def _login(client, email="alice@example.com", password="password123"):
    return client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )


def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_signup_creates_user(client):
    resp = _signup(client)
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Alice"
    assert data["email"] == "alice@example.com"
    assert "id" in data
    assert "password" not in data
    assert "password_hash" not in data


def test_signup_sets_httponly_cookie(client):
    resp = _signup(client)
    assert resp.status_code == 201
    cookie = resp.cookies.get("prelegal_session")
    assert cookie is not None
    set_cookie_header = resp.headers.get("set-cookie", "")
    assert "httponly" in set_cookie_header.lower()


def test_signup_duplicate_email_409(client):
    _signup(client)
    resp = _signup(client, name="Alice2")
    assert resp.status_code == 409
    assert "already registered" in resp.json()["detail"]


def test_signup_case_insensitive_email(client):
    _signup(client, email="alice@example.com")
    resp = _signup(client, email="ALICE@example.com")
    assert resp.status_code == 409


def test_signup_blank_name_422(client):
    resp = _signup(client, name="   ")
    assert resp.status_code == 422


def test_signup_bad_email_422(client):
    resp = _signup(client, email="not-an-email")
    assert resp.status_code == 422


def test_signup_short_password_422(client):
    resp = _signup(client, password="short")
    assert resp.status_code == 422


def test_login_success(client):
    _signup(client)
    resp = _login(client)
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Alice"
    assert data["email"] == "alice@example.com"


def test_login_wrong_password_401(client):
    _signup(client)
    resp = _login(client, password="wrong-password")
    assert resp.status_code == 401
    assert "Invalid email or password" in resp.json()["detail"]


def test_login_unknown_email_401(client):
    resp = _login(client, email="nobody@example.com", password="password123")
    assert resp.status_code == 401
    assert "Invalid email or password" in resp.json()["detail"]


def test_login_same_error_for_bad_email_and_password(client):
    _signup(client)
    r1 = _login(client, email="nobody@example.com", password="password123")
    r2 = _login(client, password="wrong-password")
    assert r1.json()["detail"] == r2.json()["detail"]


def test_me_with_session(client):
    _signup(client)
    resp = client.get("/api/auth/me")
    assert resp.status_code == 200
    assert resp.json()["email"] == "alice@example.com"


def test_me_without_session_401(client):
    resp = client.get("/api/auth/me")
    assert resp.status_code == 401


def test_logout_clears_session(client):
    _signup(client)
    assert client.get("/api/auth/me").status_code == 200
    client.post("/api/auth/logout")
    assert client.get("/api/auth/me").status_code == 401


def test_logout_idempotent(client):
    resp = client.post("/api/auth/logout")
    assert resp.status_code == 204


def test_password_not_stored_plaintext(client):
    _signup(client, password="my-secret-pass")
    from app.database import get_user_by_email
    user = get_user_by_email("alice@example.com")
    assert user is not None
    assert "my-secret-pass" not in user["password_hash"]


def test_reinit_wipes_data(client):
    _signup(client)
    init_db()
    assert client.get("/api/auth/me").status_code == 401
    resp = _signup(client)
    assert resp.json()["id"] == 1
