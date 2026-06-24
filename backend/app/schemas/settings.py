import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class AppSettingsOut(BaseModel):
    id: uuid.UUID
    ai_provider: str
    ai_model_claude: str
    ai_model_openai: str
    updated_at: datetime

    model_config = {"from_attributes": True}


class AppSettingsUpdate(BaseModel):
    ai_provider: Optional[str] = None
    ai_model_claude: Optional[str] = None
    ai_model_openai: Optional[str] = None
