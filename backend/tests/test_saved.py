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


def _make_doc(doc_type="mutual-nda", values=None, messages=None):
    return {
        "documentType": doc_type,
        "values": {"party1_company": "Acme", "party2_company": "Globex"} if values is None else values,
        "messages": messages or [
            {"role": "assistant", "content": "What kind of agreement?"},
            {"role": "user", "content": "An NDA please"},
        ],
    }


def test_save_requires_auth(client):
    resp = client.post("/api/saved-documents", json=_make_doc())
    assert resp.status_code == 401


def test_list_requires_auth(client):
    resp = client.get("/api/saved-documents")
    assert resp.status_code == 401


def test_get_requires_auth(client):
    resp = client.get("/api/saved-documents/1")
    assert resp.status_code == 401


def test_save_and_get_roundtrip(client):
    _signup(client)
    doc = _make_doc()
    resp = client.post("/api/saved-documents", json=doc)
    assert resp.status_code == 201
    data = resp.json()
    assert data["documentType"] == "mutual-nda"
    assert data["values"]["party1_company"] == "Acme"
    assert len(data["messages"]) == 2
    assert "title" in data
    assert "Acme" in data["title"] and "Globex" in data["title"]

    resp2 = client.get(f"/api/saved-documents/{data['id']}")
    assert resp2.status_code == 200
    assert resp2.json()["values"] == data["values"]
    assert resp2.json()["messages"] == data["messages"]


def test_list_saved_documents(client):
    _signup(client)
    client.post("/api/saved-documents", json=_make_doc())
    client.post("/api/saved-documents", json=_make_doc(doc_type="cloud-service"))
    resp = client.get("/api/saved-documents")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    assert "values" not in data[0]
    assert "title" in data[0]


def test_update_document(client):
    _signup(client)
    resp = client.post("/api/saved-documents", json=_make_doc())
    doc_id = resp.json()["id"]

    updated = _make_doc(values={"party1_company": "NewCo", "party2_company": "Globex"})
    resp2 = client.put(f"/api/saved-documents/{doc_id}", json=updated)
    assert resp2.status_code == 200
    assert resp2.json()["values"]["party1_company"] == "NewCo"
    assert "NewCo" in resp2.json()["title"]


def test_update_nonexistent_404(client):
    _signup(client)
    resp = client.put("/api/saved-documents/999", json=_make_doc())
    assert resp.status_code == 404


def test_other_user_cannot_access(client):
    _signup(client, name="Alice", email="alice@example.com")
    resp = client.post("/api/saved-documents", json=_make_doc())
    doc_id = resp.json()["id"]
    client.post("/api/auth/logout")

    _signup(client, name="Bob", email="bob@example.com")
    assert client.get(f"/api/saved-documents/{doc_id}").status_code == 404
    assert client.put(f"/api/saved-documents/{doc_id}", json=_make_doc()).status_code == 404


def test_other_user_list_isolated(client):
    _signup(client, name="Alice", email="alice@example.com")
    client.post("/api/saved-documents", json=_make_doc())
    client.post("/api/auth/logout")

    _signup(client, name="Bob", email="bob@example.com")
    resp = client.get("/api/saved-documents")
    assert len(resp.json()) == 0


def test_unknown_type_422(client):
    _signup(client)
    resp = client.post("/api/saved-documents", json=_make_doc(doc_type="unknown-type"))
    assert resp.status_code == 422


def test_message_order_preserved(client):
    _signup(client)
    messages = [
        {"role": "assistant", "content": "First"},
        {"role": "user", "content": "Second"},
        {"role": "assistant", "content": "Third"},
    ]
    resp = client.post("/api/saved-documents", json=_make_doc(messages=messages))
    doc_id = resp.json()["id"]

    resp2 = client.get(f"/api/saved-documents/{doc_id}")
    stored = resp2.json()["messages"]
    assert [m["content"] for m in stored] == ["First", "Second", "Third"]


def test_missing_derived(client):
    _signup(client)
    resp = client.post("/api/saved-documents", json=_make_doc(values={}))
    data = resp.json()
    assert len(data["missing"]) > 0


def test_title_without_companies(client):
    _signup(client)
    resp = client.post("/api/saved-documents", json=_make_doc(values={}))
    assert resp.json()["title"] == "Mutual NDA"
