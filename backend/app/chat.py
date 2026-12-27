import logging
import os
from datetime import date
from typing import Literal, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from litellm import completion

logger = logging.getLogger(__name__)

MODEL = "openrouter/nvidia/nemotron-3.5-super-vl:free"
HISTORY_LIMIT = 30

RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "chat_response",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "reply": {"type": "string"},
                "fields": {
                    "type": "object",
                    "properties": {
                        "purpose": {"type": ["string", "null"]},
                        "effectiveDate": {"type": ["string", "null"]},
                        "mndaTermType": {"type": ["string", "null"], "enum": ["expires", "until_terminated", None]},
                        "mndaTermYears": {"type": ["integer", "null"]},
                        "confidentialityTermType": {"type": ["string", "null"], "enum": ["years", "perpetuity", None]},
                        "confidentialityTermYears": {"type": ["integer", "null"]},
                        "governingLaw": {"type": ["string", "null"]},
                        "jurisdiction": {"type": ["string", "null"]},
                        "modifications": {"type": ["string", "null"]},
                        "clearModifications": {"type": "boolean"},
                        "party1": {
                            "type": ["object", "null"],
                            "properties": {
                                "name": {"type": ["string", "null"]},
                                "title": {"type": ["string", "null"]},
                                "company": {"type": ["string", "null"]},
                                "noticeAddress": {"type": ["string", "null"]},
                            },
                            "required": ["name", "title", "company", "noticeAddress"],
                            "additionalProperties": False,
                        },
                        "party2": {
                            "type": ["object", "null"],
                            "properties": {
                                "name": {"type": ["string", "null"]},
                                "title": {"type": ["string", "null"]},
                                "company": {"type": ["string", "null"]},
                                "noticeAddress": {"type": ["string", "null"]},
                            },
                            "required": ["name", "title", "company", "noticeAddress"],
                            "additionalProperties": False,
                        },
                    },
                    "required": [
                        "purpose", "effectiveDate", "mndaTermType", "mndaTermYears",
                        "confidentialityTermType", "confidentialityTermYears",
                        "governingLaw", "jurisdiction", "modifications",
                        "clearModifications", "party1", "party2",
                    ],
                    "additionalProperties": False,
                },
            },
            "required": ["reply", "fields"],
            "additionalProperties": False,
        },
    },
}

router = APIRouter()


def _blank_to_none(v: Optional[str]) -> Optional[str]:
    if v is not None and not v.strip():
        return None
    return v


class PartyUpdate(BaseModel):
    name: Optional[str] = None
    title: Optional[str] = None
    company: Optional[str] = None
    noticeAddress: Optional[str] = None

    @field_validator("name", "title", "company", "noticeAddress", mode="before")
    @classmethod
    def coerce_blank(cls, v: Optional[str]) -> Optional[str]:
        return _blank_to_none(v)


class FieldUpdates(BaseModel):
    purpose: Optional[str] = None
    effectiveDate: Optional[str] = None
    mndaTermType: Optional[Literal["expires", "until_terminated"]] = None
    mndaTermYears: Optional[int] = None
    confidentialityTermType: Optional[Literal["years", "perpetuity"]] = None
    confidentialityTermYears: Optional[int] = None
    governingLaw: Optional[str] = None
    jurisdiction: Optional[str] = None
    modifications: Optional[str] = None
    clearModifications: bool = False
    party1: Optional[PartyUpdate] = None
    party2: Optional[PartyUpdate] = None

    @field_validator("purpose", "governingLaw", "jurisdiction", mode="before")
    @classmethod
    def coerce_blank(cls, v: Optional[str]) -> Optional[str]:
        return _blank_to_none(v)

    @field_validator("effectiveDate")
    @classmethod
    def validate_date(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        try:
            date.fromisoformat(v)
        except ValueError:
            return None
        return v

    @field_validator("mndaTermYears", "confidentialityTermYears")
    @classmethod
    def validate_years(cls, v: Optional[int]) -> Optional[int]:
        if v is None:
            return None
        if v < 1 or v > 99:
            return None
        return v


class ChatResponse(BaseModel):
    reply: str
    fields: FieldUpdates

    @field_validator("reply")
    @classmethod
    def ensure_reply(cls, v: str) -> str:
        v = v.strip()
        if not v:
            return "I've updated the document with the information provided."
        if len(v) > 4000:
            return v[:4000]
        return v


class Party(BaseModel):
    name: str = ""
    title: str = ""
    company: str = ""
    noticeAddress: str = ""


class NDAFields(BaseModel):
    purpose: str = ""
    effectiveDate: str = ""
    mndaTermType: Literal["expires", "until_terminated"] = "expires"
    mndaTermYears: int = 1
    confidentialityTermType: Literal["years", "perpetuity"] = "years"
    confidentialityTermYears: int = 1
    governingLaw: str = ""
    jurisdiction: str = ""
    modifications: str = ""
    party1: Party = Field(default_factory=Party)
    party2: Party = Field(default_factory=Party)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=200)
    currentFields: NDAFields = Field(default_factory=NDAFields)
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


REQUIRED_FIELDS = [
    ("party1.name", "Party 1 name"),
    ("party1.company", "Party 1 company"),
    ("party2.name", "Party 2 name"),
    ("party2.company", "Party 2 company"),
    ("governingLaw", "Governing law"),
    ("jurisdiction", "Jurisdiction"),
]


def _get_field(fields: NDAFields, path: str) -> str:
    parts = path.split(".")
    obj = fields
    for part in parts:
        obj = getattr(obj, part)
    return obj


def _missing_required(fields: NDAFields) -> list[str]:
    return [
        label for path, label in REQUIRED_FIELDS
        if not str(_get_field(fields, path)).strip()
    ]


def _build_system_prompt(current: NDAFields, today: str) -> str:
    missing = _missing_required(current)
    missing_str = ", ".join(missing) if missing else "none"
    return f"""You help a user draft a Mutual Non-Disclosure Agreement by chatting with them.
Today's date is {today}.

Fields you can set in your response:
- purpose: how Confidential Information may be used
- effectiveDate: YYYY-MM-DD format
- mndaTermType: "expires" (then also set mndaTermYears) or "until_terminated"
- mndaTermYears: whole number of years (1-99)
- confidentialityTermType: "years" (then also set confidentialityTermYears) or "perpetuity"
- confidentialityTermYears: whole number of years (1-99)
- governingLaw: a US state, full name (e.g. "Delaware")
- jurisdiction: city or county and state where courts sit (e.g. "New Castle, DE")
- modifications: changes to the standard terms (optional)
- party1, party2: each has name (person signing), title, company, noticeAddress (email or postal)

Rules:
- In "fields", set only values the user gave or changed in their messages since your last reply, or explicitly confirmed. Use null for everything else.
- Never invent names, companies, addresses or other facts. If unsure, ask.
- When changing a term length, set both the type and the number of years.
- Years must be whole numbers. If the user wants months, ask how to round.
- To remove all modifications set clearModifications to true. When adding modifications, return the full modifications text including what is already there.
- purpose, effectiveDate and the two terms have defaults already set. Confirm them with the user once before treating the draft as finished.
- Reply in plain text, no markdown. Keep replies brief. Ask for one or two related things at a time.
- Only help with this Mutual NDA. If asked about another document type, say only the Mutual NDA is available for now.
- Do not give legal advice.
- When all required fields are filled, tell the user the draft is ready to review and download.

Current field values: {current.model_dump_json()}
Required fields still empty: {missing_str}"""


def _extract_json(content: str) -> str:
    start = content.find("{")
    end = content.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in response")
    return content[start:end + 1]


@router.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(503, "AI service is not configured")

    system_prompt = _build_system_prompt(req.currentFields, req.today)
    history = req.messages[-HISTORY_LIMIT:]
    messages = [
        {"role": "system", "content": system_prompt},
        *[m.model_dump() for m in history],
    ]

    try:
        response = completion(
            model=MODEL,
            messages=messages,
            response_format=RESPONSE_FORMAT,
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
        result = ChatResponse.model_validate_json(json_str)
    except Exception:
        logger.warning("Failed to parse LLM response: %.200s", raw)
        raise HTTPException(502, "The AI returned an unreadable response")

    return result
