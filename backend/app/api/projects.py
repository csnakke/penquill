import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models.project import Project
from app.models.finding import Finding
from app.models.branding import Branding
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectOut
from app.schemas.finding import FindingOut
from app.schemas.branding import BrandingCreate, BrandingUpdate, BrandingOut
from app.schemas.export_log import ExportLogOut

router = APIRouter()


def _project_out(project: Project, db: Session) -> ProjectOut:
    count = db.query(Finding).filter(Finding.project_id == project.id).count()
    data = ProjectOut.model_validate(project)
    data.findings_count = count
    return data


@router.get("", response_model=list[ProjectOut])
def list_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ProjectOut]:
    projects = db.query(Project).order_by(Project.created_at.desc()).all()
    return [_project_out(p, db) for p in projects]


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProjectOut:
    project = Project(**payload.model_dump(exclude_none=False))
    db.add(project)
    db.commit()
    db.refresh(project)
    return _project_out(project, db)


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProjectOut:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return _project_out(project, db)


@router.patch("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: uuid.UUID,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProjectOut:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return _project_out(project, db)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(project)
    db.commit()


@router.get("/{project_id}/findings", response_model=list[FindingOut])
def list_project_findings(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[FindingOut]:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    findings = (
        db.query(Finding)
        .filter(Finding.project_id == project_id)
        .order_by(Finding.order_index, Finding.created_at)
        .all()
    )
    return [FindingOut.model_validate(f) for f in findings]


@router.get("/{project_id}/branding", response_model=BrandingOut)
def get_branding(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BrandingOut:
    branding = db.query(Branding).filter(Branding.project_id == project_id).first()
    if not branding:
        raise HTTPException(status_code=404, detail="Branding not found")
    return BrandingOut.model_validate(branding)


@router.put("/{project_id}/branding", response_model=BrandingOut)
def upsert_branding(
    project_id: uuid.UUID,
    payload: BrandingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BrandingOut:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    branding = db.query(Branding).filter(Branding.project_id == project_id).first()
    if branding is None:
        branding = Branding(project_id=project_id)
        db.add(branding)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(branding, field, value)
    db.commit()
    db.refresh(branding)
    return BrandingOut.model_validate(branding)


@router.post("/{project_id}/export")
def export_project(
    project_id: uuid.UUID,
    payload: dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    from app.api.exports import do_export
    return do_export(project_id=project_id, payload=payload, db=db)


@router.get("/{project_id}/export-logs", response_model=list[ExportLogOut])
def list_export_logs(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ExportLogOut]:
    from app.models.export_log import ExportLog
    logs = (
        db.query(ExportLog)
        .filter(ExportLog.project_id == project_id)
        .order_by(ExportLog.created_at.desc())
        .all()
    )
    return [ExportLogOut.model_validate(log) for log in logs]
