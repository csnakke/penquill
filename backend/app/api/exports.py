import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models.project import Project
from app.models.report_template import ReportTemplate
from app.models.export_log import ExportLog
from app.models.user import User

router = APIRouter()


def do_export(project_id: uuid.UUID, payload: dict[str, Any], db: Session) -> Response:
    """Perform report export and return bytes response."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    fmt = payload.get("format", "docx")
    template_id = payload.get("template_id")

    template = None
    if template_id:
        template = db.query(ReportTemplate).filter(
            ReportTemplate.id == uuid.UUID(str(template_id))
        ).first()
        if not template:
            raise HTTPException(status_code=404, detail="Report template not found")
    else:
        # Use project default
        if fmt == "docx" and project.default_docx_template_id:
            template = db.query(ReportTemplate).filter(
                ReportTemplate.id == project.default_docx_template_id
            ).first()
        elif fmt == "pdf" and project.default_pdf_template_id:
            template = db.query(ReportTemplate).filter(
                ReportTemplate.id == project.default_pdf_template_id
            ).first()

    if not template:
        raise HTTPException(status_code=400, detail="No template specified or configured")

    if template.format != fmt:
        raise HTTPException(
            status_code=400,
            detail=f"Template '{template.name}' is a {template.format.upper()} template and cannot be used to export {fmt.upper()}. Please select a {fmt.upper()} template."
        )

    if fmt == "docx":
        from app.exporters.docx_exporter import DocxExporter
        exporter = DocxExporter(template)
        content = exporter.render(project_id, db)
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        filename = f"report_{project_id}.docx"
    elif fmt == "pdf":
        from app.exporters.pdf_exporter import PdfExporter
        exporter = PdfExporter(template)
        content = exporter.render(project_id, db)
        media_type = "application/pdf"
        filename = f"report_{project_id}.pdf"
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {fmt}")

    # Log export
    log = ExportLog(
        project_id=project_id,
        template_id=template.id if template else None,
        template_version=template.version if template else None,
        format=fmt,
        filename=filename,
        file_size_bytes=len(content),
    )
    db.add(log)
    db.commit()

    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/projects/{project_id}/export")
def export_endpoint(
    project_id: uuid.UUID,
    payload: dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    return do_export(project_id=project_id, payload=payload, db=db)
