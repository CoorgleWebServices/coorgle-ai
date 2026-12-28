"""Workspace chat backed by an OpenAI-compatible remote model API.

Provider credentials are read only from server environment variables and are
never accepted from clients or returned by API responses.
"""
from __future__ import annotations

import os
import time
from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from coorgle_api.auth import CurrentUser
from coorgle_api.database import get_db
from coorgle_api.models import Conversation, Message, WorkspaceMembership
from coorgle_api.schemas import (
    ChatRequest, ChatResponse, ConversationResponse, MessageResponse,
)

router = APIRouter(tags=["chat"])


def _require_workspace_access(db: Session, workspace_id: str, user_id: str) -> None:
    membership = db.scalar(select(WorkspaceMembership).where(
        WorkspaceMembership.workspace_id == workspace_id,
        WorkspaceMembership.user_id == user_id,
    ))
    if membership is None:
        raise HTTPException(status_code=404, detail="Workspace not found")


def _provider_settings(requested_model: str | None) -> tuple[str, str, str]:
    api_key = os.getenv("COORGLE_MODEL_API_KEY", "").strip()
    base_url = os.getenv("COORGLE_MODEL_API_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/")
    model = (requested_model or os.getenv("COORGLE_MODEL_ID", "")).strip()
    if not api_key or not model:
        raise HTTPException(
            status_code=503,
            detail="No model provider is configured. Set COORGLE_MODEL_API_KEY and COORGLE_MODEL_ID on the API server.",
        )
    if not base_url.startswith("https://") and not base_url.startswith("http://127.0.0.1"):
        raise HTTPException(status_code=500, detail="Model API base URL must use HTTPS")
    return api_key, base_url, model


async def _request_completion(api_key: str, base_url: str, model: str,
                              history: list[dict[str, str]]) -> str:
    payload = {"model": model, "messages": history, "temperature": 0.7}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=10.0)) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json=payload,
            )
        response.raise_for_status()
        data = response.json()
        answer = data["choices"][0]["message"]["content"]
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Provider returned an empty response")
        return answer.strip()
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Model provider timed out")
    except httpx.HTTPStatusError as exc:
        # Do not forward provider response bodies; they may contain sensitive data.
        status = exc.response.status_code
        raise HTTPException(status_code=502, detail=f"Model provider returned HTTP {status}")
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
        raise HTTPException(status_code=502, detail="Model provider returned an invalid response")


@router.get("/workspaces/{workspace_id}/conversations",
            response_model=list[ConversationResponse])
def list_conversations(workspace_id: str, user: CurrentUser,
                       db: Annotated[Session, Depends(get_db)]):
    _require_workspace_access(db, workspace_id, user.id)
    rows = db.scalars(select(Conversation).where(
        Conversation.workspace_id == workspace_id
    ).order_by(Conversation.updated_at.desc()).limit(100)).all()
    return rows


@router.get("/conversations/{conversation_id}/messages",
            response_model=list[MessageResponse])
def list_messages(conversation_id: str, user: CurrentUser,
                  db: Annotated[Session, Depends(get_db)]):
    conversation = db.get(Conversation, conversation_id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    _require_workspace_access(db, conversation.workspace_id, user.id)
    return db.scalars(select(Message).where(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at, Message.id)).all()


@router.post("/workspaces/{workspace_id}/chat", response_model=ChatResponse)
async def chat(workspace_id: str, payload: ChatRequest, user: CurrentUser,
               db: Annotated[Session, Depends(get_db)]):
    _require_workspace_access(db, workspace_id, user.id)
    api_key, base_url, model = _provider_settings(payload.model)

    conversation = None
    if payload.conversation_id:
        conversation = db.scalar(select(Conversation).where(
            Conversation.id == payload.conversation_id,
            Conversation.workspace_id == workspace_id,
        ))
        if conversation is None:
            raise HTTPException(status_code=404, detail="Conversation not found")
        history_rows = db.scalars(select(Message).where(
            Message.conversation_id == conversation.id
        ).order_by(Message.created_at, Message.id).limit(40)).all()
        history = [{"role": row.role, "content": row.content} for row in history_rows]
    else:
        history = []

    history.append({"role": "user", "content": payload.message})
    answer = await _request_completion(api_key, base_url, model, history)
    now = int(time.time())

    if conversation is None:
        conversation = Conversation(
            workspace_id=workspace_id,
            created_by=user.id,
            title=payload.message[:150],
            model=model,
            created_at=now,
            updated_at=now,
        )
        db.add(conversation)
        db.flush()
    else:
        conversation.updated_at = now
        conversation.model = model

    user_message = Message(
        conversation_id=conversation.id, role="user",
        content=payload.message, model=None, created_at=now,
    )
    assistant_message = Message(
        conversation_id=conversation.id, role="assistant",
        content=answer, model=model, created_at=now + 1,
    )
    db.add_all([user_message, assistant_message])
    db.commit()
    db.refresh(conversation)
    db.refresh(user_message)
    db.refresh(assistant_message)
    return ChatResponse(
        conversation=conversation,
        user_message=user_message,
        assistant_message=assistant_message,
    )
