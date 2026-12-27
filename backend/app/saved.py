from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, field_validator

from app.auth import current_user
from app.chat import ChatMessage
from app.database import (
    get_document as db_get_document,
    list_documents as db_list_documents,
    save_document as db_save_document,
    update_document as db_update_document,
)
from app.documents import DOCUMENTS, get_missing_required, resolve_defaults

router = APIRouter()


class SaveDocumentRequest(BaseModel):
    documentType: str
    values: dict[str, str]
    messages: list[ChatMessage]

    @field_validator("documentType")
    @classmethod
    def valid_type(cls, v: str) -> str:
        if v not in DOCUMENTS:
            raise ValueError(f"Unknown document type: {v}")
        return v

    @field_validator("values")
    @classmethod
    def limit_values(cls, v: dict[str, str]) -> dict[str, str]:
        if len(v) > 100:
            raise ValueError("Too many values")
        return v

    @field_validator("messages")
    @classmethod
    def limit_messages(cls, v: list) -> list:
        if len(v) < 1 or len(v) > 1000:
            raise ValueError("Messages must be 1-1000 items")
        return v


def _derive_title(document_type: str, values: dict[str, str]) -> str:
    doc = DOCUMENTS.get(document_type)
    name = doc.name if doc else document_type
    p1 = values.get("party1_company", "").strip()
    p2 = values.get("party2_company", "").strip()
    if p1 and p2:
        return f"{name} - {p1} / {p2}"
    if p1:
        return f"{name} - {p1}"
    return name


def _derive_missing(document_type: str, values: dict[str, str]) -> list[str]:
    doc = DOCUMENTS.get(document_type)
    if not doc:
        return []
    merged = {**resolve_defaults(doc, date.today().isoformat()), **values}
    return get_missing_required(doc, merged)


def _enrich(record: dict) -> dict:
    record["title"] = _derive_title(record["documentType"], record["values"])
    record["missing"] = _derive_missing(record["documentType"], record["values"])
    return record


@router.get("/api/saved-documents")
def list_saved(user: dict = Depends(current_user)):
    docs = db_list_documents(user["id"])
    for d in docs:
        d["title"] = _derive_title(d["documentType"], d["values"])
        del d["values"]
    return docs


@router.post("/api/saved-documents", status_code=201)
def create_saved(req: SaveDocumentRequest, user: dict = Depends(current_user)):
    messages_dicts = [{"role": m.role, "content": m.content} for m in req.messages]
    record = db_save_document(user["id"], req.documentType, req.values, messages_dicts)
    return _enrich(record)


@router.get("/api/saved-documents/{doc_id}")
def get_saved(doc_id: int, user: dict = Depends(current_user)):
    record = db_get_document(user["id"], doc_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return _enrich(record)


@router.put("/api/saved-documents/{doc_id}")
def update_saved(doc_id: int, req: SaveDocumentRequest, user: dict = Depends(current_user)):
    messages_dicts = [{"role": m.role, "content": m.content} for m in req.messages]
    record = db_update_document(user["id"], doc_id, req.documentType, req.values, messages_dicts)
    if record is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return _enrich(record)
