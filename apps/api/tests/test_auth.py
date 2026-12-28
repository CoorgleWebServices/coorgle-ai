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


def test_login_and_tenant_isolation(client):
    def register(email, org):
        response = client.post("/api/v1/auth/register", json={
            "email": email, "password": "a-very-long-test-password",
            "display_name": "Owner", "organization_name": org})
        assert response.status_code == 201
        return response.json()["access_token"]

    owner_token = register("owner@example.com", "Owner Org")
    owner_headers = {"Authorization": f"Bearer {owner_token}"}
    org = client.get("/api/v1/organizations", headers=owner_headers).json()[0]

    login = client.post("/api/v1/auth/login", json={
        "email": "owner@example.com", "password": "a-very-long-test-password"})
    assert login.status_code == 200
    assert client.post("/api/v1/auth/login", json={
        "email": "owner@example.com", "password": "incorrect-password"}).status_code == 401

    other_token = register("other@example.com", "Other Org")
    other_headers = {"Authorization": f"Bearer {other_token}"}
    hidden = client.get(
        f"/api/v1/organizations/{org['id']}/workspaces", headers=other_headers)
    assert hidden.status_code == 404

def test_organization_member_role_management_and_audit(client):
    def register(email, org):
        response = client.post("/api/v1/auth/register", json={
            "email": email, "password": "a-very-long-test-password",
            "display_name": email.split("@")[0], "organization_name": org})
        assert response.status_code == 201
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    owner = register("owner@example.com", "Team Org")
    member = register("member@example.com", "Member Org")
    org = client.get("/api/v1/organizations", headers=owner).json()[0]
    member_user = client.get("/api/v1/auth/me", headers=member).json()

    # A non-member cannot inspect or administer another organisation.
    assert client.get(f"/api/v1/organizations/{org['id']}/members",
        headers=member).status_code == 404

    # Owner adds an existing account to the organisation (membership provisioning
    # is deliberately left to the invitation flow milestone).
    from coorgle_api.database import get_db
    db_gen = app.dependency_overrides[get_db]()
    db = next(db_gen)
    from coorgle_api.models import OrganizationMembership
    import time
    db.add(OrganizationMembership(organization_id=org["id"],
        user_id=member_user["id"], role="member", created_at=int(time.time())))
    db.commit()
    db.close()
    try:
        assert client.patch(
            f"/api/v1/organizations/{org['id']}/members/{member_user['id']}",
            headers=member, json={"role": "admin"}).status_code == 403
        changed = client.patch(
            f"/api/v1/organizations/{org['id']}/members/{member_user['id']}",
            headers=owner, json={"role": "admin"})
        assert changed.status_code == 200
        assert changed.json()["role"] == "admin"
        assert client.get(f"/api/v1/organizations/{org['id']}/audit-logs",
            headers=owner).json()[0]["action"] == "organization.member.role_updated"
        assert client.delete(
            f"/api/v1/organizations/{org['id']}/members/{member_user['id']}",
            headers=owner).status_code == 204
        assert client.delete(
            f"/api/v1/organizations/{org['id']}/members/{client.get('/api/v1/auth/me', headers=owner).json()['id']}",
            headers=owner).status_code == 409
    finally:
        try:
            next(db_gen)
        except StopIteration:
            pass
