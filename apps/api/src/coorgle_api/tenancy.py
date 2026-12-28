"""Organisation and workspace endpoints with membership enforcement."""
from __future__ import annotations
import re
import time
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from coorgle_api.auth import CurrentUser
from coorgle_api.database import get_db
from coorgle_api.models import Organization, OrganizationMembership, Workspace, WorkspaceMembership
from coorgle_api.schemas import OrganizationCreate, OrganizationResponse, WorkspaceCreate, WorkspaceResponse

router = APIRouter(tags=["organisations", "workspaces"])
MANAGER_ROLES = {"owner", "admin"}

def _slug(value: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "workspace"
    return f"{base[:150]}-{uuid.uuid4().hex[:8]}"

def _org_membership(db: Session, organization_id: str, user_id: str):
    return db.scalar(select(OrganizationMembership).where(
        OrganizationMembership.organization_id == organization_id,
        OrganizationMembership.user_id == user_id))

@router.get("/organizations", response_model=list[OrganizationResponse])
def list_organizations(user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    rows = db.execute(select(Organization, OrganizationMembership.role)
        .join(OrganizationMembership, OrganizationMembership.organization_id == Organization.id)
        .where(OrganizationMembership.user_id == user.id)
        .order_by(Organization.created_at)).all()
    return [OrganizationResponse(id=org.id, name=org.name, slug=org.slug, role=role)
        for org, role in rows]

@router.post("/organizations", response_model=OrganizationResponse, status_code=201)
def create_organization(payload: OrganizationCreate, user: CurrentUser,
    db: Annotated[Session, Depends(get_db)]):
    now = int(time.time())
    organization = Organization(name=payload.name.strip(), slug=_slug(payload.name),
        created_by=user.id, created_at=now)
    db.add(organization)
    db.flush()
    db.add(OrganizationMembership(organization_id=organization.id,
        user_id=user.id, role="owner", created_at=now))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Could not create organisation")
    return OrganizationResponse(id=organization.id, name=organization.name,
        slug=organization.slug, role="owner")

@router.get("/organizations/{organization_id}/workspaces",
    response_model=list[WorkspaceResponse])
def list_workspaces(organization_id: str, user: CurrentUser,
    db: Annotated[Session, Depends(get_db)]):
    if _org_membership(db, organization_id, user.id) is None:
        raise HTTPException(status_code=404, detail="Organisation not found")
    rows = db.execute(select(Workspace, WorkspaceMembership.role)
        .join(WorkspaceMembership, WorkspaceMembership.workspace_id == Workspace.id)
        .where(Workspace.organization_id == organization_id,
            WorkspaceMembership.user_id == user.id)
        .order_by(Workspace.created_at)).all()
    return [WorkspaceResponse(id=w.id, organization_id=w.organization_id,
        name=w.name, slug=w.slug, role=role) for w, role in rows]

@router.post("/organizations/{organization_id}/workspaces",
    response_model=WorkspaceResponse, status_code=201)
def create_workspace(organization_id: str, payload: WorkspaceCreate,
    user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    membership = _org_membership(db, organization_id, user.id)
    if membership is None:
        raise HTTPException(status_code=404, detail="Organisation not found")
    if membership.role not in MANAGER_ROLES:
        raise HTTPException(status_code=403, detail="Organisation admin role required")
    now = int(time.time())
    workspace = Workspace(organization_id=organization_id,
        name=payload.name.strip(), slug=_slug(payload.name),
        created_by=user.id, created_at=now)
    db.add(workspace)
    db.flush()
    db.add(WorkspaceMembership(workspace_id=workspace.id,
        user_id=user.id, role="admin", created_at=now))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Could not create workspace")
    return WorkspaceResponse(id=workspace.id, organization_id=organization_id,
        name=workspace.name, slug=workspace.slug, role="admin")
