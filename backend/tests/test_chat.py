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


def _make_request(messages=None, document_type="mutual-nda", values=None):
    return {
        "messages": [{"role": "user", "content": "Hello"}] if messages is None else messages,
        "documentType": document_type,
        "values": values or {},
        "today": "2026-01-15",
    }


def _mock_drafting_success(reply="Sure, let me help.", fields=None, doc_type="mutual-nda"):
    response_data = {
        "reply": reply,
        "documentType": doc_type,
        "fields": fields or {},
    }
    mock_response = MagicMock()
    mock_response.choices = [
        MagicMock(message=MagicMock(content=json.dumps(response_data)))
    ]
    return mock_response


def _mock_selection_success(reply="Let's make an NDA.", doc_type="mutual-nda"):
    response_data = {
        "reply": reply,
        "documentType": doc_type,
    }
    mock_response = MagicMock()
    mock_response.choices = [
        MagicMock(message=MagicMock(content=json.dumps(response_data)))
    ]
    return mock_response


def test_chat_drafting_success(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_drafting_success(
            reply="What is the governing law?",
            fields={"governingLaw": "Delaware"},
        ),
    )
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    data = resp.json()
    assert "governing law" in data["reply"].lower() or "?" in data["reply"]
    assert data["fields"]["governingLaw"] == "Delaware"
    assert data["documentType"] == "mutual-nda"


def test_chat_selection_then_drafting(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    calls = []

    def mock_completion(**kwargs):
        calls.append(kwargs)
        if len(calls) == 1:
            return _mock_selection_success()
        return _mock_drafting_success(reply="Who are the two parties?")

    monkeypatch.setattr(chat_module, "completion", mock_completion)
    req = _make_request(document_type=None)
    resp = client.post("/api/chat", json=req)
    assert resp.status_code == 200
    data = resp.json()
    assert data["documentType"] == "mutual-nda"
    assert len(calls) == 2


def test_chat_selection_unclear(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_selection_success(
            reply="Could you tell me more about what you need?",
            doc_type=None,
        ),
    )
    req = _make_request(document_type=None)
    resp = client.post("/api/chat", json=req)
    assert resp.status_code == 200
    data = resp.json()
    assert data["documentType"] is None
    assert "?" in data["reply"]


def test_chat_with_fenced_json(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    fenced = '```json\n{"reply": "Got it.", "documentType": "mutual-nda", "fields": {}}\n```'
    mock_resp = MagicMock()
    mock_resp.choices = [MagicMock(message=MagicMock(content=fenced))]
    monkeypatch.setattr(chat_module, "completion", lambda **kwargs: mock_resp)
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200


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


def test_chat_bad_date_dropped(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_drafting_success(
            reply="What is the governing law?",
            fields={"effectiveDate": "not-a-date", "governingLaw": "Texas"},
        ),
    )
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    data = resp.json()
    assert data["fields"]["effectiveDate"] == "2026-01-15"
    assert data["fields"]["governingLaw"] == "Texas"


def test_chat_blank_fields_dropped(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_drafting_success(
            reply="What is the jurisdiction?",
            fields={"governingLaw": "  ", "party1_company": "Acme Corp"},
        ),
    )
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    data = resp.json()
    assert "governingLaw" not in data["fields"]
    assert data["fields"]["party1_company"] == "Acme Corp"


def test_chat_empty_reply_gets_fallback(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_drafting_success(reply=""),
    )
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    assert len(resp.json()["reply"]) > 0


def test_chat_follow_up_question_appended(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_drafting_success(
            reply="Got it, I set the governing law to Delaware.",
            fields={"governingLaw": "Delaware"},
        ),
    )
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    assert "?" in resp.json()["reply"]


def test_chat_no_question_when_complete(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_drafting_success(
            reply="Your draft is ready to review and download.",
            fields={},
        ),
    )
    all_filled = {
        "governingLaw": "Delaware",
        "chosenCourts": "New Castle, DE",
        "party1_name": "Alice",
        "party1_company": "Acme",
        "party2_name": "Bob",
        "party2_company": "Widget",
    }
    resp = client.post("/api/chat", json=_make_request(values=all_filled))
    assert resp.status_code == 200
    assert resp.json()["reply"] == "Your draft is ready to review and download."
    assert resp.json()["missing"] == []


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
        return _mock_drafting_success()

    monkeypatch.setattr(chat_module, "completion", mock_completion)
    messages = [{"role": "user", "content": f"msg {i}"} for i in range(50)]
    resp = client.post("/api/chat", json=_make_request(messages=messages))
    assert resp.status_code == 200
    assert len(captured["messages"]) == 31


def test_chat_unknown_doc_type_becomes_selection(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    calls = []

    def mock_completion(**kwargs):
        calls.append(kwargs)
        if len(calls) == 1:
            return _mock_selection_success()
        return _mock_drafting_success()

    monkeypatch.setattr(chat_module, "completion", mock_completion)
    req = _make_request(document_type="nonexistent-doc")
    resp = client.post("/api/chat", json=req)
    assert resp.status_code == 200
    assert len(calls) == 2


def test_chat_document_switch(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    calls = []

    def mock_completion(**kwargs):
        calls.append(kwargs)
        if len(calls) == 1:
            return _mock_drafting_success(
                reply="Switching to a pilot agreement.",
                doc_type="pilot",
                fields={},
            )
        return _mock_drafting_success(
            reply="What is the pilot period?",
            doc_type="pilot",
            fields={},
        )

    monkeypatch.setattr(chat_module, "completion", mock_completion)
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    assert resp.json()["documentType"] == "pilot"
    assert len(calls) == 2


def test_list_documents(client):
    resp = client.get("/api/documents")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 11
    ids = [d["id"] for d in data]
    assert "mutual-nda" in ids
    assert "cloud-service" in ids
    assert "pilot" in ids


def test_defaults_returned_on_first_turn(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    calls = []

    def mock_completion(**kwargs):
        calls.append(kwargs)
        if len(calls) == 1:
            return _mock_selection_success(doc_type="mutual-nda")
        return _mock_drafting_success(reply="Who are the parties?", fields={})

    monkeypatch.setattr(chat_module, "completion", mock_completion)
    req = _make_request(document_type=None)
    resp = client.post("/api/chat", json=req)
    assert resp.status_code == 200
    data = resp.json()
    assert data["fields"].get("effectiveDate") == "2026-01-15"
    assert "purpose" in data["fields"]


def test_missing_fields_returned(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-123")
    monkeypatch.setattr(
        chat_module, "completion",
        lambda **kwargs: _mock_drafting_success(
            reply="What is the governing law?",
            fields={},
        ),
    )
    resp = client.post("/api/chat", json=_make_request())
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["missing"]) > 0
    assert "Governing Law" in data["missing"]
