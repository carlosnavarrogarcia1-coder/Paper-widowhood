from __future__ import annotations

import math
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCS = PROJECT_ROOT / "docs"
SOURCE_MD = DOCS / "manuscript_retirement_eligibility_mental_health_compact.md"
OUT_DOCX = DOCS / "manuscript_retirement_eligibility_mental_health_compact_submit.docx"
FIGURES = [
    (DOCS / "figures" / "figure_spain_institutional_schedule.svg", "FIGURE 1 | Spanish pension reform schedule."),
    (DOCS / "figures" / "figure_1_first_stage.svg", "FIGURE 2 | Legal retirement eligibility and reported retirement."),
    (DOCS / "figures" / "figure_spain_retired_event_study.svg", "FIGURE 3 | Event-study estimates for reported retirement in Spain."),
    (DOCS / "figures" / "figure_spain_eurod_event_study.svg", "FIGURE 4 | Event-study estimates for EURO-D depressive symptoms in Spain."),
    (DOCS / "figures" / "figure_spain_adl_event_study.svg", "FIGURE 5 | Event-study estimates for ADL limitations in Spain."),
    (DOCS / "figures" / "figure_spain_eurod_robustness.svg", "FIGURE 6 | EURO-D robustness and placebo thresholds in Spain."),
    (DOCS / "figures" / "figure_spain_eurod_pretrend_levels.svg", "FIGURE 7 | EURO-D raw mean levels by time to eligibility."),
]

NS_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
EMU_PER_INCH = 914400


def twips_to_pt(twips: int) -> str:
    return str(int(round(twips / 20)))


def emu(inches: float) -> int:
    return int(round(inches * EMU_PER_INCH))


def svg_dims(svg_path: Path) -> tuple[int, int]:
    text = svg_path.read_text(encoding="utf-8", errors="ignore")
    m_w = re.search(r'width="([0-9.]+)"', text)
    m_h = re.search(r'height="([0-9.]+)"', text)
    if not m_w or not m_h:
        return 900, 540
    return int(float(m_w.group(1))), int(float(m_h.group(1)))


def inline_runs(text: str) -> str:
    if not text:
        return ""
    pattern = re.compile(r"(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)")
    out: list[str] = []
    pos = 0
    for match in pattern.finditer(text):
        if match.start() > pos:
            out.append(run_xml(text[pos:match.start()]))
        token = match.group(0)
        if token.startswith("`"):
            out.append(run_xml(token[1:-1], mono=True))
        elif token.startswith("**"):
            out.append(run_xml(token[2:-2], bold=True))
        else:
            out.append(run_xml(token[1:-1], italic=True))
        pos = match.end()
    if pos < len(text):
        out.append(run_xml(text[pos:]))
    return "".join(out)


def latex_to_display(text: str) -> str:
    replacements = [
        (r"\begin{equation}", ""),
        (r"\end{equation}", ""),
        (r"\mathbf{1}", "1"),
        (r"\sum_{k}", "Σ_k"),
        (r"\alpha", "α"),
        (r"\beta", "β"),
        (r"\gamma", "γ"),
        (r"\delta", "δ"),
        (r"\varepsilon", "ε"),
        (r"\ge", "≥"),
        (r"\in", "∈"),
        (r"\_", "_"),
        (r"\,", " "),
        (r"\{", "["),
        (r"\}", "]"),
        (r"\left", ""),
        (r"\right", ""),
    ]
    out = text
    for old, new in replacements:
        out = out.replace(old, new)
    out = out.replace("\\", "")
    out = re.sub(r"\s+", " ", out).strip()
    return out


def looks_like_display_equation(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return False
    if stripped.startswith(("Y_it =", "eligible_it =", "with eligible_it =")):
        return True
    if "Σ_k" in stripped or "α" in stripped or "β" in stripped:
        return True
    return False


def run_xml(text: str, bold: bool = False, italic: bool = False, mono: bool = False, size: int | None = None) -> str:
    if not text:
        text = ""
    font = "Courier New" if mono else "Times New Roman"
    size_val = size if size is not None else (20 if mono else 22)
    rpr = [
        f'<w:rFonts w:ascii={quoteattr(font)} w:hAnsi={quoteattr(font)} w:cs={quoteattr(font)}/>',
        f"<w:sz w:val=\"{size_val}\"/>",
    ]
    if bold:
        rpr.append("<w:b/>")
    if italic:
        rpr.append("<w:i/>")
    return (
        "<w:r>"
        "<w:rPr>"
        + "".join(rpr)
        + "</w:rPr>"
        + f'<w:t xml:space="preserve">{escape(text)}</w:t>'
        + "</w:r>"
    )


def paragraph_xml(
    text: str = "",
    *,
    runs: str | None = None,
    align: str | None = None,
    after: int = 120,
    before: int = 0,
    first_line: int | None = None,
    left: int | None = None,
    right: int | None = None,
    mono: bool = False,
    bold: bool = False,
    italic: bool = False,
    size: int | None = None,
) -> str:
    ppr: list[str] = [f"<w:spacing w:after={quoteattr(str(after))} w:before={quoteattr(str(before))}/>"]
    if align:
        ppr.append(f"<w:jc w:val={quoteattr(align)}/>")
    ind: list[str] = []
    if first_line is not None:
        ind.append(f"w:firstLine={quoteattr(str(first_line))}")
    if left is not None:
        ind.append(f"w:left={quoteattr(str(left))}")
    if right is not None:
        ind.append(f"w:right={quoteattr(str(right))}")
    if ind:
        ppr.append("<w:ind " + " ".join(ind) + "/>")
    body = runs if runs is not None else run_xml(text, bold=bold, italic=italic, mono=mono, size=size)
    return "<w:p><w:pPr>" + "".join(ppr) + "</w:pPr>" + body + "</w:p>"


def bullet_paragraph(text: str, ordered: bool = False, number: int = 1) -> str:
    label = f"{number}. " if ordered else "- "
    return paragraph_xml(label + text, left=720, first_line=-360, after=40)


def heading_xml(text: str, level: int) -> str:
    if level == 1:
        return paragraph_xml(text, align="center", after=240, before=240, bold=True, size=32)
    if level == 2:
        if text.lower() in {"abstract", "references"}:
            return paragraph_xml(text.upper(), after=180, before=220, bold=True, size=26)
        return paragraph_xml(text, after=180, before=220, bold=True, size=28)
    return paragraph_xml(text, after=120, before=160, bold=True, size=24)


def image_paragraph(svg_path: Path, caption: str, rel_id: str, figure_no: int) -> str:
    width_px, height_px = svg_dims(svg_path)
    width_in = 6.3
    height_in = width_in * (height_px / width_px)
    cx = emu(width_in)
    cy = emu(height_in)
    name = svg_path.name
    drawing = f"""
<w:r>
  <w:drawing>
    <wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" distT="0" distB="0" distL="0" distR="0">
      <wp:extent cx="{cx}" cy="{cy}"/>
      <wp:docPr id="{figure_no}" name="{escape(name)}"/>
      <wp:cNvGraphicFramePr>
        <a:graphicFrameLocks xmlns:a="{NS_A}" noChangeAspect="1"/>
      </wp:cNvGraphicFramePr>
      <a:graphic xmlns:a="{NS_A}">
        <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
          <pic:pic xmlns:pic="{NS_PIC}">
            <pic:nvPicPr>
              <pic:cNvPr id="0" name="{escape(name)}"/>
              <pic:cNvPicPr/>
            </pic:nvPicPr>
            <pic:blipFill>
              <a:blip r:embed="{rel_id}" xmlns:r="{NS_R}"/>
              <a:stretch><a:fillRect/></a:stretch>
            </pic:blipFill>
            <pic:spPr>
              <a:xfrm>
                <a:off x="0" y="0"/>
                <a:ext cx="{cx}" cy="{cy}"/>
              </a:xfrm>
              <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
            </pic:spPr>
          </pic:pic>
        </a:graphicData>
      </a:graphic>
    </wp:inline>
  </w:drawing>
</w:r>
"""
    return (
        paragraph_xml(runs=drawing, align="center", after=60, before=120)
        + paragraph_xml(caption, align="left", after=180, before=0, size=18)
    )


def table_xml(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    cols = len(rows[0])
    widths = [3000] * cols
    tbl_pr = (
        "<w:tblPr>"
        "<w:tblW w:w=\"0\" w:type=\"auto\"/>"
        "<w:tblBorders>"
        "<w:top w:val=\"single\" w:sz=\"8\" w:space=\"0\" w:color=\"BFBFBF\"/>"
        "<w:bottom w:val=\"single\" w:sz=\"8\" w:space=\"0\" w:color=\"BFBFBF\"/>"
        "<w:insideH w:val=\"single\" w:sz=\"4\" w:space=\"0\" w:color=\"D9D9D9\"/>"
        "<w:insideV w:val=\"nil\"/>"
        "</w:tblBorders>"
        "</w:tblPr>"
    )
    grid = "<w:tblGrid>" + "".join(f"<w:gridCol w:w=\"{w}\"/>" for w in widths) + "</w:tblGrid>"

    def cell(text: str, header: bool = False) -> str:
        return (
            "<w:tc>"
            "<w:tcPr>"
            "<w:tcW w:w=\"0\" w:type=\"auto\"/>"
            "</w:tcPr>"
            + paragraph_xml(text, after=0, before=0, bold=header)
            + "</w:tc>"
        )

    body_rows = []
    for ridx, row in enumerate(rows):
        header = ridx == 0
        body_rows.append("<w:tr>" + "".join(cell(c, header=header) for c in row) + "</w:tr>")
    return "<w:tbl>" + tbl_pr + grid + "".join(body_rows) + "</w:tbl>"


def parse_markdown(md: str) -> list[str]:
    lines = md.splitlines()
    blocks: list[str] = []
    i = 0
    in_ul = False
    in_ol = False
    ol_num = 1

    def close_lists() -> None:
        nonlocal in_ul, in_ol, ol_num
        in_ul = False
        in_ol = False
        ol_num = 1

    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped:
            close_lists()
            i += 1
            continue

        if stripped.startswith("## 6. Results"):
            close_lists()
            for figure_no, (svg_path, caption) in enumerate(FIGURES, start=1):
                rel_id = f"rIdFig{figure_no}"
                blocks.append(image_paragraph(svg_path, caption, rel_id, figure_no))
            blocks.append(heading_xml("6. Results", 2))
            i += 1
            continue

        if stripped.startswith("# "):
            close_lists()
            blocks.append(paragraph_xml(stripped[2:], align="center", after=240, before=0, bold=True, size=36))
            i += 1
            continue

        if stripped.startswith("## "):
            close_lists()
            blocks.append(heading_xml(stripped[3:], 2))
            i += 1
            continue

        if stripped.startswith("### "):
            close_lists()
            blocks.append(heading_xml(stripped[4:], 3))
            i += 1
            continue

        if stripped.startswith("```"):
            close_lists()
            fence_lang = stripped[3:].strip().lower()
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if fence_lang == "latex":
                cleaned = [line.strip() for line in code_lines if line.strip() not in {"\\begin{equation}", "\\end{equation}"}]
                for line in cleaned:
                    if not line:
                        continue
                    blocks.append(paragraph_xml(latex_to_display(line), align="center", after=0, before=0, size=26))
            else:
                for line in code_lines:
                    blocks.append(paragraph_xml(line, mono=True, after=0, before=0, left=720))
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            close_lists()
            table_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            rows: list[list[str]] = []
            for ridx, line in enumerate(table_lines):
                if ridx == 1:
                    continue
                cells = [cell.strip() for cell in line.strip("|").split("|")]
                rows.append(cells)
            if rows:
                blocks.append(table_xml(rows))
            continue

        if stripped.startswith("- "):
            if not in_ul and not in_ol:
                close_lists()
                in_ul = True
            blocks.append(bullet_paragraph(stripped[2:], ordered=False))
            i += 1
            continue

        ordered = re.match(r"^\d+\.\s+(.*)$", stripped)
        if ordered:
            if not in_ol and not in_ul:
                close_lists()
                in_ol = True
            blocks.append(bullet_paragraph(ordered.group(1), ordered=True, number=ol_num))
            ol_num += 1
            i += 1
            continue

        if stripped.startswith(">"):
            close_lists()
            blocks.append(paragraph_xml(stripped.lstrip("> ").strip(), italic=True, left=720, after=90))
            i += 1
            continue

        close_lists()
        if looks_like_display_equation(stripped):
            blocks.append(paragraph_xml(stripped, align="center", after=180, before=180, italic=False, size=28))
            i += 1
            continue
        paragraph_lines = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt:
                break
            if re.match(r"^(#{1,3})\s+", nxt) or nxt.startswith(("```", "|", "- ", ">")) or re.match(r"^\d+\.\s+", nxt):
                break
            paragraph_lines.append(nxt)
            i += 1
        blocks.append(paragraph_xml(" ".join(paragraph_lines), after=120))

    return blocks


def build_docx() -> None:
    md = SOURCE_MD.read_text(encoding="utf-8")
    body_blocks = parse_markdown(md)
    sect_pr = (
        "<w:sectPr>"
        "<w:pgSz w:w=\"11906\" w:h=\"16838\"/>"
        "<w:pgMar w:top=\"1440\" w:right=\"1440\" w:bottom=\"1440\" w:left=\"1440\" w:header=\"708\" w:footer=\"708\" w:gutter=\"0\"/>"
        "<w:cols w:space=\"708\"/>"
        "</w:sectPr>"
    )
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{NS_W}" xmlns:r="{NS_R}" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="{NS_A}" xmlns:pic="{NS_PIC}">'
        "<w:body>"
        + "".join(body_blocks)
        + sect_pr
        + "</w:body></w:document>"
    )

    rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
        '<Relationship Id="rId0" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>',
    ]
    for idx, (svg_path, _) in enumerate(FIGURES, start=1):
        rels.append(
            f'<Relationship Id="rIdFig{idx}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{svg_path.name}"/>'
        )
    rels.append("</Relationships>")
    rels_xml = "".join(rels)

    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Default Extension="svg" ContentType="image/svg+xml"/>',
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>',
        "</Types>",
    ]
    content_types_xml = "".join(content_types)

    rels_root = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )

    with zipfile.ZipFile(OUT_DOCX, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_root)
        zf.writestr("word/document.xml", document_xml)
        zf.writestr("word/_rels/document.xml.rels", rels_xml)
        for svg_path, _ in FIGURES:
            zf.write(svg_path, f"word/media/{svg_path.name}")

    print(OUT_DOCX)


if __name__ == "__main__":
    build_docx()

