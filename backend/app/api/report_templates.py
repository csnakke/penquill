import io
import uuid
import zipfile
from pathlib import Path

import yaml
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.deps import get_db, get_current_user
from app.models.user import User
from app.models.report_template import ReportTemplate
from app.schemas.report_template import ReportTemplateOut, TemplateValidateResponse
from app.services.template_service import upload_template, validate_template

REFERENCE_DOCX = (
    Path(__file__).parent.parent
    / "templates_builtin"
    / "docx"
    / "reference"
    / "reference_template.docx"
)

PDF_STARTER_DIR = (
    Path(__file__).parent.parent
    / "templates_builtin"
    / "pdf"
    / "reference"
)

router = APIRouter()


@router.get("", response_model=list[ReportTemplateOut])
def list_report_templates(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ReportTemplateOut]:
    templates = (
        db.query(ReportTemplate)
        .filter(ReportTemplate.is_active == True)
        .order_by(ReportTemplate.name)
        .all()
    )
    return [ReportTemplateOut.model_validate(t) for t in templates]


@router.post("/upload", response_model=ReportTemplateOut, status_code=status.HTTP_201_CREATED)
async def upload_report_template(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ReportTemplateOut:
    """Upload a .zip template package."""
    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip files are accepted")
    template = await upload_template(file, db)
    return ReportTemplateOut.model_validate(template)


@router.get("/reference-download")
def download_reference_template() -> FileResponse:
    """Download the global placeholder cheat-sheet DOCX."""
    if not REFERENCE_DOCX.exists():
        raise HTTPException(status_code=404, detail="Reference template not found")
    return FileResponse(
        str(REFERENCE_DOCX),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename="penquill_reference_template.docx",
    )


@router.get("/pdf-starter-download")
def download_pdf_starter() -> StreamingResponse:
    """Download a ready-to-edit PDF template starter package as a .zip."""
    if not PDF_STARTER_DIR.is_dir():
        raise HTTPException(status_code=404, detail="PDF starter template not found")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in PDF_STARTER_DIR.iterdir():
            if f.is_file() and f.suffix in (".html", ".css", ".yaml", ".yml", ".md"):
                zf.write(f, f.name)
    buf.seek(0)

    return StreamingResponse(
        buf,
        media_type="application/zip",
        headers={"Content-Disposition": 'attachment; filename="pdf_template_starter.zip"'},
    )



@router.get("/{template_id}", response_model=ReportTemplateOut)
def get_report_template(
    template_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ReportTemplateOut:
    template = db.query(ReportTemplate).filter(ReportTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Report template not found")
    return ReportTemplateOut.model_validate(template)


@router.get("/{template_id}/preview")
def get_template_preview(
    template_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FileResponse:
    template = db.query(ReportTemplate).filter(ReportTemplate.id == template_id).first()
    if not template or not template.preview_image_path:
        raise HTTPException(status_code=404, detail="Preview not available")
    return FileResponse(template.preview_image_path, media_type="image/png")


@router.get("/{template_id}/download-template")
def download_template_file(
    template_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> FileResponse:
    """Download the actual template file (with placeholders) for the given template."""
    template = db.query(ReportTemplate).filter(ReportTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Report template not found")

    template_filename = template.manifest.get("template_file", "template.docx")
    template_path = Path(template.path) / template_filename
    if not template_path.exists():
        raise HTTPException(status_code=404, detail="Template file not found on disk")

    if template.format == "docx":
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    else:
        media_type = "text/html"

    safe_name = template.name.replace(" ", "_")
    return FileResponse(
        str(template_path),
        media_type=media_type,
        filename=f"{safe_name}_template.{template.format if template.format != 'docx' else 'docx'}",
    )


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_report_template(
    template_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    template = db.query(ReportTemplate).filter(ReportTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Report template not found")
    if template.is_builtin:
        raise HTTPException(status_code=400, detail="Cannot delete built-in templates")
    template.is_active = False
    db.commit()


@router.post("/{template_id}/validate", response_model=TemplateValidateResponse)
def validate_report_template(
    template_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TemplateValidateResponse:
    template = db.query(ReportTemplate).filter(ReportTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Report template not found")
    ok, errors = validate_template(template.path)
    return TemplateValidateResponse(ok=ok, errors=errors)
