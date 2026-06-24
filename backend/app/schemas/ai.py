import uuid
from pydantic import BaseModel


class ImproveTextRequest(BaseModel):
    text: str
    instruction: str


class SuggestDescriptionRequest(BaseModel):
    finding_id: uuid.UUID


class SuggestImpactRequest(BaseModel):
    finding_id: uuid.UUID


class SuggestRemediationRequest(BaseModel):
    finding_id: uuid.UUID


class ExecSummaryRequest(BaseModel):
    project_id: uuid.UUID


class RewriteRequest(BaseModel):
    text: str
    audience: str


class AIResponse(BaseModel):
    result: str
