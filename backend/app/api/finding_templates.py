import json
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models.finding import Finding
from app.models.finding_template import FindingTemplate
from app.models.user import User
from app.schemas.finding_template import (
    FindingTemplateCreate,
    FindingTemplateUpdate,
    FindingTemplateOut,
)

router = APIRouter()

SYNC_FIELDS = [
    "title", "severity", "cvss_vector", "cvss_score", "cvss_version",
    "description", "impact", "steps_to_reproduce", "recommendation",
    "references", "affected_assets", "custom_fields",
]

EXPORT_FIELDS = [
    "title", "severity", "cvss_vector", "cvss_score", "cvss_version",
    "description", "impact", "steps_to_reproduce", "recommendation",
    "references", "affected_assets", "custom_fields", "tags",
]


@router.get("", response_model=list[FindingTemplateOut])
def list_templates(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[FindingTemplateOut]:
    templates = db.query(FindingTemplate).order_by(FindingTemplate.title).all()
    return [FindingTemplateOut.model_validate(t) for t in templates]


@router.get("/export")
def export_templates(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> JSONResponse:
    """Export all findings library entries as a downloadable JSON file."""
    templates = db.query(FindingTemplate).order_by(FindingTemplate.title).all()
    findings_data = []
    for t in templates:
        entry: dict[str, Any] = {}
        for f in EXPORT_FIELDS:
            val = getattr(t, f, None)
            # Convert Decimal/numeric to float for JSON serialisation
            if val is not None and hasattr(val, "__float__"):
                val = float(val)
            entry[f] = val
        findings_data.append(entry)

    payload = {
        "version": "1",
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "count": len(findings_data),
        "findings": findings_data,
    }
    return JSONResponse(
        content=payload,
        headers={
            "Content-Disposition": 'attachment; filename="findings_library.json"',
        },
    )


@router.post("/import")
def import_templates(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Import findings library from a JSON file. Skips entries whose title already exists."""
    try:
        raw = file.file.read()
        data = json.loads(raw)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON file")

    findings = data.get("findings")
    if not isinstance(findings, list):
        raise HTTPException(status_code=400, detail="JSON must contain a 'findings' list")

    existing_titles = {
        t.title.lower()
        for t in db.query(FindingTemplate.title).all()
    }

    created, skipped = 0, 0
    for entry in findings:
        title = entry.get("title", "").strip()
        if not title:
            skipped += 1
            continue
        if title.lower() in existing_titles:
            skipped += 1
            continue

        template_data = {f: entry.get(f) for f in EXPORT_FIELDS if f in entry}
        template_data.setdefault("severity", "high")
        db.add(FindingTemplate(**template_data))
        existing_titles.add(title.lower())
        created += 1

    db.commit()
    return {"created": created, "skipped": skipped, "total": len(findings)}


@router.post("", response_model=FindingTemplateOut, status_code=status.HTTP_201_CREATED)
def create_template(
    payload: FindingTemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FindingTemplateOut:
    template = FindingTemplate(**payload.model_dump(exclude_none=False))
    db.add(template)
    db.commit()
    db.refresh(template)
    return FindingTemplateOut.model_validate(template)


@router.get("/{template_id}", response_model=FindingTemplateOut)
def get_template(
    template_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FindingTemplateOut:
    template = db.query(FindingTemplate).filter(FindingTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Finding template not found")
    return FindingTemplateOut.model_validate(template)


@router.patch("/{template_id}", response_model=FindingTemplateOut)
def update_template(
    template_id: uuid.UUID,
    payload: FindingTemplateUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FindingTemplateOut:
    template = db.query(FindingTemplate).filter(FindingTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Finding template not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(template, field, value)
    linked = db.query(Finding).filter(Finding.template_id == template_id).all()
    for finding in linked:
        for f in SYNC_FIELDS:
            setattr(finding, f, getattr(template, f, None))
    db.commit()
    db.refresh(template)
    return FindingTemplateOut.model_validate(template)


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(
    template_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    template = db.query(FindingTemplate).filter(FindingTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Finding template not found")
    db.delete(template)
    db.commit()
