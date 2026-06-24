"""
DOCX Table of Contents fixer.

1. Adds <w:updateFields> to settings.xml (Word auto-refreshes page numbers on open).
2. Detects the TOC placeholder — supports both:
     a) Field-based:  <w:p> containing instrText with "TOC"
     b) SDT-based:    <w:sdt> with <w:docPartGallery val="Table of Contents"/>
3. Collects heading paragraphs that appear AFTER the TOC, outside table cells.
   Only paragraphs with an explicit Word heading style are included:
     - w:pStyle = Heading1  -> Level 1
     - w:pStyle = Heading2  -> Level 2
     - w:pStyle = Heading3  -> Level 3
   All other paragraphs are skipped regardless of bold or font size.
4. Adds <w:outlineLvl> so Word's TOC field can find them.
5. Pre-populates the TOC with clean three-level entries using PAGEREF fields.
   Page numbers are placeholder "1"; Word updates them on open.
"""
from __future__ import annotations

import copy
import io
import zipfile

from lxml import etree

_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

_PAGE_NUM_TAB = "9026"   # right-align tab stop in DXA (~6.27 in)
_FONT = "Times New Roman"

# Indents in DXA per level (level 1 = 0, level 2 = 0.25 in, level 3 = 0.5 in)
_INDENT = {1: "0", 2: "360", 3: "720"}

# Mapping from lowercased pStyle value -> TOC level
_STYLE_LEVEL: dict[str, int] = {
    "heading1": 1, "heading 1": 1,
    "heading2": 2, "heading 2": 2,
    "heading3": 3, "heading 3": 3,
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _in_table(elem: etree._Element) -> bool:
    p = elem.getparent()
    while p is not None:
        if p.tag == f"{{{_W}}}tc":
            return True
        p = p.getparent()
    return False


def _para_style(p: etree._Element) -> str:
    """Return the lowercased pStyle val of a paragraph, or ''."""
    pPr = p.find(f"{{{_W}}}pPr")
    if pPr is None:
        return ""
    pStyle = pPr.find(f"{{{_W}}}pStyle")
    if pStyle is None:
        return ""
    return (pStyle.get(f"{{{_W}}}val") or "").lower()


# ---------------------------------------------------------------------------
# Find the TOC anchor element
# ---------------------------------------------------------------------------

def _find_toc(tree: etree._Element) -> tuple[etree._Element | None, str]:
    """
    Return (element, kind) where kind is 'sdt', 'field', or '' if not found.
    Checks SDT-based TOC first (modern Word templates), then field-based.
    """
    # SDT-based: <w:sdt> with <w:docPartGallery val="Table of Contents"/>
    for sdt in tree.iter(f"{{{_W}}}sdt"):
        sdtPr = sdt.find(f"{{{_W}}}sdtPr")
        if sdtPr is None:
            continue
        gallery = sdtPr.find(f".//{{{_W}}}docPartGallery")
        if gallery is not None and "Table of Contents" in (gallery.get(f"{{{_W}}}val") or ""):
            return sdt, "sdt"

    # Field-based: <w:p> with instrText containing "TOC"
    for p in tree.iter(f"{{{_W}}}p"):
        if any("TOC" in (t.text or "") for t in p.iter(f"{{{_W}}}instrText")):
            return p, "field"

    return None, ""


# ---------------------------------------------------------------------------
# Collect headings after the TOC anchor
# ---------------------------------------------------------------------------

def _collect_headings(
    tree: etree._Element,
    toc_anchor: etree._Element,
) -> list[tuple[etree._Element, str, int]]:
    """
    Return (paragraph, text, level) for Heading1/2/3 paragraphs that appear
    after *toc_anchor* in document order and are outside table cells.
    Everything else is skipped.
    """
    all_elems = list(tree.iter())
    try:
        anchor_pos = all_elems.index(toc_anchor)
    except ValueError:
        anchor_pos = 0

    headings: list[tuple[etree._Element, str, int]] = []
    for elem in all_elems[anchor_pos + 1:]:
        if elem.tag != f"{{{_W}}}p":
            continue
        if _in_table(elem):
            continue

        level = _STYLE_LEVEL.get(_para_style(elem))
        if level is None:
            continue

        text = "".join(t.text or "" for t in elem.iter(f"{{{_W}}}t")).strip()
        if not text:
            continue

        headings.append((elem, text, level))

    return headings


# ---------------------------------------------------------------------------
# Add outline levels to heading paragraphs
# ---------------------------------------------------------------------------

def _add_outline_levels(headings: list[tuple[etree._Element, str, int]]) -> None:
    for p_elem, _text, level in headings:
        pPr = p_elem.find(f"{{{_W}}}pPr")
        if pPr is None:
            pPr = etree.Element(f"{{{_W}}}pPr")
            p_elem.insert(0, pPr)
        if pPr.find(f"{{{_W}}}outlineLvl") is None:
            ol = etree.SubElement(pPr, f"{{{_W}}}outlineLvl")
            ol.set(f"{{{_W}}}val", str(level - 1))   # level 1->"0", 2->"1", 3->"2"


# ---------------------------------------------------------------------------
# Build a single TOC entry <w:p>
# ---------------------------------------------------------------------------

def _toc_entry_para(text: str, anchor: str, level: int) -> etree._Element:
    """
    Return a clean <w:p> for one TOC entry.
    - Times New Roman 11 pt, white background, no borders
    - Indented according to level (level 1: none, 2: 0.25 in, 3: 0.5 in)
    - Right-aligned dot-leader tab for page number
    - PAGEREF field with placeholder "1" (Word updates on open)
    """
    p = etree.Element(f"{{{_W}}}p")

    pPr = etree.SubElement(p, f"{{{_W}}}pPr")
    etree.SubElement(pPr, f"{{{_W}}}keepNext")

    pBdr = etree.SubElement(pPr, f"{{{_W}}}pBdr")
    for side in ("top", "left", "bottom", "right"):
        bd = etree.SubElement(pBdr, f"{{{_W}}}{side}")
        bd.set(f"{{{_W}}}val", "none")
        bd.set(f"{{{_W}}}sz", "0")
        bd.set(f"{{{_W}}}space", "0")
        bd.set(f"{{{_W}}}color", "auto")

    shd = etree.SubElement(pPr, f"{{{_W}}}shd")
    shd.set(f"{{{_W}}}val", "clear")
    shd.set(f"{{{_W}}}color", "auto")
    shd.set(f"{{{_W}}}fill", "FFFFFF")

    spacing = etree.SubElement(pPr, f"{{{_W}}}spacing")
    spacing.set(f"{{{_W}}}before", "80")
    spacing.set(f"{{{_W}}}after", "80")
    spacing.set(f"{{{_W}}}lineRule", "auto")
    spacing.set(f"{{{_W}}}line", "240")

    indent = _INDENT.get(level, "0")
    if indent != "0":
        ind = etree.SubElement(pPr, f"{{{_W}}}ind")
        ind.set(f"{{{_W}}}left", indent)

    tabs = etree.SubElement(pPr, f"{{{_W}}}tabs")
    tab = etree.SubElement(tabs, f"{{{_W}}}tab")
    tab.set(f"{{{_W}}}val", "right")
    tab.set(f"{{{_W}}}leader", "dot")
    tab.set(f"{{{_W}}}pos", _PAGE_NUM_TAB)

    def _rpr() -> etree._Element:
        rPr = etree.Element(f"{{{_W}}}rPr")
        fonts = etree.SubElement(rPr, f"{{{_W}}}rFonts")
        for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
            fonts.set(f"{{{_W}}}{attr}", _FONT)
        etree.SubElement(rPr, f"{{{_W}}}noProof")
        sz = etree.SubElement(rPr, f"{{{_W}}}sz")
        sz.set(f"{{{_W}}}val", "22")
        szCs = etree.SubElement(rPr, f"{{{_W}}}szCs")
        szCs.set(f"{{{_W}}}val", "22")
        shd2 = etree.SubElement(rPr, f"{{{_W}}}shd")
        shd2.set(f"{{{_W}}}val", "clear")
        shd2.set(f"{{{_W}}}color", "auto")
        shd2.set(f"{{{_W}}}fill", "FFFFFF")
        return rPr

    r_text = etree.SubElement(p, f"{{{_W}}}r")
    r_text.append(_rpr())
    t = etree.SubElement(r_text, f"{{{_W}}}t")
    t.set(_XML_SPACE, "preserve")
    t.text = text

    r_tab = etree.SubElement(p, f"{{{_W}}}r")
    r_tab.append(_rpr())
    etree.SubElement(r_tab, f"{{{_W}}}tab")

    r_begin = etree.SubElement(p, f"{{{_W}}}r")
    r_begin.append(_rpr())
    fc_begin = etree.SubElement(r_begin, f"{{{_W}}}fldChar")
    fc_begin.set(f"{{{_W}}}fldCharType", "begin")

    r_instr = etree.SubElement(p, f"{{{_W}}}r")
    r_instr.append(_rpr())
    instr = etree.SubElement(r_instr, f"{{{_W}}}instrText")
    instr.set(_XML_SPACE, "preserve")
    instr.text = f" PAGEREF {anchor} \\h "

    r_sep = etree.SubElement(p, f"{{{_W}}}r")
    r_sep.append(_rpr())
    fc_sep = etree.SubElement(r_sep, f"{{{_W}}}fldChar")
    fc_sep.set(f"{{{_W}}}fldCharType", "separate")

    r_num = etree.SubElement(p, f"{{{_W}}}r")
    r_num.append(_rpr())
    t_num = etree.SubElement(r_num, f"{{{_W}}}t")
    t_num.text = "1"

    r_end = etree.SubElement(p, f"{{{_W}}}r")
    r_end.append(_rpr())
    fc_end = etree.SubElement(r_end, f"{{{_W}}}fldChar")
    fc_end.set(f"{{{_W}}}fldCharType", "end")

    return p


# ---------------------------------------------------------------------------
# Stamp bookmarks and build entry paragraphs
# ---------------------------------------------------------------------------

def _build_entries(
    headings: list[tuple[etree._Element, str, int]],
) -> list[etree._Element]:
    """Stamp bookmark start/end onto each heading and return TOC entry <w:p> list."""
    entry_paras = []
    for idx, (p_elem, text, level) in enumerate(headings):
        anchor = f"_Toc{1000 + idx}"
        bm_start = etree.Element(f"{{{_W}}}bookmarkStart")
        bm_start.set(f"{{{_W}}}id", str(200 + idx))
        bm_start.set(f"{{{_W}}}name", anchor)
        bm_end = etree.Element(f"{{{_W}}}bookmarkEnd")
        bm_end.set(f"{{{_W}}}id", str(200 + idx))
        p_elem.insert(0, bm_start)
        p_elem.append(bm_end)
        entry_paras.append(_toc_entry_para(text, anchor, level))
    return entry_paras


# ---------------------------------------------------------------------------
# Rebuild — field-based TOC
# ---------------------------------------------------------------------------

def _rebuild_toc_field(
    toc_para: etree._Element,
    headings: list[tuple[etree._Element, str, int]],
) -> None:
    parent = toc_para.getparent()
    if parent is None:
        return

    children = list(toc_para)
    sep_idx = end_idx = None
    for i, child in enumerate(children):
        if child.tag != f"{{{_W}}}r":
            continue
        fc = child.find(f"{{{_W}}}fldChar")
        if fc is None:
            continue
        ftype = fc.get(f"{{{_W}}}fldCharType", "")
        if ftype == "separate":
            sep_idx = i
        elif ftype == "end":
            end_idx = i

    toc_idx = list(parent).index(toc_para)

    para_start = etree.Element(f"{{{_W}}}p")
    pPr_orig = toc_para.find(f"{{{_W}}}pPr")
    if pPr_orig is not None:
        para_start.append(copy.deepcopy(pPr_orig))
    for child in children[:sep_idx + 1] if sep_idx is not None else children:
        para_start.append(copy.deepcopy(child))

    para_end = etree.Element(f"{{{_W}}}p")
    if end_idx is not None:
        para_end.append(copy.deepcopy(children[end_idx]))

    entry_paras = _build_entries(headings)

    parent.remove(toc_para)
    for i, node in enumerate([para_start] + entry_paras + [para_end]):
        parent.insert(toc_idx + i, node)


# ---------------------------------------------------------------------------
# Rebuild — SDT-based TOC
# ---------------------------------------------------------------------------

def _rebuild_toc_sdt(
    sdt: etree._Element,
    headings: list[tuple[etree._Element, str, int]],
) -> None:
    sdtContent = sdt.find(f"{{{_W}}}sdtContent")
    if sdtContent is None:
        return

    # Preserve the TOCHeading paragraph
    toc_heading_para = None
    for p in sdtContent.findall(f"{{{_W}}}p"):
        style = _para_style(p)
        if "tocheading" in style or "toc heading" in style:
            toc_heading_para = copy.deepcopy(p)
            break

    for child in list(sdtContent):
        sdtContent.remove(child)

    if toc_heading_para is not None:
        sdtContent.append(toc_heading_para)

    for entry in _build_entries(headings):
        sdtContent.append(entry)


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def fix_toc(docx_bytes: bytes) -> bytes:
    with zipfile.ZipFile(io.BytesIO(docx_bytes)) as z:
        all_files = {n: z.read(n) for n in z.namelist()}

    changed = False

    # 1. Add updateFields to settings.xml
    settings_raw = all_files.get("word/settings.xml", b"")
    settings_xml = settings_raw.decode("utf-8", errors="replace")
    if "<w:updateFields" not in settings_xml:
        settings_xml = settings_xml.replace(
            "</w:settings>",
            '<w:updateFields w:val="true"/></w:settings>',
        )
        all_files["word/settings.xml"] = settings_xml.encode("utf-8")
        changed = True

    # 2. Patch document.xml
    doc_xml = all_files.get("word/document.xml", b"")
    if doc_xml:
        try:
            tree = etree.fromstring(doc_xml)

            toc_elem, kind = _find_toc(tree)
            if toc_elem is not None:
                headings = _collect_headings(tree, toc_elem)
                if headings:
                    _add_outline_levels(headings)
                    if kind == "sdt":
                        _rebuild_toc_sdt(toc_elem, headings)
                    else:
                        _rebuild_toc_field(toc_elem, headings)
                    all_files["word/document.xml"] = etree.tostring(
                        tree, xml_declaration=True, encoding="UTF-8", standalone=True
                    )
                    changed = True
        except Exception:
            import traceback
            traceback.print_exc()

    if not changed:
        return docx_bytes

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as out:
        for name, data in all_files.items():
            out.writestr(name, data)
    buf.seek(0)
    return buf.read()
