import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, computed_field


class AssetOut(BaseModel):
    id: uuid.UUID
    filename: str
    path: str
    mime_type: Optional[str] = None
    size_bytes: Optional[int] = None
    finding_id: Optional[uuid.UUID] = None
    project_id: Optional[uuid.UUID] = None
    caption: Optional[str] = None
    created_at: datetime

    @computed_field
    @property
    def url(self) -> str:
        return f"/api/v1/assets/{self.id}"

    model_config = {"from_attributes": True}
