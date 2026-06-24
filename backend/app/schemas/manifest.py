from typing import Any, Optional
from pydantic import BaseModel


class ManifestField(BaseModel):
    id: str
    label: str
    type: str
    required: bool = False
    options: list[str] = []
    columns: list[Any] = []


class TemplateManifest(BaseModel):
    name: str
    description: Optional[str] = None
    version: str
    format: str
    template_file: str
    custom_project_fields: list[ManifestField]
    custom_finding_fields: list[ManifestField]
    severity_scheme: list[str] = []
