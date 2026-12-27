"""AI chat endpoint supporting all document types."""

import json
import logging
import os
from datetime import date
from typing import Any, Literal, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from litellm import completion

from app.documents import (
    DOCUMENTS,
    PARTY_KEYS,
    build_drafting_prompt,
    build_drafting_schema,
    build_selection_prompt,
    build_selection_schema,
    clean_field_updates,
    get_document,
    get_missing_required,
    resolve_defaults,
)

logger = logging.getLogger(__name__)

MODEL = "openrouter/nvidia/nemotron-3.5-super-vl:free"
HISTORY_LIMIT = 30

router = APIRouter()


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=200)
    documentType: Optional[str] = None
    values: dict[str, str] = Field(default_factory=dict)
    today: str = ""

    @field_validator("today")
    @classmethod
    def validate_today(cls, v: str) -> str:
        if v:
            try:
                date.fromisoformat(v)
            except ValueError:
                return date.today().isoformat()
        else:
            return date.today().isoformat()
        return v

    @field_validator("documentType")
    @classmethod
    def validate_doc_type(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in DOCUMENTS:
            return None
        return v


def _extract_json(content: str) -> str:
    start = content.find("{")
    end = content.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in response")
    return content[start : end + 1]


def _call_llm(messages: list[dict], response_format: dict, api_key: str) -> dict:
    try:
        response = completion(
            model=MODEL,
            messages=messages,
            response_format=response_format,
            api_key=api_key,
            temperature=0.2,
            max_tokens=4000,
            timeout=45,
        )
    except Exception as exc:
        exc_type = type(exc).__name__
        if "AuthenticationError" in exc_type:
            logger.exception("OpenRouter authentication failed")
            raise HTTPException(503, "AI service rejected the API key")
        if "RateLimitError" in exc_type:
            logger.warning("OpenRouter rate limit hit")
            raise HTTPException(429, "The free AI model is busy. Try again shortly.")
        if "Timeout" in exc_type:
            logger.warning("OpenRouter request timed out")
            raise HTTPException(504, "The AI took too long to respond")
        logger.exception("LLM call failed: %s", exc_type)
        raise HTTPException(502, "AI service error")

    raw = (response.choices[0].message.content or "").strip()
    if not raw:
        raise HTTPException(502, "The AI returned an empty response")

    try:
        json_str = _extract_json(raw)
        return json.loads(json_str)
    except Exception:
        logger.warning("Failed to parse LLM response: %.200s", raw)
        raise HTTPException(502, "The AI returned an unreadable response")


def _ensure_reply(reply: Any) -> str:
    if not isinstance(reply, str):
        reply = ""
    reply = reply.strip()
    if not reply:
        return "I've noted the information you provided. What else can I help with?"
    if len(reply) > 3800:
        return reply[:3800]
    return reply


def _ensure_question(reply: str, missing: list[str]) -> str:
    if not missing:
        return reply
    if "?" in reply:
        return reply
    q = f" Could you tell me the {missing[0]}?"
    return reply + q


def _catalog_text() -> str:
    lines = []
    for doc in DOCUMENTS.values():
        lines.append(f"- {doc.id}: {doc.name} -- {doc.description}")
    return "\n".join(lines)


@router.get("/api/documents")
def list_documents():
    result = []
    for doc in DOCUMENTS.values():
        fields = []
        for f in doc.fields:
            fields.append({
                "key": f.key,
                "label": f.label,
                "kind": f.kind,
                "required": f.required,
                "hint": f.hint,
            })
        for slot in ("party1", "party2"):
            role = doc.party1_role if slot == "party1" else doc.party2_role
            for pk in PARTY_KEYS:
                fields.append({
                    "key": f"{slot}_{pk}",
                    "label": f"{role} {pk}",
                    "kind": "text",
                    "required": pk in ("name", "company"),
                    "hint": "",
                })
        result.append({
            "id": doc.id,
            "name": doc.name,
            "description": doc.description,
            "party1Role": doc.party1_role,
            "party2Role": doc.party2_role,
            "fields": fields,
            "version": doc.version,
            "sourceUrl": doc.source_url,
        })
    return result


@router.post("/api/chat")
def chat(req: ChatRequest):
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(503, "AI service is not configured")

    history = req.messages[-HISTORY_LIMIT:]
    history_dicts = [m.model_dump() for m in history]

    doc = get_document(req.documentType) if req.documentType else None

    if doc is None:
        system_prompt = build_selection_prompt(_catalog_text())
        messages = [{"role": "system", "content": system_prompt}, *history_dicts]
        result = _call_llm(messages, build_selection_schema(), api_key)

        reply = _ensure_reply(result.get("reply"))
        chosen_id = result.get("documentType")

        if chosen_id and chosen_id in DOCUMENTS:
            doc = DOCUMENTS[chosen_id]
        else:
            if "?" not in reply:
                reply += " What type of legal agreement do you need?"
            return {
                "reply": reply,
                "documentType": None,
                "fields": {},
                "missing": [],
            }

    first_turn = req.documentType is None or req.documentType not in DOCUMENTS
    merged = {**resolve_defaults(doc, req.today), **req.values}
    missing = get_missing_required(doc, merged)

    system_prompt = build_drafting_prompt(doc, merged, missing, req.today, first_turn=first_turn)
    messages = [{"role": "system", "content": system_prompt}, *history_dicts]
    result = _call_llm(messages, build_drafting_schema(doc), api_key)

    reply = _ensure_reply(result.get("reply"))

    switch_to = result.get("documentType")
    if switch_to and switch_to in DOCUMENTS and switch_to != doc.id:
        doc = DOCUMENTS[switch_to]
        merged = {**resolve_defaults(doc, req.today), **req.values}
        missing = get_missing_required(doc, merged)
        system_prompt = build_drafting_prompt(doc, merged, missing, req.today, first_turn=True)
        messages = [{"role": "system", "content": system_prompt}, *history_dicts]
        try:
            result = _call_llm(messages, build_drafting_schema(doc), api_key)
            reply = _ensure_reply(result.get("reply"))
        except HTTPException:
            reply = f"Let's work on the {doc.name}."

    raw_fields = result.get("fields", {})
    if not isinstance(raw_fields, dict):
        raw_fields = {}
    updates = clean_field_updates(doc, raw_fields)

    after_merge = {**merged, **updates}
    missing_after = get_missing_required(doc, after_merge)
    reply = _ensure_question(reply, missing_after)

    all_new = {}
    defaults = resolve_defaults(doc, req.today)
    for k, v in {**defaults, **updates}.items():
        if v and req.values.get(k) != v:
            all_new[k] = v
    for k, v in updates.items():
        if v:
            all_new[k] = v

    return {
        "reply": reply,
        "documentType": doc.id,
        "fields": all_new,
        "missing": missing_after,
    }
