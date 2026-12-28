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

def test_register_login_and_logout(client):
    response = client.post("/api/v1/auth/register", json={
        "email": "OWNER@example.com", "password": "a-very-long-test-password",
        "display_name": "Workspace Owner", "organization_name": "Example Org"})
    assert response.status_code == 201
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "owner@example.com"
    organizations = client.get("/api/v1/organizations", headers=headers)
    assert organizations.status_code == 200
    organization = organizations.json()[0]
    assert organization["role"] == "owner"
    workspaces = client.get(
        f"/api/v1/organizations/{organization['id']}/workspaces", headers=headers)
    assert workspaces.status_code == 200
    assert len(workspaces.json()) == 1
    assert client.post("/api/v1/auth/logout", headers=headers).status_code == 204
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401

def test_duplicate_registration_is_rejected(client):
    payload = {"email": "same@example.com", "password": "a-very-long-test-password",
        "display_name": "Owner", "organization_name": "Example Org"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    assert client.post("/api/v1/auth/register", json=payload).status_code == 409

def test_private_endpoints_require_authentication(client):
    assert client.get("/api/v1/organizations").status_code == 401
