"""
Inline-image injection for DOCX exports.

Flow
----
1.  Before docxtpl renders, call ``mark_screenshot_imgs(html)`` to replace
    ``<img src="/api/v1/assets/{uuid}">`` tags with ``[SCREENSHOT:uuid]``
    markers in the plain-text field values.

2.  After docxtpl renders and saves, call ``inject_screenshots(docx_bytes, db)``
    to replace every ``[SCREENSHOT:uuid]`` marker in the OOXML with a real
    inline image run.
"""
from __future__ import annotations

import copy
import io
import os
import re
import uuid
import zipfile

from lxml import etree
from sqlalchemy.orm import Session

from app.exporters.context_builder import _BLOCK_TAG_RE, _HTML_TAG_RE, _MULTI_NEWLINE_RE

_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
_PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
_WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
_R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_IMG_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"

# Matches <img src="/api/v1/assets/{uuid}"> (absolute or relative)
_ASSET_IMG_RE = re.compile(
    r'<img\b[^>]*\bsrc=["\'](?:[^"\']*)?/api/v[^/]*/assets/'
    r'([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})'
    r'["\'][^>]*>',
    re.IGNORECASE,
)
_SCREENSHOT_MARKER_RE = re.compile(
    r'\[SCREENSHOT:([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\]'
)

# Max image width in EMU (1 inch = 914400 EMU); keep screenshots within page margins
_MAX_WIDTH_EMU = int(5.5 * 914400)   # 5.5 inches


def mark_screenshot_imgs(html: str) -> str:
    """
    Strip HTML like context_builder._strip_html but replace asset <img> tags
    with ``[SCREENSHOT:uuid]`` markers instead of discarding them.
    """
    if not html:
        return html

    def _img_to_marker(m: re.Match) -> str:
        return f"\n[SCREENSHOT:{m.group(1)}]\n"

    text = _ASSET_IMG_RE.sub(_img_to_marker, html)
    text = _BLOCK_TAG_RE.sub("\n", text)
    text = _HTML_TAG_RE.sub("", text)
    text = (
        text.replace("&amp;", "&")
            .replace("&lt;", "<")
            .replace("&gt;", ">")
            .replace("&quot;", '"')
            .replace("&#39;", "'")
            .replace("&nbsp;", " ")
    )
    text = _MULTI_NEWLINE_RE.sub("\n\n", text)
    return text.strip()


# ---------------------------------------------------------------------------
# Internal helpers for building OOXML image runs
# ---------------------------------------------------------------------------

_DXA_TO_EMU = 635  # 1 DXA = 914400/1440 EMU


def _image_emu(path: str, max_width_emu: int = _MAX_WIDTH_EMU) -> tuple[int, int]:
    """Return (cx, cy) in EMU for the image at *path*, capped to *max_width_emu*."""
    try:
        from PIL import Image
        with Image.open(path) as img:
            w_px, h_px = img.size
            dpi = img.info.get("dpi", (96, 96))
            dpi_x = dpi[0] if dpi[0] > 0 else 96
            dpi_y = dpi[1] if dpi[1] > 0 else 96
            cx = int(w_px / dpi_x * 914400)
            cy = int(h_px / dpi_y * 914400)
    except Exception:
        cx, cy = max_width_emu, int(max_width_emu * 9 / 16)

    if cx > max_width_emu:
        cy = int(cy * max_width_emu / cx)
        cx = max_width_emu
    return cx, cy


def _cell_max_width_emu(elem: etree._Element) -> int:
    """Walk up the OOXML parent chain to find the enclosing <w:tc> and return
    90 % of its declared width in EMU.  Falls back to _MAX_WIDTH_EMU."""
    p = elem.getparent()
    while p is not None:
        if p.tag == f"{{{_W}}}tc":
            tc_pr = p.find(f"{{{_W}}}tcPr")
            if tc_pr is not None:
                tc_w = tc_pr.find(f"{{{_W}}}tcW")
                if tc_w is not None:
                    try:
                        dxa = int(tc_w.get(f"{{{_W}}}w", 0))
                        if dxa > 0:
                            return int(dxa * _DXA_TO_EMU * 0.90)
                    except (ValueError, TypeError):
                        pass
            break
        p = p.getparent()
    return _MAX_WIDTH_EMU


def _next_rid(rels_xml: str) -> tuple[str, int]:
    nums = [int(x) for x in re.findall(r'Id="rId(\d+)"', rels_xml)]
    n = max(nums, default=10) + 1
    return f"rId{n}", n


def _add_rel(rels_xml: str, rid: str, img_media_name: str) -> str:
    entry = (
        f'<Relationship Id="{rid}" '
        f'Type="{_IMG_REL_TYPE}" '
        f'Target="media/{img_media_name}"/>'
    )
    return rels_xml.replace("</Relationships>", entry + "</Relationships>")


def _drawing_run_xml(rid: str, img_name: str, pic_id: int, cx: int, cy: int) -> str:
    """Return the OOXML string for a <w:r> containing an inline image."""
    return (
        f'<w:r xmlns:w="{_W}">'
        f'<w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0"'
        f' xmlns:wp="{_WP}">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{pic_id}" name="{img_name}"/>'
        f'<wp:cNvGraphicFramePr>'
        f'<a:graphicFrameLocks xmlns:a="{_A}" noChangeAspect="1"/>'
        f'</wp:cNvGraphicFramePr>'
        f'<a:graphic xmlns:a="{_A}">'
        f'<a:graphicData uri="{_PIC}">'
        f'<pic:pic xmlns:pic="{_PIC}">'
        f'<pic:nvPicPr>'
        f'<pic:cNvPr id="{pic_id}" name="{img_name}"/>'
        f'<pic:cNvPicPr/>'
        f'</pic:nvPicPr>'
        f'<pic:blipFill>'
        f'<a:blip xmlns:r="{_R_NS}" r:embed="{rid}"/>'
        f'<a:stretch><a:fillRect/></a:stretch>'
        f'</pic:blipFill>'
        f'<pic:spPr>'
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'</pic:spPr>'
        f'</pic:pic>'
        f'</a:graphicData>'
        f'</a:graphic>'
        f'</wp:inline>'
        f'</w:drawing>'
        f'</w:r>'
    )


# ---------------------------------------------------------------------------
# Public post-processor
# ---------------------------------------------------------------------------

def inject_screenshots(docx_bytes: bytes, db: Session) -> bytes:
    """
    Scan the rendered DOCX for ``[SCREENSHOT:uuid]`` markers and replace each
    with an inline image run loaded from the matching Asset record.
    """
    # DOCX is a ZIP — the XML inside is compressed, so we must unzip first.
    with zipfile.ZipFile(io.BytesIO(docx_bytes)) as z:
        all_files = {name: z.read(name) for name in z.namelist()}

    xml_bytes = all_files.get("word/document.xml", b"")
    if not xml_bytes or b"[SCREENSHOT:" not in xml_bytes:
        return docx_bytes

    rels_raw = all_files.get("word/_rels/document.xml.rels", b"")
    rels_xml = rels_raw.decode("utf-8", errors="replace")

    tree = etree.fromstring(xml_bytes)
    modified = False
    pic_id_seq = [1000]  # unique IDs for docPr / pic elements

    from app.models.asset import Asset as AssetModel

    # Process at the <w:r> (run) level — a single run may contain multiple
    # <w:t> children and therefore multiple screenshot markers.  Iterating
    # over <w:t> elements and removing the parent run while still iterating
    # would break the parent-chain for sibling <w:t> nodes in the same run.
    seen_runs: set[int] = set()
    for t_elem in list(tree.iter(f"{{{_W}}}t")):
        if not t_elem.text or "[SCREENSHOT:" not in t_elem.text:
            continue

        r_elem = t_elem.getparent()
        if r_elem is None or r_elem.tag != f"{{{_W}}}r":
            continue
        if id(r_elem) in seen_runs:
            continue  # already processed this run
        seen_runs.add(id(r_elem))

        p_elem = r_elem.getparent()
        if p_elem is None:
            continue

        # Concatenate ALL <w:t> text inside this run so we see every marker
        full_text = "".join(t.text or "" for t in r_elem.iter(f"{{{_W}}}t"))
        if "[SCREENSHOT:" not in full_text:
            continue

        # Split: even indices = plain text, odd indices = asset UUIDs
        segments = _SCREENSHOT_MARKER_RE.split(full_text)

        r_idx = list(p_elem).index(r_elem)
        new_elements: list[etree._Element] = []

        # Preserve run properties (font, size, colour …) for text segments
        rpr = r_elem.find(f"{{{_W}}}rPr")

        for seg_i, segment in enumerate(segments):
            if seg_i % 2 == 0:
                if segment:
                    new_r = etree.Element(f"{{{_W}}}r")
                    if rpr is not None:
                        new_r.append(copy.deepcopy(rpr))
                    new_t = etree.SubElement(new_r, f"{{{_W}}}t")
                    new_t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                    new_t.text = segment
                    new_elements.append(new_r)
            else:
                # Asset UUID
                try:
                    asset = db.query(AssetModel).filter(
                        AssetModel.id == uuid.UUID(segment)
                    ).first()
                    if asset is None or not os.path.exists(asset.path):
                        continue

                    ext = os.path.splitext(asset.path)[1].lower() or ".png"
                    rid, rid_num = _next_rid(rels_xml)
                    pic_id_seq[0] += 1
                    pic_id = pic_id_seq[0]
                    img_media_name = f"screenshot_{rid_num}{ext}"

                    with open(asset.path, "rb") as f:
                        all_files[f"word/media/{img_media_name}"] = f.read()

                    rels_xml = _add_rel(rels_xml, rid, img_media_name)
                    max_w = _cell_max_width_emu(r_elem)
                    cx, cy = _image_emu(asset.path, max_width_emu=max_w)

                    drawing_xml = _drawing_run_xml(rid, img_media_name, pic_id, cx, cy)
                    drawing_elem = etree.fromstring(drawing_xml)
                    new_elements.append(drawing_elem)
                    # Add a line break after the image so the next content
                    # starts on a new line inside the same cell paragraph.
                    br_r = etree.Element(f"{{{_W}}}r")
                    if rpr is not None:
                        br_r.append(copy.deepcopy(rpr))
                    etree.SubElement(br_r, f"{{{_W}}}br")
                    new_elements.append(br_r)
                    modified = True
                except Exception:
                    import traceback
                    traceback.print_exc()

        if not new_elements:
            continue

        # Swap the original run for the expanded elements in-place
        for elem in reversed(new_elements):
            p_elem.insert(r_idx, elem)
        p_elem.remove(r_elem)

    if not modified:
        return docx_bytes

    all_files["word/document.xml"] = etree.tostring(
        tree, xml_declaration=True, encoding="UTF-8", standalone=True
    )
    all_files["word/_rels/document.xml.rels"] = rels_xml.encode("utf-8")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as out:
        for name, data in all_files.items():
            out.writestr(name, data)
    buf.seek(0)
    return buf.read()
