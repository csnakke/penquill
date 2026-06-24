from fastapi import APIRouter

from app.api import auth, projects, findings, finding_templates, report_templates
from app.api import assets, exports, ai, cvss, branding, settings as settings_api

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(findings.router, tags=["findings"])
api_router.include_router(finding_templates.router, prefix="/finding-templates", tags=["finding-templates"])
api_router.include_router(report_templates.router, prefix="/report-templates", tags=["report-templates"])
api_router.include_router(assets.router, prefix="/assets", tags=["assets"])
api_router.include_router(exports.router, tags=["exports"])
api_router.include_router(branding.router, tags=["branding"])
api_router.include_router(ai.router, prefix="/ai", tags=["ai"])
api_router.include_router(cvss.router, prefix="/cvss", tags=["cvss"])
api_router.include_router(settings_api.router, prefix="/settings", tags=["settings"])
