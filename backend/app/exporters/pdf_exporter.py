"""PDF report exporter using Jinja2 + WeasyPrint."""
from __future__ import annotations

import os
import re
import uuid

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup
from sqlalchemy.orm import Session
from weasyprint import HTML, CSS

from app.exporters.base import ExporterBase
from app.exporters.context_builder import build_context
from app.exporters.helpers.image_handler import image_to_base64
from app.models.asset import Asset
from app.models.finding import Finding
from app.models.project import Project
from app.models.branding import Branding
from app.services.markdown_service import markdown_to_html

# Matches /api/v1/assets/{uuid} or http(s)://host/api/v1/assets/{uuid} in src attributes
_ASSET_SRC_RE = re.compile(
    r'src="(?:https?://[^"]*)?/api/v[^/]*/assets/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"',
    re.IGNORECASE,
)


def _inline_asset_images(html: str, db: Session) -> str:
    """Replace /api/v1/assets/{uuid} src URLs with base64 data URLs for WeasyPrint."""
    def _replace(m: re.Match) -> str:
        try:
            asset = db.query(Asset).filter(Asset.id == uuid.UUID(m.group(1))).first()
            if asset and os.path.exists(asset.path):
                return f'src="{image_to_base64(asset.path)}"'
        except Exception:
            pass
        return m.group(0)

    return _ASSET_SRC_RE.sub(_replace, html)


class PdfExporter(ExporterBase):
    """Renders a PDF report from a Jinja2 HTML template using WeasyPrint."""

    def render(self, project_id: uuid.UUID, db: Session) -> bytes:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise ValueError(f"Project {project_id} not found")

        findings = (
            db.query(Finding)
            .filter(Finding.project_id == project_id)
            .order_by(Finding.order_index)
            .all()
        )
        branding = db.query(Branding).filter(Branding.project_id == project_id).first()

        context = build_context(project, findings, branding, self.template)

        # Inject screenshots into each finding dict (finding_id-linked image assets)
        finding_id_map = {str(f.id): f for f in findings}
        for fd in context["findings"]:
            assets = (
                db.query(Asset)
                .filter(
                    Asset.finding_id == finding_id_map[fd["id"]].id,
                    Asset.mime_type.like("image/%"),
                )
                .all()
            )
            fd["screenshots"] = [
                {
                    "base64": image_to_base64(a.path) if os.path.exists(a.path) else None,
                    "caption": a.caption or "",
                }
                for a in assets
                if os.path.exists(a.path)
            ]

        # Resolve logo: set branding.logo to base64 data URL for HTML embedding
        logo_path = context["branding"].get("logo_path", "")
        if logo_path and os.path.exists(logo_path):
            b64 = image_to_base64(logo_path)
            ext = os.path.splitext(logo_path)[1].lstrip(".").lower() or "png"
            mime = "image/png" if ext == "png" else f"image/{ext}"
            context["branding"]["logo"] = f"data:{mime};base64,{b64}"
        else:
            context["branding"]["logo"] = None

        # Locate template file
        template_file = self.template.manifest.get("template_file", "report.html")
        template_path = os.path.join(self.template.path, template_file)
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Template file not found: {template_path}")

        template_dir = os.path.dirname(template_path)
        template_name = os.path.basename(template_path)

        # Jinja2 environment with markdown filter
        env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(["html", "xml"]),
        )
        env.filters["markdown"] = lambda text: Markup(markdown_to_html(text or ""))

        template = env.get_template(template_name)
        html_content = template.render(**context)

        # Collect CSS — check both report.css and style.css
        stylesheets = []
        for css_name in ("report.css", "style.css"):
            css_path = os.path.join(template_dir, css_name)
            if os.path.exists(css_path):
                stylesheets.append(CSS(filename=css_path))
                break

        # Inject theme overrides as an author-level <style> block inside the HTML.
        # Using stylesheets= would be user-level (lower cascade priority than <link>),
        # so we insert directly into the rendered HTML instead.
        theme = (self.template.manifest or {}).get("theme", {})
        accent = theme.get("accent_color", "")
        heading = theme.get("heading_color", "")
        theme_css_parts: list[str] = []
        if accent or heading:
            a = accent or "#1a3a5c"
            h = heading or accent or "#1a3a5c"
            theme_css_parts.append(f":root {{ --accent: {a}; --heading: {h}; }}")

        cover_bg_file = theme.get("cover_bg")
        if cover_bg_file:
            cover_bg_path = os.path.join(self.template.path, cover_bg_file)
            if os.path.exists(cover_bg_path):
                # image_to_base64 already returns a full data URL (data:image/...;base64,...)
                data_url = image_to_base64(cover_bg_path)
                theme_css_parts.append(
                    f".cover {{"
                    f" background-image: linear-gradient(rgba(0,0,0,0.5), rgba(0,0,0,0.5)),"
                    f" url('{data_url}');"
                    f" background-size: cover;"
                    f" background-position: center;"
                    f"}}"
                )

        if theme_css_parts:
            style_block = "<style>\n" + "\n".join(theme_css_parts) + "\n</style>"
            html_content = html_content.replace("</head>", style_block + "\n</head>", 1)

        # Replace inline /api/v1/assets/{uuid} src URLs with base64 data URLs
        html_content = _inline_asset_images(html_content, db)

        return HTML(string=html_content, base_url=template_dir).write_pdf(stylesheets=stylesheets)
