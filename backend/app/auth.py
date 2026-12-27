import re

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from pydantic import BaseModel, field_validator

from app.database import (
    COOKIE_NAME,
    DUMMY_HASH,
    SESSION_MAX_AGE,
    create_session,
    create_user,
    delete_session,
    get_session_user,
    get_user_by_email,
    verify_password,
)

router = APIRouter()


def _normalize_email(v: str) -> str:
    v = v.strip().lower()
    if len(v) > 254 or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", v):
        raise ValueError("invalid email")
    return v


class SignupRequest(BaseModel):
    name: str
    email: str
    password: str

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v or len(v) > 100:
            raise ValueError("name must be 1-100 characters")
        return v

    @field_validator("email")
    @classmethod
    def email_valid(cls, v: str) -> str:
        return _normalize_email(v)

    @field_validator("password")
    @classmethod
    def password_length(cls, v: str) -> str:
        if len(v) < 8 or len(v) > 128:
            raise ValueError("password must be 8-128 characters")
        return v


class LoginRequest(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def email_valid(cls, v: str) -> str:
        return _normalize_email(v)

    @field_validator("password")
    @classmethod
    def password_max(cls, v: str) -> str:
        if len(v) > 128:
            raise ValueError("password too long")
        return v


class UserResponse(BaseModel):
    id: int
    name: str
    email: str


def current_user(
    prelegal_session: str | None = Cookie(None, alias=COOKIE_NAME),
) -> dict:
    if not prelegal_session:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = get_session_user(prelegal_session)
    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        path="/",
        max_age=SESSION_MAX_AGE,
    )


@router.post("/api/auth/signup", response_model=UserResponse, status_code=201)
def signup(req: SignupRequest, response: Response):
    user = create_user(req.name, req.email, req.password)
    if user is None:
        raise HTTPException(status_code=409, detail="Email already registered")
    token = create_session(user["id"])
    _set_session_cookie(response, token)
    return user


@router.post("/api/auth/login", response_model=UserResponse)
def login(req: LoginRequest, response: Response):
    user = get_user_by_email(req.email)
    if user is None:
        verify_password(req.password, DUMMY_HASH)
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not verify_password(req.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_session(user["id"])
    _set_session_cookie(response, token)
    return user


@router.post("/api/auth/logout", status_code=204)
def logout(
    response: Response,
    prelegal_session: str | None = Cookie(None, alias=COOKIE_NAME),
):
    if prelegal_session:
        delete_session(prelegal_session)
    response.delete_cookie(key=COOKIE_NAME, path="/")


@router.get("/api/auth/me", response_model=UserResponse)
def me(user: dict = Depends(current_user)):
    return user
