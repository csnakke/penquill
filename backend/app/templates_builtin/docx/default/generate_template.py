"""
Regenerate the default template.docx, styled to match the default PDF report.

Rules respected:
  - {%tr for %} / {%tr endfor %} must be in cell[0] and cell[-1] of the SAME table row
  - {%p for %} / {%p endfor %} must be standalone paragraphs; no tables may sit
    between the opening and closing tags (docxtpl limitation)
  - The findings detail section therefore uses paragraph-only blocks (no inner tables)

Run:  python3 generate_template.py
"""
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = Path(__file__).parent / "template.docx"

# ── palette ───────────────────────────────────────────────────────────────────
NAVY      = RGBColor(0x1a, 0x3a, 0x5c)
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
GRAY_DARK = RGBColor(0x37, 0x41, 0x51)
GRAY_MID  = RGBColor(0x6b, 0x72, 0x80)
GREEN_TXT = RGBColor(0x16, 0x65, 0x34)


# ── XML helpers ───────────────────────────────────────────────────────────────

def set_cell_bg(cell, hex_color: str):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def no_cell_borders(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "bottom", "left", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "none")
        b.set(qn("w:sz"), "0")
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), "auto")
        tcBorders.append(b)
    for old in tcPr.findall(qn("w:tcBorders")):
        tcPr.remove(old)
    tcPr.append(tcBorders)


def para_bottom_border(para, hex_color: str = "1a3a5c", sz: int = 12):
    pPr = para._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bot = OxmlElement("w:bottom")
    bot.set(qn("w:val"), "single")
    bot.set(qn("w:sz"), str(sz))
    bot.set(qn("w:space"), "1")
    bot.set(qn("w:color"), hex_color)
    pBdr.append(bot)
    for old in pPr.findall(qn("w:pBdr")):
        pPr.remove(old)
    pPr.append(pBdr)


def para_shade(para, hex_color: str):
    pPr = para._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    for old in pPr.findall(qn("w:shd")):
        pPr.remove(old)
    pPr.append(shd)


def r(para, text: str, bold=False, italic=False, pt: float = 10,
      color: RGBColor | None = None, mono: bool = False):
    run = para.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(pt)
    if color:
        run.font.color.rgb = color
    if mono:
        run.font.name = "Courier New"
    return run


def blank(doc, pt_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(pt_after)
    return p


# ── Page / header / footer ────────────────────────────────────────────────────

def setup_page(doc):
    sec = doc.sections[0]
    sec.page_width    = Cm(21)
    sec.page_height   = Cm(29.7)
    sec.top_margin    = Cm(2.5)
    sec.bottom_margin = Cm(3.0)
    sec.left_margin   = Cm(2.0)
    sec.right_margin  = Cm(2.0)

    # ── header ──
    hdr = sec.header
    hp = hdr.paragraphs[0] if hdr.paragraphs else hdr.add_paragraph()
    hp.clear()
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = hp.add_run("{{ project.name }} — Penetration Test Report")
    run.font.size = Pt(8)
    run.font.color.rgb = GRAY_MID

    # ── footer ── left: company | right: Page N of M
    ftr = sec.footer
    fp = ftr.paragraphs[0] if ftr.paragraphs else ftr.add_paragraph()
    fp.clear()
    fp.alignment = WD_ALIGN_PARAGRAPH.LEFT

    r_left = fp.add_run("{{ branding.footer_text }}")
    r_left.font.size = Pt(8)
    r_left.font.color.rgb = GRAY_MID

    # tab stop to right edge then page field
    tab_el = OxmlElement("w:tab")
    fp._p.append(tab_el)

    r_pg = fp.add_run("Page ")
    r_pg.font.size = Pt(8)
    r_pg.font.color.rgb = GRAY_MID

    def field_run(para, instr):
        run = para.add_run()
        run.font.size = Pt(8)
        run.font.color.rgb = GRAY_MID
        rr = run._r
        rr.append(_fld("begin"))
        it = OxmlElement("w:instrText")
        it.text = f" {instr} "
        rr.append(it)
        rr.append(_fld("end"))

    def _fld(typ):
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), typ)
        return el

    field_run(fp, "PAGE")
    r_of = fp.add_run(" of ")
    r_of.font.size = Pt(8)
    r_of.font.color.rgb = GRAY_MID
    field_run(fp, "NUMPAGES")


# ── Section heading ───────────────────────────────────────────────────────────

def section_heading(doc, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after  = Pt(8)
    r(p, text, bold=True, pt=14, color=NAVY)
    para_bottom_border(p, "1a3a5c", sz=18)


def label_heading(doc, text: str, bg: str | None = None, color=GRAY_MID):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after  = Pt(2)
    r(p, text.upper(), bold=True, pt=7.5, color=color)
    para_bottom_border(p, "e5e7eb", sz=4)
    if bg:
        para_shade(p, bg)
    return p


def body_para(doc, text: str, pt=10, bg: str | None = None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(4)
    r(p, text, pt=pt)
    if bg:
        para_shade(p, bg)
    return p


# ── Cover page ────────────────────────────────────────────────────────────────

def build_cover(doc):
    tbl = doc.add_table(rows=2, cols=1)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Row 0: logo + classification bar
    r0 = tbl.rows[0]
    r0.height = Cm(3.2)
    c = r0.cells[0]
    set_cell_bg(c, "1a3a5c")
    no_cell_borders(c)
    c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    p_logo = c.paragraphs[0]
    p_logo.clear()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_logo.paragraph_format.left_indent = Cm(0.6)
    p_logo.paragraph_format.space_after = Pt(2)
    r(p_logo, "{{ branding.logo }}", pt=9, color=RGBColor(0xCC, 0xD6, 0xE0))

    p_class = c.add_paragraph()
    p_class.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_class.paragraph_format.right_indent = Cm(0.6)
    p_class.paragraph_format.space_before = Pt(0)
    r(p_class, "{{ project.custom.classification or '' }}", pt=7.5,
      color=RGBColor(0x88, 0xAA, 0xCC))

    # Row 1: main body — navy gradient
    r1 = tbl.rows[1]
    r1.height = Cm(16)
    c1 = r1.cells[0]
    set_cell_bg(c1, "1e4f7a")
    no_cell_borders(c1)
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    c1.paragraphs[0].clear()

    def cp(text, pt, bold=False, color=WHITE, after=4, indent=1.0):
        p = c1.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(after)
        p.paragraph_format.left_indent  = Cm(indent)
        r(p, text, bold=bold, pt=pt, color=color)

    cp("Penetration Test Report", 24, bold=True, after=4)
    cp("{{ project.name }}", 16, color=RGBColor(0xBB, 0xD4, 0xE8), after=16)

    meta = [
        ("CLIENT",      "{{ project.client_name or '—' }}"),
        ("PREPARED BY", "{{ branding.footer_text or 'Security Team' }}"),
        ("PERIOD",      "{{ project.start_date }} – {{ project.end_date or 'Ongoing' }}"),
        ("STATUS",      "{{ project.status | upper }}"),
    ]
    for lbl, val in meta:
        p = c1.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(3)
        p.paragraph_format.left_indent  = Cm(1.0)
        rl = p.add_run(f"{lbl:<14}")
        rl.font.size = Pt(7.5)
        rl.font.color.rgb = RGBColor(0x88, 0xAA, 0xCC)
        rv = p.add_run(val)
        rv.font.size = Pt(9)
        rv.font.color.rgb = WHITE

    doc.add_page_break()


# ── Table of Contents ─────────────────────────────────────────────────────────

def build_toc(doc):
    section_heading(doc, "Table of Contents")
    for item in [
        "1. Executive Summary",
        "2. Scope & Methodology",
        "3. Findings Summary",
        "4. Detailed Findings",
        "5. Appendix",
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after  = Pt(2)
        r(p, item, pt=10)
        para_bottom_border(p, "d1d5db", sz=4)
    blank(doc)


# ── Executive Summary ─────────────────────────────────────────────────────────

def build_exec_summary(doc):
    section_heading(doc, "1. Executive Summary")

    # 5-column severity count boxes
    sev_data = [
        ("{{ counts.critical }}", "Critical", "dc2626"),
        ("{{ counts.high }}",     "High",     "ea580c"),
        ("{{ counts.medium }}",   "Medium",   "ca8a04"),
        ("{{ counts.low }}",      "Low",      "16a34a"),
        ("{{ counts.info }}",     "Info",     "0284c7"),
    ]
    tbl = doc.add_table(rows=2, cols=5)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    col_w = Inches(1.18)
    for col in tbl.columns:
        for cell in col.cells:
            cell.width = col_w

    for i, (ph, lbl, hx) in enumerate(sev_data):
        c_top = tbl.rows[0].cells[i]
        set_cell_bg(c_top, hx)
        no_cell_borders(c_top)
        tbl.rows[0].height = Cm(1.4)
        p = c_top.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r(p, ph, bold=True, pt=18, color=WHITE)

        c_bot = tbl.rows[1].cells[i]
        set_cell_bg(c_bot, hx)
        no_cell_borders(c_bot)
        tbl.rows[1].height = Cm(0.6)
        p2 = c_bot.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r(p2, lbl.upper(), pt=7, color=WHITE)

    blank(doc, 8)
    label_heading(doc, "Executive Summary")
    body_para(doc, "{{ project.executive_summary }}")


# ── Scope & Methodology ───────────────────────────────────────────────────────

def build_scope(doc):
    section_heading(doc, "2. Scope & Methodology")
    label_heading(doc, "Scope")
    body_para(doc, "{{ project.scope }}")
    label_heading(doc, "Methodology")
    body_para(doc, "{{ project.methodology }}")


# ── Findings Summary ──────────────────────────────────────────────────────────

def build_findings_summary(doc):
    section_heading(doc, "3. Findings Summary")

    # docxtpl greedy-regex rule: each {%tr tag must be the ONLY {%tr in its row.
    # Structure: header | for-row (invisible) | body-row (repeated) | endfor-row (invisible)
    tbl = doc.add_table(rows=4, cols=5)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT

    widths = [Cm(1.0), Cm(7.8), Cm(2.6), Cm(1.8), Cm(1.8)]
    for i, w in enumerate(widths):
        for cell in tbl.columns[i].cells:
            cell.width = w

    # Row 0: header
    for i, h in enumerate(["#", "Title", "Severity", "CVSS", "Status"]):
        c = tbl.rows[0].cells[i]
        set_cell_bg(c, "1a3a5c")
        no_cell_borders(c)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i != 1 else WD_ALIGN_PARAGRAPH.LEFT
        r(p, h, bold=True, pt=9, color=WHITE)

    # Row 1: for-row — ONLY the {%tr for %} tag, 1pt white text (invisible)
    for_row = tbl.rows[1]
    for_row.height = Cm(0.01)
    c0 = for_row.cells[0]
    no_cell_borders(c0)
    set_cell_bg(c0, "ffffff")
    p = c0.paragraphs[0]
    r(p, "{%tr for finding in findings %}", pt=1, color=WHITE)
    for i in range(1, 5):
        c = for_row.cells[i]
        no_cell_borders(c)
        set_cell_bg(c, "ffffff")

    # Row 2: body-row — actual data, repeated per finding
    body_row = tbl.rows[2]
    body_data = [
        ("{{ loop.index }}",              WD_ALIGN_PARAGRAPH.CENTER),
        ("{{ finding.title }}",           WD_ALIGN_PARAGRAPH.LEFT),
        ("{{ finding.severity_label }}", WD_ALIGN_PARAGRAPH.CENTER),
        ("{{ finding.cvss_score or '—' }}", WD_ALIGN_PARAGRAPH.CENTER),
        ("{{ finding.status | title }}", WD_ALIGN_PARAGRAPH.CENTER),
    ]
    for i, (text, align) in enumerate(body_data):
        c = body_row.cells[i]
        no_cell_borders(c)
        bg = "f9fafb" if i % 2 == 0 else "ffffff"
        set_cell_bg(c, bg)
        p = c.paragraphs[0]
        p.alignment = align
        r(p, text, pt=9)

    # Row 3: endfor-row — ONLY the {%tr endfor %} tag, 1pt white text (invisible)
    end_row = tbl.rows[3]
    end_row.height = Cm(0.01)
    c_last = end_row.cells[4]
    no_cell_borders(c_last)
    set_cell_bg(c_last, "ffffff")
    p = c_last.paragraphs[0]
    r(p, "{%tr endfor %}", pt=1, color=WHITE)
    for i in range(4):
        c = end_row.cells[i]
        no_cell_borders(c)
        set_cell_bg(c, "ffffff")

    blank(doc)


# ── Detailed Findings ─────────────────────────────────────────────────────────
#
# Uses {%p for %} / {%p endfor %} — must be paragraph-only (no nested tables).

def build_findings_detail(doc):
    section_heading(doc, "4. Detailed Findings")

    # ── Loop open (invisible 1pt white run) ──
    p_open = doc.add_paragraph()
    p_open.paragraph_format.space_before = Pt(0)
    p_open.paragraph_format.space_after  = Pt(0)
    r(p_open, "{%p for finding in findings %}", pt=1, color=WHITE)

    # ── Finding number + title ──
    p_num = doc.add_paragraph()
    p_num.paragraph_format.space_before = Pt(10)
    p_num.paragraph_format.space_after  = Pt(1)
    r(p_num, "FINDING {{ loop.index }}", bold=True, pt=7.5, color=GRAY_MID)

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after  = Pt(4)
    r(p_title, "{{ finding.title }}", bold=True, pt=13, color=NAVY)
    para_bottom_border(p_title, "1a3a5c", sz=12)

    # ── Meta line ──
    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_before = Pt(3)
    p_meta.paragraph_format.space_after  = Pt(6)
    r(p_meta, "Severity: ", bold=True, pt=9, color=GRAY_MID)
    r(p_meta, "{{ finding.severity_label }}", bold=True, pt=9, color=NAVY)
    r(p_meta, "    CVSS: ", pt=9, color=GRAY_MID)
    r(p_meta, "{{ finding.cvss_score or '—' }}", bold=True, pt=9)
    r(p_meta, "    Vector: ", pt=9, color=GRAY_MID)
    r(p_meta, "{{ finding.cvss_vector or '—' }}", pt=8, mono=True)
    r(p_meta, "    Status: ", pt=9, color=GRAY_MID)
    r(p_meta, "{{ finding.status | title }}", pt=9)

    # ── Each section ──
    sections = [
        ("AFFECTED ASSETS",    "{{ finding.affected_assets | join(', ') or '—' }}", None,      GRAY_MID),
        ("DESCRIPTION",        "{{ finding.description }}",                          None,      GRAY_MID),
        ("IMPACT",             "{{ finding.impact }}",                               None,      GRAY_MID),
        ("STEPS TO REPRODUCE", "{{ finding.steps_to_reproduce }}",                   None,      GRAY_MID),
        ("RECOMMENDATION",     "{{ finding.recommendation }}",                       "f0fdf4",  GREEN_TXT),
        ("REFERENCES",         "{{ finding.references }}",                           None,      GRAY_MID),
    ]
    for lbl, ph, bg, lbl_color in sections:
        label_heading(doc, lbl, bg=bg, color=lbl_color)
        body_para(doc, ph, bg=bg)

    # ── Separator ──
    p_sep = doc.add_paragraph()
    p_sep.paragraph_format.space_before = Pt(6)
    p_sep.paragraph_format.space_after  = Pt(12)
    para_bottom_border(p_sep, "4a90a4", sz=6)

    # ── Loop close ──
    p_close = doc.add_paragraph()
    p_close.paragraph_format.space_before = Pt(0)
    p_close.paragraph_format.space_after  = Pt(0)
    r(p_close, "{%p endfor %}", pt=1, color=WHITE)


# ── Appendix ──────────────────────────────────────────────────────────────────

def build_appendix(doc):
    section_heading(doc, "5. Appendix")

    label_heading(doc, "Severity Rating Definitions")

    tbl = doc.add_table(rows=6, cols=3)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    for i, w in enumerate([Cm(2.8), Cm(3.2), Cm(9.0)]):
        for cell in tbl.columns[i].cells:
            cell.width = w

    for i, h in enumerate(["Severity", "CVSS Range", "Description"]):
        c = tbl.rows[0].cells[i]
        set_cell_bg(c, "1a3a5c")
        no_cell_borders(c)
        r(c.paragraphs[0], h, bold=True, pt=9, color=WHITE)

    rows_data = [
        ("Critical", "dc2626", "9.0–10.0", "Immediate exploitation possible; severe business impact."),
        ("High",     "ea580c", "7.0–8.9",  "Significant risk; exploitation likely without remediation."),
        ("Medium",   "ca8a04", "4.0–6.9",  "Moderate risk; exploitation under certain conditions."),
        ("Low",      "16a34a", "0.1–3.9",  "Limited impact; exploitation difficult or requires local access."),
        ("Info",     "0284c7", "N/A",       "Informational; no direct risk but worth noting."),
    ]
    for idx, (lbl, hx, rng, desc) in enumerate(rows_data):
        row = tbl.rows[idx + 1]
        bg = "f9fafb" if idx % 2 == 0 else "ffffff"
        c0, c1, c2 = row.cells[0], row.cells[1], row.cells[2]
        set_cell_bg(c0, hx); no_cell_borders(c0)
        r(c0.paragraphs[0], lbl, bold=True, pt=9, color=WHITE)
        set_cell_bg(c1, bg); no_cell_borders(c1)
        r(c1.paragraphs[0], rng, pt=9)
        set_cell_bg(c2, bg); no_cell_borders(c2)
        r(c2.paragraphs[0], desc, pt=9)

    blank(doc, 12)
    label_heading(doc, "Document Control")

    tbl2 = doc.add_table(rows=4, cols=2)
    tbl2.style = "Table Grid"
    tbl2.alignment = WD_TABLE_ALIGNMENT.LEFT
    for cell in tbl2.columns[0].cells:
        cell.width = Cm(4.5)
    for cell in tbl2.columns[1].cells:
        cell.width = Cm(10.5)

    ctrl = [
        ("Report Date",    "{{ now }}"),
        ("Prepared By",    "{{ branding.footer_text or '—' }}"),
        ("Total Findings", "{{ counts.total }}"),
        ("Classification", "{{ project.custom.classification or '—' }}"),
    ]
    for idx, (lbl, val) in enumerate(ctrl):
        bg = "f9fafb" if idx % 2 == 0 else "ffffff"
        c0, c1 = tbl2.rows[idx].cells[0], tbl2.rows[idx].cells[1]
        set_cell_bg(c0, bg); no_cell_borders(c0)
        r(c0.paragraphs[0], lbl, bold=True, pt=9, color=GRAY_DARK)
        set_cell_bg(c1, bg); no_cell_borders(c1)
        r(c1.paragraphs[0], val, pt=9)


# ── Build ─────────────────────────────────────────────────────────────────────

def build():
    doc = Document()
    # Remove the default empty paragraph Word adds
    for p in list(doc.paragraphs):
        p._element.getparent().remove(p._element)

    setup_page(doc)
    build_cover(doc)
    build_toc(doc)
    build_exec_summary(doc)
    build_scope(doc)
    build_findings_summary(doc)
    build_findings_detail(doc)
    build_appendix(doc)

    doc.save(OUT)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    build()
