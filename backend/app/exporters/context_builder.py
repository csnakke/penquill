"""
Builds the unified Jinja2/docxtpl context dict from project, findings, branding, and template data.
All variables produced here are available in both DOCX and PDF templates.
"""
from __future__ import annotations

import os
import re
from datetime import date, datetime, timezone
from typing import Any, Optional

from app.models.project import Project
from app.models.finding import Finding
from app.models.branding import Branding
from app.models.report_template import ReportTemplate
from app.services.markdown_service import markdown_to_html

# Block-level and line-break tags that should become newlines when stripped
_BLOCK_TAG_RE = re.compile(r"<(?:br\s*/?|/p|/div|/li|/tr|/h[1-6])[^>]*>", re.IGNORECASE)
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_MULTI_NEWLINE_RE = re.compile(r"\n{3,}")


def _strip_html(text: str) -> str:
    """Strip HTML tags so plain-text context values are safe in OOXML <w:t> nodes.

    Block-level closing tags and <br> are converted to newlines so that
    multi-line content (e.g. a list of references separated by <br>) keeps
    its line breaks instead of running together.
    """
    if not text:
        return text
    # Replace block/line-break tags with a newline before removing all other tags
    text = _BLOCK_TAG_RE.sub("\n", text)
    text = _HTML_TAG_RE.sub("", text)
    # Unescape common HTML entities
    text = (
        text.replace("&amp;", "&")
            .replace("&lt;", "<")
            .replace("&gt;", ">")
            .replace("&quot;", '"')
            .replace("&#39;", "'")
            .replace("&nbsp;", " ")
    )
    # Collapse runs of 3+ newlines to 2
    text = _MULTI_NEWLINE_RE.sub("\n\n", text)
    return text.strip()


SEVERITY_COLORS = {
    "critical": "#dc2626",
    "high": "#ea580c",
    "medium": "#ca8a04",
    "low": "#16a34a",
    "info": "#0284c7",
}


def _severity_order(severity: str) -> int:
    return {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}.get(severity.lower(), 99)


def _finding_to_dict(finding: Finding) -> dict[str, Any]:
    # Raw DB values may contain HTML from the rich-text editor.
    # Provide stripped plain-text versions for DOCX <w:t> nodes,
    # and the original HTML for PDF templates (via _html fields).
    raw_description = finding.description or ""
    raw_impact = finding.impact or ""
    raw_steps = finding.steps_to_reproduce or ""
    raw_recommendation = finding.recommendation or ""
    raw_references = finding.references or ""

    return {
        "id": str(finding.id),
        "title": _strip_html(finding.title),
        "severity": finding.severity,
        "severity_label": finding.severity.capitalize(),
        "severity_upper": finding.severity.upper(),
        "severity_color": SEVERITY_COLORS.get(finding.severity.lower(), "#6b7280"),
        "cvss_score": float(finding.cvss_score) if finding.cvss_score is not None else None,
        "cvss_vector": finding.cvss_vector or "",
        "cvss_version": finding.cvss_version or "",
        # Plain text (HTML tags stripped) — safe for DOCX <w:t> and simple PDF text
        "description": _strip_html(raw_description),
        "impact": _strip_html(raw_impact),
        "steps_to_reproduce": _strip_html(raw_steps),
        "recommendation": _strip_html(raw_recommendation),
        "references": _strip_html(raw_references),
        # HTML versions for PDF templates that render rich content
        "description_html": markdown_to_html(raw_description),
        "impact_html": markdown_to_html(raw_impact),
        "steps_to_reproduce_html": markdown_to_html(raw_steps),
        "recommendation_html": markdown_to_html(raw_recommendation),
        "references_html": markdown_to_html(raw_references),
        "affected_assets": finding.affected_assets or [],
        # Dot-notation aliases used by some templates (e.g. finding.affected.assets)
        "affected": {"assets": ", ".join(finding.affected_assets or [])},
        "status": finding.status,
        "order_index": finding.order_index,
        "custom_fields": finding.custom_fields or {},
        "custom": finding.custom_fields or {},
        "screenshots": [],  # populated by the exporter from assets
    }


def build_context(
    project: Project,
    findings: list[Finding],
    branding: Optional[Branding],
    template: ReportTemplate,
) -> dict[str, Any]:
    """
    Build the unified template context dict.

    Variables available in templates:
    - project.*          — all project fields
    - findings           — list of finding dicts (sorted by severity then order_index)
    - findings_by_severity — dict grouping findings
    - severity_counts    — dict with counts per severity
    - branding.*         — branding fields (or defaults)
    - template.*         — template metadata
    - report_date        — ISO date string of today
    - report_datetime    — ISO datetime string now
    - total_findings     — total count
    - critical_count, high_count, medium_count, low_count, info_count
    """
    # Sort findings: by severity (critical→info), then by CVSS score descending within each severity
    sorted_findings = sorted(
        findings,
        key=lambda f: (_severity_order(f.severity), -(float(f.cvss_score) if f.cvss_score is not None else 0.0)),
    )
    finding_dicts = [_finding_to_dict(f) for f in sorted_findings]

    # Groupings
    findings_by_severity: dict[str, list] = {
        "critical": [],
        "high": [],
        "medium": [],
        "low": [],
        "info": [],
    }
    for fd in finding_dicts:
        sev = fd["severity"].lower()
        if sev in findings_by_severity:
            findings_by_severity[sev].append(fd)

    severity_counts = {k: len(v) for k, v in findings_by_severity.items()}

    # Project fields
    raw_scope = project.scope or ""
    raw_exec_summary = project.executive_summary or ""
    raw_methodology = project.methodology or ""
    project_ctx = {
        "id": str(project.id),
        "name": _strip_html(project.name),
        "client_name": _strip_html(project.client_name or ""),
        "start_date": project.start_date.isoformat() if project.start_date else "",
        "end_date": project.end_date.isoformat() if project.end_date else "",
        "status": project.status,
        # Plain text (HTML stripped) — safe for DOCX <w:t>
        "scope": _strip_html(raw_scope),
        "executive_summary": _strip_html(raw_exec_summary),
        "methodology": _strip_html(raw_methodology),
        # HTML versions for PDF templates
        "scope_html": markdown_to_html(raw_scope),
        "executive_summary_html": markdown_to_html(raw_exec_summary),
        "methodology_html": markdown_to_html(raw_methodology),
        "custom_fields": project.custom_fields or {},
        "custom": project.custom_fields or {},
    }

    # Branding (with fallback defaults)
    branding_ctx = {
        "primary_color": "#1a3a5c",
        "secondary_color": "#4a90a4",
        "footer_text": "",
        "classification": "",
        "header_text": "",
        "logo_path": "",
    }
    if branding:
        branding_ctx.update({
            "primary_color": branding.primary_color or "#1a3a5c",
            "secondary_color": branding.secondary_color or "#4a90a4",
            "footer_text": branding.footer_text or "",
            "classification": branding.classification or "",
            "header_text": branding.header_text or "",
        })
        if branding.logo_asset and os.path.exists(branding.logo_asset.path):
            branding_ctx["logo_path"] = branding.logo_asset.path

    # Template metadata
    template_ctx = {
        "id": str(template.id),
        "name": template.name,
        "format": template.format,
        "version": template.version,
    }

    now = datetime.now(timezone.utc)
    today = date.today()

    return {
        "project": project_ctx,
        "findings": finding_dicts,
        "findings_by_severity": findings_by_severity,
        "severity_counts": severity_counts,
        "branding": branding_ctx,
        "template": template_ctx,
        "report_date": today.isoformat(),
        "report_datetime": now.isoformat(),
        "total_findings": len(finding_dicts),
        "critical_count": severity_counts["critical"],
        "high_count": severity_counts["high"],
        "medium_count": severity_counts["medium"],
        "low_count": severity_counts["low"],
        "info_count": severity_counts["info"],
        "counts": {
            "critical": severity_counts["critical"],
            "high": severity_counts["high"],
            "medium": severity_counts["medium"],
            "low": severity_counts["low"],
            "info": severity_counts["info"],
            "total": len(finding_dicts),
        },
        "now": now.strftime("%B %d, %Y"),
        # Flatten project fields to top-level for convenience in templates
        "project_name": _strip_html(project.name),
        "client_name": _strip_html(project.client_name or ""),
        "report_title": f"Penetration Test Report — {_strip_html(project.name)}",
    }
