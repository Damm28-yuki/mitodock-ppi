"""
Generates publication-grade Microsoft Word (.docx) manuscripts from frontend/paper.html (ID)
and frontend/paper_en.html (EN) using python-docx and BeautifulSoup.
"""

import os
from bs4 import BeautifulSoup, NavigableString
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

TEAL_HEX = "015E52"
TEAL_RGB = RGBColor(0x01, 0x5E, 0x52)
DARK_RGB = RGBColor(0x11, 0x18, 0x27)
MUTED_RGB = RGBColor(0x4B, 0x55, 0x63)


def _set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def _set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, color="D1D5DB"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="10" w:space="0" w:color="{TEAL_HEX}"/>'
        f'  <w:bottom w:val="single" w:sz="10" w:space="0" w:color="{TEAL_HEX}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def _add_formatted_runs(paragraph, tag, base_size=10.5, base_color=DARK_RGB):
    """Recursively add text runs preserving bold, italic, superscript, subscript, and code."""
    for child in tag.children:
        if isinstance(child, NavigableString):
            txt = str(child)
            if txt:
                r = paragraph.add_run(txt)
                r.font.size = Pt(base_size)
                r.font.color.rgb = base_color
        else:
            name = (child.name or "").lower()
            txt = child.get_text(" ", strip=False)
            if name in ("strong", "b"):
                r = paragraph.add_run(txt)
                r.bold = True
                r.font.size = Pt(base_size)
                r.font.color.rgb = base_color
            elif name in ("em", "i"):
                r = paragraph.add_run(txt)
                r.italic = True
                r.font.size = Pt(base_size)
                r.font.color.rgb = base_color
            elif name == "sup":
                r = paragraph.add_run(txt)
                r.font.superscript = True
                r.font.size = Pt(base_size)
                r.font.color.rgb = base_color
            elif name == "sub":
                r = paragraph.add_run(txt)
                r.font.subscript = True
                r.font.size = Pt(base_size)
                r.font.color.rgb = base_color
            elif name == "code":
                r = paragraph.add_run(txt)
                r.font.name = "Consolas"
                r.font.size = Pt(base_size - 1.0)
                r.font.color.rgb = TEAL_RGB
            elif name == "br":
                paragraph.add_run("\n")
            else:
                _add_formatted_runs(paragraph, child, base_size=base_size, base_color=base_color)


def _add_shaded_box(doc, title_text, paragraphs_tags, fill_hex="F4FBF8", border_hex=TEAL_HEX):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    _set_cell_shading(cell, fill_hex)
    _set_cell_margins(cell, top=120, bottom=120, left=180, right=160)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
        f'  <w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_after = Pt(4)
    if title_text:
        rt = p0.add_run(title_text)
        rt.bold = True
        rt.font.size = Pt(10)
        rt.font.color.rgb = TEAL_RGB
    for idx, ptag in enumerate(paragraphs_tags):
        p = cell.add_paragraph() if (title_text or idx > 0) else p0
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(4)
        _add_formatted_runs(p, ptag, base_size=9.5)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def html_paper_to_docx(html_path: str, docx_path: str):
    with open(html_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    article = soup.find("article", class_="paper-sheet")
    if not article:
        raise RuntimeError(f"Missing article.paper-sheet in {html_path}")

    doc = docx.Document()
    # Page setup: A4, clean 2.0 cm margins
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.0)
        sec.right_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = DARK_RGB

    for el in article.children:
        if isinstance(el, NavigableString):
            continue
        cls = el.get("class") or []
        name = (el.name or "").lower()

        if "journal-header" in cls:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run("  |  ".join(s.get_text(" ", strip=True) for s in el.find_all("span")))
            r.bold = True
            r.font.size = Pt(8.5)
            r.font.color.rgb = TEAL_RGB

        elif name == "h1":
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(el.get_text(" ", strip=True))
            r.bold = True
            r.font.size = Pt(16.5)
            r.font.color.rgb = DARK_RGB

        elif "subtitle-en" in cls:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(8)
            r = p.add_run(el.get_text(" ", strip=True))
            r.italic = True
            r.font.size = Pt(10.5)
            r.font.color.rgb = MUTED_RGB

        elif "authors" in cls:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            _add_formatted_runs(p, el, base_size=10.5, base_color=DARK_RGB)
            for run in p.runs:
                run.bold = True

        elif "affiliation" in cls:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(10)
            _add_formatted_runs(p, el, base_size=9.0, base_color=MUTED_RGB)

        elif "abstract-grid" in cls:
            for abox in el.find_all("section", class_="abstract-box"):
                h2 = abox.find("h2")
                title = h2.get_text(" ", strip=True) if h2 else "Abstract"
                ptags = [c for c in abox.children if getattr(c, "name", None) in ("p", "div")]
                is_en = "en" in (abox.get("class") or [])
                _add_shaded_box(doc, title, ptags, fill_hex="F8FAFC" if is_en else "F4FBF8", border_hex="1D6FA5" if is_en else TEAL_HEX)

        elif name == "section" and "abstract-box" in cls:
            h2 = el.find("h2")
            title = h2.get_text(" ", strip=True) if h2 else "Abstract"
            ptags = [c for c in el.children if getattr(c, "name", None) in ("p", "div")]
            _add_shaded_box(doc, title, ptags, fill_hex="F4FBF8", border_hex=TEAL_HEX)

        elif name == "h2":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(5)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(el.get_text(" ", strip=True))
            r.bold = True
            r.font.size = Pt(12.5)
            r.font.color.rgb = TEAL_RGB

        elif name == "h3":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(el.get_text(" ", strip=True))
            r.bold = True
            r.font.size = Pt(10.8)
            r.font.color.rgb = DARK_RGB

        elif name == "p":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_after = Pt(6)
            _add_formatted_runs(p, el, base_size=10.2)

        elif name in ("ol", "ul"):
            is_refs = "refs" in cls
            for idx, li in enumerate(el.find_all("li", recursive=False), 1):
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if is_refs else WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.left_indent = Cm(0.65)
                p.paragraph_format.first_line_indent = Cm(-0.45)
                p.paragraph_format.space_after = Pt(3 if is_refs else 4)
                prefix = f"{idx}. " if name == "ol" else "• "
                rp = p.add_run(prefix)
                rp.bold = not is_refs
                rp.font.size = Pt(8.8 if is_refs else 10.0)
                _add_formatted_runs(p, li, base_size=8.8 if is_refs else 10.0)

        elif "eq" in cls:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(el.get_text(" ", strip=True))
            r.font.name = "Cambria Math"
            r.font.size = Pt(10.0)
            r.font.color.rgb = TEAL_RGB

        elif name == "figure":
            cap = el.find("figcaption")
            box_p = BeautifulSoup(
                "<p><strong>[Pipeline Architecture Diagram — 5 Stages]</strong> "
                "1. Input &amp; Species (Human/Rat/Mouse, 12 Conditions, Optional .pdb/.cif) → "
                "2. Parallel Mining (ThreadPoolExecutor across 11+ Live Databases + TargetP 2.0/DeepLoc 2.1/DeepMito) → "
                "3A. STRING v12 &amp; Brandes Graph Topology (10 Core Hubs) + 3B. Real AlphaFold 3D SVD Docking &amp; 12 Perturbations (ΔΔG) → "
                "4. Consensus Verdict (Canonical / Non-Canonical / Non-Mito + Dual-Localization) → "
                "5. Interactive 3Dmol Stick Zoom, Three.js Mito 3D, AF3 JSON, CSV/JSON &amp; PDF/DOCX Reports.</p>",
                "html.parser",
            ).find("p")
            tags = [box_p] + ([cap] if cap else [])
            _add_shaded_box(doc, "FIGURE 1 — COMPUTATIONAL PIPELINE", tags, fill_hex="FAFDFC", border_hex=TEAL_HEX)

        elif name == "table":
            cap = el.find("caption")
            if cap:
                cp = doc.add_paragraph()
                cp.paragraph_format.space_before = Pt(6)
                cp.paragraph_format.space_after = Pt(4)
                cp.paragraph_format.keep_with_next = True
                r = cp.add_run(cap.get_text(" ", strip=True))
                r.bold = True
                r.font.size = Pt(9.2)
                r.font.color.rgb = DARK_RGB

            rows = el.find_all("tr")
            if not rows:
                continue
            ncols = max(len(tr.find_all(["th", "td"])) for tr in rows)
            tbl = doc.add_table(rows=len(rows), cols=ncols)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            _set_table_borders(tbl)

            for r_idx, tr in enumerate(rows):
                cells = tr.find_all(["th", "td"])
                is_header = r_idx == 0 and bool(tr.find("th"))
                for c_idx, td in enumerate(cells):
                    if c_idx >= ncols:
                        continue
                    cell = tbl.cell(r_idx, c_idx)
                    _set_cell_margins(cell, top=65, bottom=65, left=90, right=90)
                    p = cell.paragraphs[0]
                    p.paragraph_format.space_after = Pt(0)
                    if is_header:
                        _set_cell_shading(cell, TEAL_HEX)
                        r = p.add_run(td.get_text(" ", strip=True))
                        r.bold = True
                        r.font.size = Pt(8.3)
                        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    else:
                        if r_idx % 2 == 0:
                            _set_cell_shading(cell, "F8FAFB")
                        _add_formatted_runs(p, td, base_size=8.2, base_color=DARK_RGB)

            sp = doc.add_paragraph()
            sp.paragraph_format.space_after = Pt(4)

        elif "callout" in cls:
            _add_shaded_box(doc, "", [el], fill_hex="FFFBEB", border_hex="D97706")

    os.makedirs(os.path.dirname(docx_path), exist_ok=True)
    doc.save(docx_path)
    print(f"Generated DOCX: {docx_path} ({os.path.getsize(docx_path)} bytes)")


if __name__ == "__main__":
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    html_paper_to_docx(
        os.path.join(base, "frontend", "paper.html"),
        os.path.join(base, "docs", "MitoDock_PPI_Paper_ID.docx"),
    )
    html_paper_to_docx(
        os.path.join(base, "frontend", "paper_en.html"),
        os.path.join(base, "docs", "MitoDock_PPI_Paper_EN.docx"),
    )
