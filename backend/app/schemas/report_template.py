import uuid
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel


class ReportTemplateOut(BaseModel):
    id: uuid.UUID
    name: str
    format: str
    version: str
    path: str
    manifest: dict[str, Any]
    is_builtin: bool
    is_active: bool
    preview_image_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TemplateValidateResponse(BaseModel):
    ok: bool
    errors: list[str]
