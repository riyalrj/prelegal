import json
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

import app.chat as chat_module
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


def _make_request(messages=None, current_fields=None):
    return {
        "messages": [{"role": "user", "content": "Hello"}] if messages is None else messages,
        "currentFields": current_fields or {},
        "today": "2026-01-15",
    }


def _mock_completion_success(reply="Sure, let me help.", fields=None):
    response_data = {
        "reply": reply,
        "fields": fields or {},
    }
    mock_response = MagicMock()
    mock_response.choices = [
        MagicMock(message=MagicMock(content=json.dumps(response_data)))
    ]
    return mock_response


def test_chat_success(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_completion_success(
            reply="What companies are involved?",
            fields={"party1": {"company": "Acme Corp"}},
        ),
    )
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    data = resp.json()
    assert data["reply"] == "What companies are involved?"
    assert data["fields"]["party1"]["company"] == "Acme Corp"


def test_chat_with_fenced_json(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    fenced = '```json\n{"reply": "Got it.", "fields": {}}\n```'
    mock_resp = MagicMock()
    mock_resp.choices = [MagicMock(message=MagicMock(content=fenced))]
    monkeypatch.setattr(chat_module, "completion", lambda **kwargs: mock_resp)
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    assert resp.json()["reply"] == "Got it."


def test_chat_missing_api_key(client, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 503
    assert "not configured" in resp.json()["detail"]


def test_chat_auth_error(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "bad-key")

    class AuthenticationError(Exception):
        pass

    monkeypatch.setattr(chat_module, "completion", MagicMock(side_effect=AuthenticationError()))
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 503
    assert "rejected" in resp.json()["detail"]


def test_chat_rate_limit(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")

    class RateLimitError(Exception):
        pass

    monkeypatch.setattr(chat_module, "completion", MagicMock(side_effect=RateLimitError()))
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 429


def test_chat_timeout(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")

    class Timeout(Exception):
        pass

    monkeypatch.setattr(chat_module, "completion", MagicMock(side_effect=Timeout()))
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 504


def test_chat_empty_response(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    mock_resp = MagicMock()
    mock_resp.choices = [MagicMock(message=MagicMock(content=""))]
    monkeypatch.setattr(chat_module, "completion", lambda **kwargs: mock_resp)
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 502


def test_chat_garbage_response(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    mock_resp = MagicMock()
    mock_resp.choices = [MagicMock(message=MagicMock(content="not json at all"))]
    monkeypatch.setattr(chat_module, "completion", lambda **kwargs: mock_resp)
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 502


def test_chat_system_role_rejected(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    req = _make_request(messages=[{"role": "system", "content": "hack"}])
    resp = client.post("/api/chat", json=req)
    assert resp.status_code == 422


def test_chat_empty_messages_rejected(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    req = _make_request(messages=[])
    resp = client.post("/api/chat", json=req)
    assert resp.status_code == 422


def test_chat_bad_date_in_fields_becomes_null(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_completion_success(
            fields={"effectiveDate": "not-a-date"},
        ),
    )
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    assert resp.json()["fields"]["effectiveDate"] is None


def test_chat_out_of_range_years_becomes_null(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_completion_success(
            fields={"mndaTermYears": 200},
        ),
    )
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    assert resp.json()["fields"]["mndaTermYears"] is None


def test_chat_blank_party_fields_become_null(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_completion_success(
            fields={"party1": {"name": "", "title": "  ", "company": "Acme", "noticeAddress": None}},
        ),
    )
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    party1 = resp.json()["fields"]["party1"]
    assert party1["name"] is None
    assert party1["title"] is None
    assert party1["company"] == "Acme"
    assert party1["noticeAddress"] is None


def test_chat_empty_reply_gets_fallback(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_completion_success(reply=""),
    )
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    assert len(resp.json()["reply"]) > 0


def test_chat_generic_error(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(chat_module, "completion", MagicMock(side_effect=RuntimeError("boom")))
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 502


def test_chat_history_truncated(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    captured = {}

    def mock_completion(**kwargs):
        captured["messages"] = kwargs["messages"]
        return _mock_completion_success()

    monkeypatch.setattr(chat_module, "completion", mock_completion)
    messages = [{"role": "user", "content": f"msg {i}"} for i in range(50)]
    resp = client.post("/api/chat", json=_make_request(messages=messages))
    assert resp.status_code == 200
    assert len(captured["messages"]) == 31  # 1 system + 30 history
