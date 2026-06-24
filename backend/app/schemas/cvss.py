from pydantic import BaseModel


class CVSSRequest(BaseModel):
    vector: str


class CVSSResponse(BaseModel):
    score: float
    severity: str
    metrics: dict
