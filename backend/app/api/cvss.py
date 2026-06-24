from fastapi import APIRouter, HTTPException

from app.schemas.cvss import CVSSRequest, CVSSResponse
from app.services.cvss_service import parse_vector, calculate_score, score_to_severity

router = APIRouter()


@router.post("/calculate", response_model=CVSSResponse)
def calculate_cvss(payload: CVSSRequest) -> CVSSResponse:
    """Calculate CVSS v3.1 score from a vector string."""
    try:
        metrics = parse_vector(payload.vector)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    score = calculate_score(metrics)
    severity = score_to_severity(score)
    return CVSSResponse(score=score, severity=severity, metrics=metrics)
