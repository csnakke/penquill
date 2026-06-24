"""DOCX report exporter using docxtpl."""
from __future__ import annotations

import io
import os
import uuid
import zipfile

from lxml import etree
from sqlalchemy.orm import Session

from app.exporters.base import ExporterBase
from app.exporters.context_builder import build_context
from app.exporters.helpers.docx_markdown import markdown_to_docx_runs
from app.exporters.helpers.docx_images import mark_screenshot_imgs, inject_screenshots
from app.exporters.helpers.docx_toc import fix_toc
from app.models.finding import Finding
from app.models.project import Project
from app.models.branding import Branding
from app.models.report_template import ReportTemplate

_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _has_table_ancestor(elem: etree._Element) -> bool:
    """Return True if elem is nested inside a <w:tbl> element."""
    p = elem.getparent()
    while p is not None:
        if p.tag == f"{{{_W}}}tbl":
            return True
        p = p.getparent()
    return False


def _fix_single_row_loops(docx_bytes: bytes) -> bytes:
    """
    Two fixes applied in-memory before passing the DOCX to docxtpl:

    Fix 1 — single-row loops:
      docxtpl requires {%tr for %} and {%tr endfor %} in SEPARATE <w:tr> rows.
      When both appear in the same row, the {%tr for} is silently dropped → orphaned
      {%tr endfor} → Jinja2 TemplateSyntaxError. We split them into two rows.

    Fix 2 — body-level {%tr %} tags:
      {%tr for/endfor %} tags that appear OUTSIDE any <w:tbl> (e.g. in a body paragraph)
      are invalid for docxtpl and cause "Encountered unknown tag 'tr'" errors.
      We convert them to plain {% for/endfor %} so Jinja2 handles them as paragraph loops.
    """
    with zipfile.ZipFile(io.BytesIO(docx_bytes)) as dz:
        all_files = {name: dz.read(name) for name in dz.namelist()}

    xml_bytes = all_files.get("word/document.xml")
    if not xml_bytes:
        return docx_bytes

    tree = etree.fromstring(xml_bytes)
    fixed = False

    # Fix 1: single-row loops in tables.
    #
    # docxtpl's patch_xml replaces the ENTIRE <w:tr> containing {%tr for %} with
    # just the Jinja2 "{% for %}" tag — the row content becomes the loop body only
    # if it lives in rows BETWEEN the for-row and the endfor-row.
    #
    # When both tags are in ONE row (single-row loop), that one row would be
    # replaced by "{% for %}", leaving an empty loop body and generating 0 rows.
    #
    # Fix: given a row with both {%tr for %} and {%tr endfor %}:
    #   1. Clone the row → becomes the real data-template row (strips both tags)
    #   2. Strip the original row to contain ONLY {%tr for finding in x %}
    #   3. Insert a new minimal {%tr endfor %} row after the clone
    # Result: for-row → data-row (clone) → endfor-row  ← docxtpl sees 3 rows
    for tr in tree.findall(f".//{{{_W}}}tr"):
        # Collect text from <w:t> elements owned directly by this row (not nested tables)
        own_t_elems = []
        for t_elem in tr.iter(f"{{{_W}}}t"):
            p = t_elem.getparent()
            in_nested = False
            while p is not None and p != tr:
                if p.tag == f"{{{_W}}}tbl":
                    in_nested = True
                    break
                p = p.getparent()
            if not in_nested:
                own_t_elems.append(t_elem)

        row_text = "".join(t.text or "" for t in own_t_elems)
        if "{%tr for" not in row_text or "{%tr endfor" not in row_text:
            continue

        import copy, re as _re

        # Extract the {%tr for ... %} tag text
        for_match = _re.search(r'\{%tr for[^%]+%\}', row_text)
        for_tag = for_match.group(0) if for_match else "{%tr for item in items %}"

        # 1. Clone the row to be the data template row — strip BOTH control tags
        data_row = copy.deepcopy(tr)
        for t_elem in data_row.iter(f"{{{_W}}}t"):
            if t_elem.text:
                t_elem.text = (
                    t_elem.text
                    .replace("{%tr endfor %}", "")
                    .replace(for_tag, "")
                    .strip()
                )
        # Remove <w:tblHeader> from the cloned data row so docxtpl/lxml
        # does not treat it as a repeating header row and merge it.
        for tbl_hdr in data_row.findall(f".//{{{_W}}}tblHeader"):
            parent = tbl_hdr.getparent()
            if parent is not None:
                parent.remove(tbl_hdr)

        # 2. Strip the original row: keep ONLY the {%tr for %} tag, clear everything else
        for t_elem in own_t_elems:
            if t_elem.text and "{%tr for" in t_elem.text:
                # Keep only the for-tag in this text element
                t_elem.text = for_tag
            elif t_elem.text:
                t_elem.text = ""

        # Also remove {%tr endfor %} anywhere in the original row
        for t_elem in own_t_elems:
            if t_elem.text and "{%tr endfor" in t_elem.text:
                t_elem.text = t_elem.text.replace("{%tr endfor %}", "").strip()

        # 3. Create a minimal {%tr endfor %} row
        endfor_tr = etree.Element(f"{{{_W}}}tr")
        endfor_tc = etree.SubElement(endfor_tr, f"{{{_W}}}tc")
        endfor_p  = etree.SubElement(endfor_tc, f"{{{_W}}}p")
        endfor_r  = etree.SubElement(endfor_p,  f"{{{_W}}}r")
        endfor_t  = etree.SubElement(endfor_r,  f"{{{_W}}}t")
        endfor_t.text = "{%tr endfor %}"

        parent = tr.getparent()
        idx = list(parent).index(tr)
        parent.insert(idx + 1, data_row)    # data template after for-row
        parent.insert(idx + 2, endfor_tr)   # endfor after data row
        fixed = True

    # Fix 2: convert body-level {%tr for/endfor %} to plain {% for/endfor %}
    for t_elem in tree.findall(f".//{{{_W}}}t"):
        if not t_elem.text:
            continue
        if "{%tr for" not in t_elem.text and "{%tr endfor" not in t_elem.text:
            continue
        if _has_table_ancestor(t_elem):
            continue  # already handled by Fix 1
        original = t_elem.text
        t_elem.text = (
            t_elem.text
            .replace("{%tr for", "{% for")
            .replace("{%tr endfor %}", "{% endfor %}")
        )
        if t_elem.text != original:
            fixed = True

    if not fixed:
        return docx_bytes

    all_files["word/document.xml"] = etree.tostring(
        tree, xml_declaration=True, encoding="UTF-8", standalone=True
    )

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as out:
        for name, data in all_files.items():
            out.writestr(name, data)
    buf.seek(0)
    return buf.read()


class DocxExporter(ExporterBase):
    """Renders a DOCX report from a docxtpl template and project data."""

    def render(self, project_id: uuid.UUID, db: Session) -> bytes:
        """
        Render the DOCX report and return the file bytes.

        Args:
            project_id: UUID of the project to export
            db: Active SQLAlchemy session

        Returns:
            Raw DOCX bytes
        """
        from docxtpl import DocxTemplate

        # Load data
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise ValueError(f"Project {project_id} not found")

        findings = (
            db.query(Finding)
            .filter(Finding.project_id == project_id)
            .all()
        )
        branding = db.query(Branding).filter(Branding.project_id == project_id).first()

        # Build context — build_context sorts findings by severity then CVSS descending
        context = build_context(project, findings, branding, self.template)

        # Add RichText versions of markdown fields for DOCX.
        # Iterate context["findings"] (already sorted) and look up the ORM object by id
        # so _rt fields and screenshot markers are always stamped on the correct finding.
        finding_by_id = {str(f.id): f for f in findings}

        context["project_scope_rt"] = markdown_to_docx_runs(project.scope or "")
        context["project_executive_summary_rt"] = markdown_to_docx_runs(project.executive_summary or "")
        context["project_methodology_rt"] = markdown_to_docx_runs(project.methodology or "")

        _SCREENSHOT_FIELDS = [
            "description", "impact", "steps_to_reproduce", "recommendation",
        ]
        for fd in context["findings"]:
            finding = finding_by_id.get(str(fd["id"]))
            if finding is None:
                continue
            fd["description_rt"] = markdown_to_docx_runs(finding.description or "")
            fd["impact_rt"] = markdown_to_docx_runs(finding.impact or "")
            fd["steps_to_reproduce_rt"] = markdown_to_docx_runs(finding.steps_to_reproduce or "")
            fd["recommendation_rt"] = markdown_to_docx_runs(finding.recommendation or "")
            fd["references_rt"] = markdown_to_docx_runs(finding.references or "")

            # Replace inline asset <img> tags with [SCREENSHOT:uuid] markers.
            for field in _SCREENSHOT_FIELDS:
                raw_html = getattr(finding, field) or ""
                if "/api/v1/assets/" in raw_html:
                    fd[field] = mark_screenshot_imgs(raw_html)

        # Find template file
        template_file = self.template.manifest.get("template_file", "template.docx")
        template_path = os.path.join(self.template.path, template_file)

        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Template file not found: {template_path}")

        # Pre-process: fix single-row {%tr for %}/{%tr endfor %} loops
        with open(template_path, "rb") as f:
            docx_bytes = f.read()
        docx_bytes = _fix_single_row_loops(docx_bytes)

        # Render
        doc = DocxTemplate(io.BytesIO(docx_bytes))
        doc.render(context)

        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)

        # Post-process: replace [SCREENSHOT:uuid] markers with inline images
        result = inject_screenshots(buf.read(), db)
        # Post-process: populate TOC and add updateFields to settings.xml
        return fix_toc(result)
