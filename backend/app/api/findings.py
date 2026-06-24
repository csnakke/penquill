import re
import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

# Strip inline images when syncing to the library so project screenshots don't pollute templates
_IMG_TAG_RE = re.compile(r'<img\b[^>]*>', re.IGNORECASE)

def _strip_images(value: Any) -> Any:
    if isinstance(value, str):
        return _IMG_TAG_RE.sub('', value)
    return value

from app.deps import get_db, get_current_user
from app.models.finding import Finding
from app.models.finding_template import FindingTemplate
from app.models.project import Project
from app.models.user import User
from app.schemas.finding import FindingCreate, FindingUpdate, FindingOut

router = APIRouter()

# Fields that are shared between Finding and FindingTemplate and sync bidirectionally.
# Screenshots (assets), status, and order_index are project-specific and excluded.
SYNC_FIELDS = [
    "title", "severity", "cvss_vector", "cvss_score", "cvss_version",
    "description", "impact", "steps_to_reproduce", "recommendation",
    "references", "affected_assets", "custom_fields",
]


def _sync_finding_to_template(finding: Finding, db: Session) -> None:
    """Push shared fields from a project finding to its linked library template.
    Inline images are stripped so project screenshots don't pollute the library."""
    if not finding.template_id:
        return
    template = db.query(FindingTemplate).filter(FindingTemplate.id == finding.template_id).first()
    if template:
        for f in SYNC_FIELDS:
            setattr(template, f, _strip_images(getattr(finding, f, None)))


def _sync_template_to_findings(template: FindingTemplate, db: Session) -> None:
    """Push shared fields from a library template to all linked project findings."""
    findings = db.query(Finding).filter(Finding.template_id == template.id).all()
    for finding in findings:
        for f in SYNC_FIELDS:
            setattr(finding, f, getattr(template, f, None))


@router.post("/projects/{project_id}/findings", response_model=FindingOut, status_code=201)
def create_finding(
    project_id: uuid.UUID,
    payload: FindingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FindingOut:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    data = payload.model_dump(exclude_none=False)
    template_id = data.get("template_id")

    if template_id:
        # Verify the template exists
        template = db.query(FindingTemplate).filter(FindingTemplate.id == template_id).first()
        if not template:
            raise HTTPException(status_code=404, detail="Finding template not found")
    else:
        # No template selected — auto-create a library entry so the finding is always linked
        library_data = {f: data.get(f) for f in SYNC_FIELDS}
        library_data["status"] = data.get("status", "draft")
        template = FindingTemplate(**library_data)
        db.add(template)
        db.flush()  # get template.id before creating finding
        data["template_id"] = template.id

    finding = Finding(project_id=project_id, **data)
    db.add(finding)
    db.commit()
    db.refresh(finding)
    return FindingOut.model_validate(finding)


@router.get("/findings/{finding_id}", response_model=FindingOut)
@router.get("/projects/{project_id}/findings/{finding_id}", response_model=FindingOut)
def get_finding(
    finding_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project_id: uuid.UUID | None = None,
) -> FindingOut:
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    return FindingOut.model_validate(finding)


@router.patch("/findings/{finding_id}", response_model=FindingOut)
@router.patch("/projects/{project_id}/findings/{finding_id}", response_model=FindingOut)
def update_finding(
    finding_id: uuid.UUID,
    payload: FindingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project_id: uuid.UUID | None = None,
) -> FindingOut:
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(finding, field, value)
    # Sync shared content back to the linked library template
    _sync_finding_to_template(finding, db)
    db.commit()
    db.refresh(finding)
    return FindingOut.model_validate(finding)


@router.delete("/findings/{finding_id}", status_code=status.HTTP_204_NO_CONTENT)
@router.delete("/projects/{project_id}/findings/{finding_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_finding(
    finding_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    project_id: uuid.UUID | None = None,
) -> None:
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    db.delete(finding)
    db.commit()


@router.post("/projects/{project_id}/findings/reorder", status_code=status.HTTP_204_NO_CONTENT)
def reorder_findings(
    project_id: uuid.UUID,
    payload: dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    ordered_ids: list = payload.get("ordered_ids", [])
    for idx, fid in enumerate(ordered_ids):
        finding = db.query(Finding).filter(
            Finding.id == uuid.UUID(str(fid)),
            Finding.project_id == project_id,
        ).first()
        if finding:
            finding.order_index = idx
    db.commit()
