import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from coorgle_api.database import Base, get_db
from coorgle_api import models  # noqa: F401
from coorgle_api.main import app


@pytest.fixture()
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
        poolclass=StaticPool)
    testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)


def register(client, email):
    response = client.post("/api/v1/auth/register", json={
        "email": email, "password": "a-very-long-test-password",
        "display_name": "Chat Tester", "organization_name": "Chat Org",
    })
    assert response.status_code == 201
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    organization = client.get("/api/v1/organizations", headers=headers).json()[0]
    workspace = client.get(
        f"/api/v1/organizations/{organization['id']}/workspaces",
        headers=headers,
    ).json()[0]
    return headers, workspace["id"]


def test_chat_persists_conversation_and_messages(client, monkeypatch):
    async def fake_completion(api_key, base_url, model, history):
        assert history[-1] == {"role": "user", "content": "Hello Coorgle"}
        return "Hello! How can I help?"

    monkeypatch.setenv("COORGLE_MODEL_API_KEY", "test-secret")
    monkeypatch.setenv("COORGLE_MODEL_ID", "test-model")
    monkeypatch.setattr("coorgle_api.chat._request_completion", fake_completion)
    headers, workspace_id = register(client, "chat@example.com")

    response = client.post(
        f"/api/v1/workspaces/{workspace_id}/chat",
        headers=headers,
        json={"message": "Hello Coorgle"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["assistant_message"]["content"] == "Hello! How can I help?"
    conversation_id = payload["conversation"]["id"]

    messages = client.get(
        f"/api/v1/conversations/{conversation_id}/messages",
        headers=headers,
    )
    assert messages.status_code == 200
    assert [message["role"] for message in messages.json()] == ["user", "assistant"]

    conversations = client.get(
        f"/api/v1/workspaces/{workspace_id}/conversations",
        headers=headers,
    )
    assert conversations.status_code == 200
    assert conversations.json()[0]["id"] == conversation_id


def test_chat_requires_configured_provider(client, monkeypatch):
    monkeypatch.delenv("COORGLE_MODEL_API_KEY", raising=False)
    monkeypatch.delenv("COORGLE_MODEL_ID", raising=False)
    headers, workspace_id = register(client, "unconfigured@example.com")
    response = client.post(
        f"/api/v1/workspaces/{workspace_id}/chat",
        headers=headers,
        json={"message": "Hello"},
    )
    assert response.status_code == 503


def test_conversation_isolation_between_workspaces(client, monkeypatch):
    async def fake_completion(api_key, base_url, model, history):
        return "Private response"

    monkeypatch.setenv("COORGLE_MODEL_API_KEY", "test-secret")
    monkeypatch.setenv("COORGLE_MODEL_ID", "test-model")
    monkeypatch.setattr("coorgle_api.chat._request_completion", fake_completion)
    owner_headers, workspace_id = register(client, "owner-chat@example.com")
    other_headers, _ = register(client, "other-chat@example.com")
    response = client.post(
        f"/api/v1/workspaces/{workspace_id}/chat",
        headers=owner_headers,
        json={"message": "Private"},
    )
    conversation_id = response.json()["conversation"]["id"]
    hidden = client.get(
        f"/api/v1/conversations/{conversation_id}/messages",
        headers=other_headers,
    )
    assert hidden.status_code == 404
