import uuid
from datetime import date, datetime
from typing import Any, Optional
from pydantic import BaseModel


class ProjectCreate(BaseModel):
    name: str
    client_name: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    scope: Optional[str] = None
    executive_summary: Optional[str] = None
    methodology: Optional[str] = None
    status: Optional[str] = "draft"
    default_docx_template_id: Optional[uuid.UUID] = None
    default_pdf_template_id: Optional[uuid.UUID] = None
    custom_fields: Optional[dict[str, Any]] = {}


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    client_name: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    scope: Optional[str] = None
    executive_summary: Optional[str] = None
    methodology: Optional[str] = None
    status: Optional[str] = None
    default_docx_template_id: Optional[uuid.UUID] = None
    default_pdf_template_id: Optional[uuid.UUID] = None
    custom_fields: Optional[dict[str, Any]] = None


class ProjectOut(BaseModel):
    id: uuid.UUID
    name: str
    client_name: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: str
    scope: Optional[str] = None
    executive_summary: Optional[str] = None
    methodology: Optional[str] = None
    default_docx_template_id: Optional[uuid.UUID] = None
    default_pdf_template_id: Optional[uuid.UUID] = None
    custom_fields: dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime
    findings_count: int = 0

    model_config = {"from_attributes": True}
