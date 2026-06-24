"""
Run this script to (re)generate the reference_template.docx cheat-sheet.
Usage: python3 generate_reference.py
Output: reference_template.docx in this directory
"""

from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

OUT_PATH = Path(__file__).parent / "reference_template.docx"

# ── colour palette ──────────────────────────────────────────────────────────
CLR_HEADING   = RGBColor(0x1a, 0x3a, 0x5c)   # dark navy
CLR_SUBHEAD   = RGBColor(0x4a, 0x90, 0xa4)   # teal
CLR_PLACEHOLDER = RGBColor(0x7c, 0x3a, 0xed) # purple — placeholder code
CLR_NOTE      = RGBColor(0x64, 0x74, 0x8b)   # slate — explanatory note
CLR_SYNTAX    = RGBColor(0xdc, 0x26, 0x26)   # red — special syntax markers
CLR_TABLE_HDR = RGBColor(0x1e, 0x40, 0xaf)   # blue header row
CLR_SECTION_BG = RGBColor(0xf0, 0xf4, 0xff)  # very light blue for shaded rows


def set_cell_bg(cell, hex_color: str):
    """Set table cell background colour via XML."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def add_heading(doc: Document, text: str, level: int = 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(16 if level == 1 else 13)
    run.font.color.rgb = CLR_HEADING if level == 1 else CLR_SUBHEAD
    return p


def add_note(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.font.size = Pt(9)
    run.font.color.rgb = CLR_NOTE
    run.italic = True
    return p


def add_placeholder_table(doc: Document, rows: list[tuple[str, str, str]]):
    """
    rows: [(placeholder, type/context, description), ...]
    Columns: Placeholder | Context | Description
    """
    table = doc.add_table(rows=1 + len(rows), cols=3)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    # column widths
    col_widths = [Cm(7), Cm(3), Cm(8)]
    for i, w in enumerate(col_widths):
        for cell in table.columns[i].cells:
            cell.width = w

    # header row
    hdr = table.rows[0]
    for i, label in enumerate(["Placeholder", "Context", "Description"]):
        cell = hdr.cells[i]
        set_cell_bg(cell, "1e40af")
        p = cell.paragraphs[0]
        run = p.add_run(label)
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(9)

    # data rows
    for r_idx, (placeholder, ctx, desc) in enumerate(rows):
        row = table.rows[r_idx + 1]
        bg = "f0f4ff" if r_idx % 2 == 0 else "ffffff"

        # placeholder cell — purple monospace
        cell0 = row.cells[0]
        set_cell_bg(cell0, bg)
        p0 = cell0.paragraphs[0]
        run0 = p0.add_run(placeholder)
        run0.font.name = "Courier New"
        run0.font.size = Pt(8.5)
        run0.font.color.rgb = CLR_PLACEHOLDER

        # context cell
        cell1 = row.cells[1]
        set_cell_bg(cell1, bg)
        p1 = cell1.paragraphs[0]
        run1 = p1.add_run(ctx)
        run1.font.size = Pt(8.5)
        run1.font.color.rgb = CLR_NOTE

        # description cell
        cell2 = row.cells[2]
        set_cell_bg(cell2, bg)
        p2 = cell2.paragraphs[0]
        run2 = p2.add_run(desc)
        run2.font.size = Pt(8.5)

    doc.add_paragraph()  # spacer after table


def add_code_block(doc: Document, lines: list[str], note: str = ""):
    """Render a shaded code block with monospace font."""
    for line in lines:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.left_indent = Inches(0.3)
        run = p.add_run(line if line else " ")
        run.font.name = "Courier New"
        run.font.size = Pt(8.5)
        run.font.color.rgb = CLR_PLACEHOLDER
        # light grey shading via XML
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "f5f3ff")
        pPr.append(shd)

    if note:
        add_note(doc, f"↑ {note}")


def build():
    doc = Document()

    # ── page margins ──
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    # ════════════════════════════════════════════════════════════════════════
    # COVER
    # ════════════════════════════════════════════════════════════════════════
    cover = doc.add_paragraph()
    cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cover.paragraph_format.space_before = Pt(60)
    r = cover.add_run("PenQuill — Template Reference")
    r.bold = True
    r.font.size = Pt(22)
    r.font.color.rgb = CLR_HEADING

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rs = sub.add_run(
        "Every placeholder, loop, conditional, and special variable available\n"
        "in DOCX templates. Use this file as your starting point in Word."
    )
    rs.font.size = Pt(11)
    rs.font.color.rgb = CLR_NOTE

    doc.add_page_break()

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 1 — HOW THIS WORKS
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "1. How Templates Work")
    add_note(doc,
        "Templates are standard .docx files processed by docxtpl (a Jinja2-based engine). "
        "Write your document normally in Word, then insert placeholders using the syntax below. "
        "The tool fills them in at export time.")

    add_heading(doc, "Engine rules", level=2)
    add_note(doc, "• Placeholders MUST be typed as a single text run — do not mix fonts mid-placeholder.")
    add_note(doc, "• Use Ctrl+A → Clear Formatting in Word if a placeholder splits across runs.")
    add_note(doc, "• Jinja2 whitespace control: add - inside tags to strip surrounding whitespace.")
    add_note(doc, "• The manifest.yaml file next to your template declares custom fields and metadata.")

    doc.add_paragraph()

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 2 — PROJECT VARIABLES
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "2. Project-Level Variables")
    add_note(doc, "Available anywhere in the document. Use directly: {{ project.name }}")

    add_placeholder_table(doc, [
        ("{{ project.name }}",               "anywhere", "Engagement / project name"),
        ("{{ project.client_name }}",         "anywhere", "Client organisation name"),
        ("{{ project.start_date }}",          "anywhere", "Start date (YYYY-MM-DD)"),
        ("{{ project.end_date }}",            "anywhere", "End date (YYYY-MM-DD)"),
        ("{{ project.status }}",              "anywhere", "draft | in_progress | review | final"),
        ("{{ project.scope }}",               "anywhere", "Scope markdown field (rendered as plain text)"),
        ("{{ project.executive_summary }}",   "anywhere", "Executive summary markdown field"),
        ("{{ project.methodology }}",         "anywhere", "Methodology markdown field"),
        ("{{ project.custom.<field_id> }}",   "anywhere", "Any custom project field declared in manifest.yaml"),
    ])

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 3 — BRANDING VARIABLES
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "3. Branding Variables")
    add_note(doc, "Branding is set per-project under Project → Edit → Branding.")

    add_placeholder_table(doc, [
        ("{{ branding.logo }}",               "anywhere", "Client / company logo (InlineImage — see note below)"),
        ("{{ branding.primary_color }}",      "anywhere", "Hex colour string e.g. #1a3a5c"),
        ("{{ branding.secondary_color }}",    "anywhere", "Hex colour string e.g. #4a90a4"),
        ("{{ branding.footer_text }}",        "anywhere", "Footer line e.g. 'Acme Corp — Confidential'"),
        ("{{ branding.header_text }}",        "anywhere", "Header line"),
        ("{{ branding.classification }}",     "anywhere", "Classification label e.g. CONFIDENTIAL"),
    ])

    add_note(doc,
        "Logo tip: {{ branding.logo }} is passed as a docxtpl InlineImage. "
        "In Word, place it inside a table cell or paragraph where you want the logo to appear. "
        "Size is set in the template — contact the tool admin to adjust default dimensions.")

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 4 — AGGREGATE COUNTS
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "4. Finding Counts & Aggregates")
    add_note(doc, "Computed automatically from all findings in the project.")

    add_placeholder_table(doc, [
        ("{{ counts.critical }}",  "anywhere", "Number of Critical findings"),
        ("{{ counts.high }}",      "anywhere", "Number of High findings"),
        ("{{ counts.medium }}",    "anywhere", "Number of Medium findings"),
        ("{{ counts.low }}",       "anywhere", "Number of Low findings"),
        ("{{ counts.info }}",      "anywhere", "Number of Info findings"),
        ("{{ counts.total }}",     "anywhere", "Total number of findings"),
    ])

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 5 — FINDING LOOP VARIABLES
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "5. Finding Variables (inside a loop)")
    add_note(doc,
        "These variables are only available inside a findings loop. "
        "See Section 6 for the different loop syntaxes.")

    add_placeholder_table(doc, [
        ("{{ finding.title }}",              "loop", "Finding title"),
        ("{{ finding.severity }}",           "loop", "Raw severity: critical | high | medium | low | info"),
        ("{{ finding.severity_label }}",     "loop", "Capitalised severity: Critical, High, …"),
        ("{{ finding.severity_color }}",     "loop", "Hex colour for severity e.g. #dc2626"),
        ("{{ finding.cvss_vector }}",        "loop", "CVSS v3.1 vector string"),
        ("{{ finding.cvss_score }}",         "loop", "CVSS numeric score e.g. 9.8"),
        ("{{ finding.description }}",        "loop", "Description (markdown rendered as plain text)"),
        ("{{ finding.impact }}",             "loop", "Impact section"),
        ("{{ finding.steps_to_reproduce }}", "loop", "Steps to reproduce"),
        ("{{ finding.recommendation }}",     "loop", "Remediation / recommendation"),
        ("{{ finding.references }}",         "loop", "References (newline-separated URLs/CVEs)"),
        ("{{ finding.affected_assets }}",    "loop", "List of affected assets — iterate with inner loop"),
        ("{{ finding.status }}",             "loop", "draft | verified | final"),
        ("{{ finding.screenshots }}",        "loop", "Series of inline images (screenshots uploaded to finding)"),
        ("{{ finding.custom.<field_id> }}",  "loop", "Custom finding field declared in manifest.yaml"),
        ("{{ loop.index }}",                 "loop", "1-based finding number within the loop"),
        ("{{ loop.index0 }}",                "loop", "0-based finding number"),
    ])

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 6 — LOOP SYNTAX
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "6. Loop Syntax")
    add_note(doc,
        "docxtpl provides special loop tags that repeat entire table rows, paragraphs, "
        "or inline runs — not just text. Choose the right tag for your layout.")

    add_heading(doc, "6a. Repeat a table row  {%tr ... %}", level=2)
    add_note(doc,
        "Use inside a Word table when each finding occupies one row. "
        "Put the {%tr for ... %} tag in the FIRST cell of the row and {%tr endfor %} in the LAST cell.")
    add_code_block(doc, [
        "{%tr for finding in findings %}",
        "  | {{ loop.index }} | {{ finding.title }} | {{ finding.severity_label }} | {{ finding.cvss_score }} |",
        "{%tr endfor %}",
    ], "The entire table row is duplicated for each finding.")

    add_heading(doc, "6b. Repeat a paragraph  {%p ... %}", level=2)
    add_note(doc,
        "Use when each finding is a standalone paragraph block (e.g. a one-line summary list).")
    add_code_block(doc, [
        "{%p for finding in findings %}",
        "{{ loop.index }}. {{ finding.title }} — {{ finding.severity_label }} (CVSS {{ finding.cvss_score }})",
        "{%p endfor %}",
    ], "Each paragraph is duplicated per finding.")

    add_heading(doc, "6c. Repeat an inline run  {%r ... %}", level=2)
    add_note(doc,
        "Use for comma-separated lists within a single paragraph, "
        "e.g. iterating over affected_assets inside a finding loop.")
    add_code_block(doc, [
        "Affected: {%r for asset in finding.affected_assets %}{{ asset }}{%r if not loop.last %}, {%r endif %}{%r endfor %}",
    ], "The text run is repeated inline without line breaks.")

    add_heading(doc, "6d. Grouping findings by severity", level=2)
    add_note(doc, "The context also provides pre-grouped lists:")
    add_placeholder_table(doc, [
        ("{{ findings_by_severity.critical }}", "anywhere", "List of Critical findings only"),
        ("{{ findings_by_severity.high }}",     "anywhere", "List of High findings only"),
        ("{{ findings_by_severity.medium }}",   "anywhere", "List of Medium findings only"),
        ("{{ findings_by_severity.low }}",      "anywhere", "List of Low findings only"),
        ("{{ findings_by_severity.info }}",     "anywhere", "List of Info findings only"),
    ])
    add_code_block(doc, [
        "Critical Findings",
        "{%tr for finding in findings_by_severity.critical %}",
        "  | {{ finding.title }} | {{ finding.cvss_score }} |",
        "{%tr endfor %}",
    ], "Use this pattern to build a severity-grouped findings table.")

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 7 — CONDITIONALS
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "7. Conditionals")
    add_note(doc, "Standard Jinja2 if/elif/else — can be used anywhere in the document.")

    add_code_block(doc, [
        "{% if finding.cvss_score >= 9.0 %}",
        "  ⚠ CRITICAL — Immediate remediation required.",
        "{% elif finding.cvss_score >= 7.0 %}",
        "  High severity finding.",
        "{% else %}",
        "  Review and remediate at next opportunity.",
        "{% endif %}",
    ], "Show different text depending on the CVSS score.")

    add_code_block(doc, [
        "{% if finding.affected_assets %}",
        "Affected systems: {{ finding.affected_assets | join(', ') }}",
        "{% endif %}",
    ], "Only render the line if affected_assets is not empty.")

    add_code_block(doc, [
        "{% if branding.classification %}",
        "CLASSIFICATION: {{ branding.classification }}",
        "{% endif %}",
    ], "Only show classification label if one is set.")

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 8 — FILTERS & HELPERS
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "8. Jinja2 Filters & Helpers")
    add_note(doc, "Standard Jinja2 filters work on all variables.")

    add_placeholder_table(doc, [
        ("{{ value | upper }}",                   "anywhere", "Convert to UPPERCASE"),
        ("{{ value | lower }}",                   "anywhere", "Convert to lowercase"),
        ("{{ value | title }}",                   "anywhere", "Title Case"),
        ("{{ value | truncate(80) }}",            "anywhere", "Truncate to 80 characters"),
        ("{{ list | join(', ') }}",               "anywhere", "Join a list with separator"),
        ("{{ list | length }}",                   "anywhere", "Length of a list"),
        ("{{ value | default('N/A') }}",          "anywhere", "Use 'N/A' if value is empty/None"),
        ("{{ finding.cvss_score | round(1) }}",   "loop",     "Round score to 1 decimal place"),
        ("{{ project.start_date | string }}",     "anywhere", "Force date to string"),
    ])

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 9 — IMAGES & SCREENSHOTS
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "9. Images & Screenshots")

    add_note(doc,
        "Images are passed as InlineImage objects by the exporter. "
        "Place the placeholder where you want the image to appear.")

    add_placeholder_table(doc, [
        ("{{ branding.logo }}",          "anywhere", "Company/client logo (InlineImage)"),
        ("{{ finding.screenshots }}",    "loop",     "All screenshots for this finding, rendered in sequence"),
    ])

    add_note(doc,
        "Screenshot tip: {{ finding.screenshots }} renders all images for a finding one after another. "
        "Wrap it in a paragraph or table cell. "
        "To control image size, speak to the tool admin — size is set in the exporter context builder.")

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 10 — CUSTOM FIELDS
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "10. Custom Fields (manifest.yaml)")
    add_note(doc,
        "Declare custom fields in your manifest.yaml. They appear in the project/finding edit forms "
        "and are available in templates via the custom namespace.")

    add_heading(doc, "Custom project fields", level=2)
    add_code_block(doc, [
        "{{ project.custom.document_version }}",
        "{{ project.custom.reference_number }}",
        "{{ project.custom.application_name }}",
    ], "Replace <field_id> with the id you declared in manifest.yaml → custom_project_fields.")

    add_heading(doc, "Custom finding fields", level=2)
    add_code_block(doc, [
        "{{ finding.custom.ease_of_exploitation }}",
        "{{ finding.custom.owasp_category }}",
        "{{ finding.custom.vulnerable_parameter }}",
        "{{ finding.custom.cve_id }}",
    ], "Replace <field_id> with the id you declared in manifest.yaml → custom_finding_fields.")

    add_heading(doc, "Table-type custom fields", level=2)
    add_note(doc,
        "If a custom field has type: table in manifest.yaml, its value is a list of row dicts. "
        "Iterate with a standard loop:")
    add_code_block(doc, [
        "{%tr for person in project.custom.technical_manpower %}",
        "  | {{ person.name }} | {{ person.designation }} | {{ person.mobile }} |",
        "{%tr endfor %}",
    ], "Column ids match the columns declared in manifest.yaml.")

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 11 — MANIFEST.YAML REFERENCE
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "11. manifest.yaml Reference")
    add_note(doc,
        "Every template package must include a manifest.yaml alongside the .docx file. "
        "Upload both together as a .zip.")

    add_code_block(doc, [
        "name: \"Web App Assessment Report\"",
        "description: \"Full corporate engagement report\"",
        "version: \"1.0.0\"",
        "format: \"docx\"                    # docx or pdf",
        "template_file: \"template.docx\"    # relative path inside the zip",
        "",
        "custom_project_fields:",
        "  - id: document_version           # snake_case, no spaces",
        "    label: \"Document Version\"",
        "    type: text                     # text|textarea|number|date|select|table|markdown",
        "    required: false",
        "  - id: technical_manpower",
        "    label: \"Technical Manpower\"",
        "    type: table",
        "    columns:",
        "      - { id: name,        label: \"Name\",        type: text }",
        "      - { id: designation, label: \"Designation\", type: text }",
        "      - { id: mobile,      label: \"Mobile\",      type: text }",
        "",
        "custom_finding_fields:",
        "  - id: owasp_category",
        "    label: \"OWASP Category\"",
        "    type: text",
        "  - id: ease_of_exploitation",
        "    label: \"Ease of Exploitation\"",
        "    type: select",
        "    options: [\"Easy\", \"Moderate\", \"Difficult\"]",
    ], "Save this as manifest.yaml and zip it with your template.docx before uploading.")

    add_heading(doc, "Reserved field ids — do NOT use as custom field ids", level=2)
    add_note(doc,
        "title, severity, cvss_vector, cvss_score, cvss_version, description, impact, "
        "steps_to_reproduce, recommendation, references, affected_assets, status, order_index")

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 12 — COMPLETE MINIMAL EXAMPLE
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "12. Complete Minimal Template Example")
    add_note(doc,
        "The following shows a skeleton of a complete one-page report. "
        "Copy these patterns into your .docx and build around them.")

    add_code_block(doc, [
        "━━━ Cover Page ━━━",
        "{{ branding.logo }}",
        "",
        "{{ project.client_name }}",
        "Penetration Test Report",
        "{{ project.start_date }} – {{ project.end_date }}",
        "Classification: {{ branding.classification | default('CONFIDENTIAL') }}",
        "",
        "━━━ Executive Summary ━━━",
        "{{ project.executive_summary }}",
        "",
        "Finding Summary: {{ counts.total }} findings identified",
        "  Critical: {{ counts.critical }}  High: {{ counts.high }}",
        "  Medium:   {{ counts.medium }}    Low:  {{ counts.low }}",
        "",
        "━━━ Findings Table (one row per finding) ━━━",
        "┌─────┬─────────────────────┬──────────┬───────┐",
        "│ {%tr for finding in findings %}                │",
        "│ {{ loop.index }} │ {{ finding.title }} │ {{ finding.severity_label }} │ {{ finding.cvss_score | default('N/A') }} │",
        "│ {%tr endfor %}                                 │",
        "└─────┴─────────────────────┴──────────┴───────┘",
        "",
        "━━━ Detailed Findings ━━━",
        "{%p for finding in findings %}",
        "{{ loop.index }}. {{ finding.title }}",
        "Severity: {{ finding.severity_label }}  |  CVSS: {{ finding.cvss_score | default('N/A') }}",
        "Vector:   {{ finding.cvss_vector | default('N/A') }}",
        "",
        "Description",
        "{{ finding.description }}",
        "",
        "Impact",
        "{{ finding.impact }}",
        "",
        "Steps to Reproduce",
        "{{ finding.steps_to_reproduce }}",
        "",
        "Recommendation",
        "{{ finding.recommendation }}",
        "",
        "{% if finding.affected_assets %}",
        "Affected Assets: {{ finding.affected_assets | join(', ') }}",
        "{% endif %}",
        "",
        "{{ finding.screenshots }}",
        "{%p endfor %}",
        "",
        "━━━ Footer ━━━",
        "{{ branding.footer_text }}",
    ], "In a real .docx, these would be styled paragraphs and tables — not plain text.")

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 13 — TIPS & GOTCHAS
    # ════════════════════════════════════════════════════════════════════════
    add_heading(doc, "13. Tips & Common Gotchas")

    tips = [
        ("Single run rule",
         "A placeholder like {{ project.name }} must be typed as one continuous run. "
         "If you bold part of it in Word, it may split into multiple XML runs and break. "
         "Type placeholders first, then apply formatting to the whole run."),

        ("Copy-paste from this doc",
         "You can copy {{ placeholders }} directly from this reference into your template. "
         "Paste as 'Keep Text Only' (Ctrl+Shift+V) to avoid style bleed."),

        ("Testing your template",
         "After uploading, use the Validate button on the Report Templates page. "
         "The tool runs a test render with sample data and reports any broken placeholders."),

        ("Whitespace in loops",
         "If loop tags leave blank lines, add a minus sign: {%- tr for ... -%} "
         "to strip surrounding whitespace."),

        ("None / missing values",
         "Use the default filter: {{ value | default('N/A') }} to avoid empty cells "
         "when optional fields are not filled in."),

        ("Date formatting",
         "Dates are passed as strings (YYYY-MM-DD). Use Word's mail-merge date field "
         "or just display the raw string. Future versions may support Jinja2 date filters."),

        ("Custom field types",
         "Fields declared as type: markdown are converted to plain text in DOCX export. "
         "Rich formatting in DOCX requires the type: text or type: textarea field types."),

        ("Logo sizing",
         "The logo InlineImage default size is set in the exporter. "
         "If you need a different size, ask the tool admin to adjust context_builder.py."),
    ]

    for title, body in tips:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_before = Pt(4)
        r_title = p.add_run(title + ": ")
        r_title.bold = True
        r_title.font.size = Pt(10)
        r_body = p.add_run(body)
        r_body.font.size = Pt(10)

    # ════════════════════════════════════════════════════════════════════════
    # FINAL NOTE
    # ════════════════════════════════════════════════════════════════════════
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(
        "This reference was generated automatically by PenQuill. "
        "Download the latest version from Settings → Report Templates → Download Reference."
    )
    r.font.size = Pt(8)
    r.font.color.rgb = CLR_NOTE
    r.italic = True

    doc.save(OUT_PATH)
    print(f"Saved: {OUT_PATH}")


if __name__ == "__main__":
    build()
