import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class BrandingCreate(BaseModel):
    project_id: uuid.UUID
    logo_asset_id: Optional[uuid.UUID] = None
    primary_color: Optional[str] = "#1a3a5c"
    secondary_color: Optional[str] = "#4a90a4"
    footer_text: Optional[str] = None
    classification: Optional[str] = None
    header_text: Optional[str] = None


class BrandingUpdate(BaseModel):
    logo_asset_id: Optional[uuid.UUID] = None
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    footer_text: Optional[str] = None
    classification: Optional[str] = None
    header_text: Optional[str] = None


class BrandingOut(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    logo_asset_id: Optional[uuid.UUID] = None
    primary_color: str
    secondary_color: str
    footer_text: Optional[str] = None
    classification: Optional[str] = None
    header_text: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
