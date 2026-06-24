import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user, get_settings_dep
from app.config import Settings
from app.models.finding import Finding
from app.models.project import Project
from app.models.user import User
from app.schemas.ai import (
    ImproveTextRequest,
    SuggestDescriptionRequest,
    SuggestImpactRequest,
    SuggestRemediationRequest,
    ExecSummaryRequest,
    RewriteRequest,
    AIResponse,
)
from app.services.ai.factory import get_ai_provider
from app.services.ai import prompts

router = APIRouter()


async def _call_ai(prompt: str, settings: Settings) -> str:
    provider = get_ai_provider(settings)
    return await provider.complete(prompt)


@router.post("/improve-text", response_model=AIResponse)
async def improve_text(
    payload: ImproveTextRequest,
    current_user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings_dep),
) -> AIResponse:
    prompt = prompts.IMPROVE_TEXT.format(text=payload.text, instruction=payload.instruction)
    result = await _call_ai(prompt, settings)
    return AIResponse(result=result)


@router.post("/suggest-description", response_model=AIResponse)
async def suggest_description(
    payload: SuggestDescriptionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings_dep),
) -> AIResponse:
    finding = db.query(Finding).filter(Finding.id == payload.finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    prompt = prompts.SUGGEST_DESCRIPTION.format(
        title=finding.title,
        severity=finding.severity,
        affected_assets=", ".join(finding.affected_assets or []),
    )
    result = await _call_ai(prompt, settings)
    return AIResponse(result=result)


@router.post("/suggest-impact", response_model=AIResponse)
async def suggest_impact(
    payload: SuggestImpactRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings_dep),
) -> AIResponse:
    finding = db.query(Finding).filter(Finding.id == payload.finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    prompt = prompts.SUGGEST_IMPACT.format(
        title=finding.title,
        severity=finding.severity,
        description=finding.description or "",
    )
    result = await _call_ai(prompt, settings)
    return AIResponse(result=result)


@router.post("/suggest-remediation", response_model=AIResponse)
async def suggest_remediation(
    payload: SuggestRemediationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings_dep),
) -> AIResponse:
    finding = db.query(Finding).filter(Finding.id == payload.finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    prompt = prompts.SUGGEST_REMEDIATION.format(
        title=finding.title,
        severity=finding.severity,
        description=finding.description or "",
    )
    result = await _call_ai(prompt, settings)
    return AIResponse(result=result)


@router.post("/exec-summary", response_model=AIResponse)
async def exec_summary(
    payload: ExecSummaryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings_dep),
) -> AIResponse:
    project = db.query(Project).filter(Project.id == payload.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    findings = db.query(Finding).filter(Finding.project_id == project.id).all()
    findings_summary = "\n".join(
        f"- [{f.severity.upper()}] {f.title}" for f in findings
    )
    prompt = prompts.EXEC_SUMMARY.format(
        project_name=project.name,
        client_name=project.client_name or "the client",
        findings_summary=findings_summary,
    )
    result = await _call_ai(prompt, settings)
    return AIResponse(result=result)


@router.post("/rewrite", response_model=AIResponse)
async def rewrite(
    payload: RewriteRequest,
    current_user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings_dep),
) -> AIResponse:
    prompt = prompts.REWRITE.format(text=payload.text, audience=payload.audience)
    result = await _call_ai(prompt, settings)
    return AIResponse(result=result)
