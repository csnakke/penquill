import uuid
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel


class FindingTemplateCreate(BaseModel):
    title: str
    severity: str
    cvss_vector: Optional[str] = None
    cvss_score: Optional[float] = None
    cvss_version: Optional[str] = "3.1"
    description: Optional[str] = None
    impact: Optional[str] = None
    steps_to_reproduce: Optional[str] = None
    recommendation: Optional[str] = None
    references: Optional[str] = None
    affected_assets: Optional[list[str]] = None
    status: Optional[str] = "vulnerable"
    order_index: Optional[int] = 0
    custom_fields: Optional[dict[str, Any]] = {}
    tags: Optional[list[str]] = None


class FindingTemplateUpdate(BaseModel):
    title: Optional[str] = None
    severity: Optional[str] = None
    cvss_vector: Optional[str] = None
    cvss_score: Optional[float] = None
    cvss_version: Optional[str] = None
    description: Optional[str] = None
    impact: Optional[str] = None
    steps_to_reproduce: Optional[str] = None
    recommendation: Optional[str] = None
    references: Optional[str] = None
    affected_assets: Optional[list[str]] = None
    status: Optional[str] = None
    order_index: Optional[int] = None
    custom_fields: Optional[dict[str, Any]] = None
    tags: Optional[list[str]] = None


class FindingTemplateOut(BaseModel):
    id: uuid.UUID
    title: str
    severity: str
    cvss_vector: Optional[str] = None
    cvss_score: Optional[float] = None
    cvss_version: str = "3.1"
    description: Optional[str] = None
    impact: Optional[str] = None
    steps_to_reproduce: Optional[str] = None
    recommendation: Optional[str] = None
    references: Optional[str] = None
    affected_assets: Optional[list[str]] = None
    status: str
    order_index: int
    custom_fields: dict[str, Any] = {}
    tags: Optional[list[str]] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
