"""Registration, login, logout, and authenticated-user routes."""
from __future__ import annotations
import os
import re
import time
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from coorgle_api.database import get_db
from coorgle_api.models import AuthSession, Organization, OrganizationMembership, User, Workspace, WorkspaceMembership, new_id
from coorgle_api.schemas import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from coorgle_api.security import hash_password, hash_session_token, new_session_token, verify_password

router = APIRouter(prefix="/auth", tags=["authentication"])
bearer = HTTPBearer(auto_error=False)
SESSION_TTL = int(os.getenv("COORGLE_SESSION_TTL_SECONDS", str(60 * 60 * 24 * 7)))

def _slug(value: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "workspace"
    return f"{base[:150]}-{uuid.uuid4().hex[:8]}"

def _issue_session(db: Session, user: User) -> TokenResponse:
    token = new_session_token()
    now = int(time.time())
    db.add(AuthSession(user_id=user.id, token_hash=hash_session_token(token),
        created_at=now, expires_at=now + SESSION_TTL))
    db.commit()
    return TokenResponse(access_token=token, expires_in=SESSION_TTL)

def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Authentication required")
    session = db.scalar(select(AuthSession).where(
        AuthSession.token_hash == hash_session_token(credentials.credentials),
        AuthSession.revoked_at.is_(None),
        AuthSession.expires_at > int(time.time())))
    if session is None:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    user = db.get(User, session.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User account is inactive")
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]

@router.post("/register", response_model=TokenResponse, status_code=201)
def register(payload: RegisterRequest, db: Annotated[Session, Depends(get_db)]):
    now = int(time.time())
    user = User(id=new_id(), email=payload.email, display_name=payload.display_name,
        password_hash=hash_password(payload.password), created_at=now)
    organization = Organization(id=new_id(), name=payload.organization_name,
        slug=_slug(payload.organization_name), created_by=user.id, created_at=now)
    workspace = Workspace(id=new_id(), organization_id=organization.id,
        name=payload.workspace_name, slug=_slug(payload.workspace_name),
        created_by=user.id, created_at=now)
    try:
        db.add_all([user, organization, workspace,
            OrganizationMembership(organization_id=organization.id,
                user_id=user.id, role="owner", created_at=now),
            WorkspaceMembership(workspace_id=workspace.id,
                user_id=user.id, role="admin", created_at=now)])
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    return _issue_session(db, user)

@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Annotated[Session, Depends(get_db)]):
    user = db.scalar(select(User).where(User.email == payload.email))
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return _issue_session(db, user)

@router.get("/me", response_model=UserResponse)
def me(user: CurrentUser):
    return user

@router.post("/logout", status_code=204)
def logout(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    if credentials is not None:
        session = db.scalar(select(AuthSession).where(
            AuthSession.token_hash == hash_session_token(credentials.credentials),
            AuthSession.user_id == user.id, AuthSession.revoked_at.is_(None)))
        if session is not None:
            session.revoked_at = int(time.time())
            db.commit()
    return None
