import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class ExportLogOut(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    template_id: Optional[uuid.UUID] = None
    template_version: Optional[str] = None
    format: str
    filename: str
    file_size_bytes: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}
