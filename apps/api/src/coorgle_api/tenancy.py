"""Organisation, workspace, membership and audit endpoints."""
from __future__ import annotations
import json
import re
import time
import uuid
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from coorgle_api.auth import CurrentUser
from coorgle_api.database import get_db
from coorgle_api.models import (
    AuditLog, Organization, OrganizationMembership, User, Workspace,
    WorkspaceMembership,
)
from coorgle_api.schemas import (
    MemberRoleUpdate, OrganizationCreate, OrganizationMemberResponse,
    OrganizationResponse, WorkspaceCreate, WorkspaceResponse,
)

router = APIRouter(tags=["organisations", "workspaces", "members"])
MANAGER_ROLES = {"owner", "admin"}
ORG_ROLES = {"admin", "member"}

def _slug(value: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "workspace"
    return f"{base[:150]}-{uuid.uuid4().hex[:8]}"

def _org_membership(db: Session, organization_id: str, user_id: str):
    return db.scalar(select(OrganizationMembership).where(
        OrganizationMembership.organization_id == organization_id,
        OrganizationMembership.user_id == user_id))

def _require_manager(db: Session, organization_id: str, user_id: str):
    membership = _org_membership(db, organization_id, user_id)
    if membership is None:
        raise HTTPException(status_code=404, detail="Organisation not found")
    if membership.role not in MANAGER_ROLES:
        raise HTTPException(status_code=403, detail="Organisation admin role required")
    return membership

def _audit(db: Session, organization_id: str, actor_id: str,
           action: str, target_id: str | None, details: str = ""):
    db.add(AuditLog(organization_id=organization_id, actor_user_id=actor_id,
        action=action, target_user_id=target_id, details=details,
        created_at=int(time.time())))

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
    _audit(db, organization.id, user.id, "organization.created", user.id)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Could not create organisation")
    return OrganizationResponse(id=organization.id, name=organization.name,
        slug=organization.slug, role="owner")

@router.get("/organizations/{organization_id}/members",
    response_model=list[OrganizationMemberResponse])
def list_organization_members(organization_id: str, user: CurrentUser,
    db: Annotated[Session, Depends(get_db)]):
    if _org_membership(db, organization_id, user.id) is None:
        raise HTTPException(status_code=404, detail="Organisation not found")
    rows = db.execute(select(User, OrganizationMembership)
        .join(OrganizationMembership, OrganizationMembership.user_id == User.id)
        .where(OrganizationMembership.organization_id == organization_id)
        .order_by(OrganizationMembership.created_at)).all()
    return [OrganizationMemberResponse(user_id=u.id, email=u.email,
        display_name=u.display_name, role=m.role, joined_at=m.created_at)
        for u, m in rows]

@router.patch("/organizations/{organization_id}/members/{member_user_id}",
    response_model=OrganizationMemberResponse)
def update_organization_member_role(organization_id: str, member_user_id: str,
    payload: MemberRoleUpdate, user: CurrentUser,
    db: Annotated[Session, Depends(get_db)]):
    actor = _require_manager(db, organization_id, user.id)
    target = _org_membership(db, organization_id, member_user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="Member not found")
    if target.role == "owner" and payload.role != "owner":
        owners = db.scalar(select(func.count()).select_from(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.role == "owner")) or 0
        if owners <= 1:
            raise HTTPException(status_code=409, detail="The organisation must retain an owner")
        if actor.role != "owner":
            raise HTTPException(status_code=403, detail="Only an owner can change another owner's role")
    if payload.role == "owner" and actor.role != "owner":
        raise HTTPException(status_code=403, detail="Only an owner can assign the owner role")
    target.role = payload.role
    _audit(db, organization_id, user.id, "organization.member.role_updated",
        member_user_id, json.dumps({"role": payload.role}))
    db.commit()
    member = db.get(User, member_user_id)
    return OrganizationMemberResponse(user_id=member.id, email=member.email,
        display_name=member.display_name, role=target.role, joined_at=target.created_at)

@router.delete("/organizations/{organization_id}/members/{member_user_id}",
    status_code=204)
def remove_organization_member(organization_id: str, member_user_id: str,
    user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    actor = _require_manager(db, organization_id, user.id)
    target = _org_membership(db, organization_id, member_user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="Member not found")
    if target.role == "owner":
        owners = db.scalar(select(func.count()).select_from(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.role == "owner")) or 0
        if owners <= 1:
            raise HTTPException(status_code=409, detail="The organisation must retain an owner")
        if actor.role != "owner":
            raise HTTPException(status_code=403, detail="Only an owner can remove another owner")
    if member_user_id == user.id and target.role == "owner":
        raise HTTPException(status_code=409, detail="Transfer ownership before leaving")
    _audit(db, organization_id, user.id, "organization.member.removed", member_user_id)
    db.delete(target)
    db.commit()
    return None

@router.get("/organizations/{organization_id}/audit-logs")
def list_organization_audit_logs(organization_id: str, user: CurrentUser,
    db: Annotated[Session, Depends(get_db)], limit: int = 50):
    _require_manager(db, organization_id, user.id)
    limit = max(1, min(limit, 100))
    rows = db.scalars(select(AuditLog).where(
        AuditLog.organization_id == organization_id)
        .order_by(AuditLog.created_at.desc()).limit(limit)).all()
    return [{"id": row.id, "actor_user_id": row.actor_user_id,
        "action": row.action, "target_user_id": row.target_user_id,
        "details": row.details, "created_at": row.created_at} for row in rows]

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
    _audit(db, organization_id, user.id, "workspace.created", None,
        json.dumps({"workspace_id": workspace.id}))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Could not create workspace")
    return WorkspaceResponse(id=workspace.id, organization_id=organization_id,
        name=workspace.name, slug=workspace.slug, role="admin")
