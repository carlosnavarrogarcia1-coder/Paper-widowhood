from __future__ import annotations

import html
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT_ROOT / "docs" / "manuscript_retirement_eligibility_mental_health_draft.md"
TARGET = PROJECT_ROOT / "docs" / "manuscript_retirement_eligibility_mental_health_draft.html"


def inline(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    return escaped


def table_html(lines: list[str]) -> str:
    rows = []
    for i, line in enumerate(lines):
        if i == 1:
            continue
        cells = [inline(cell.strip()) for cell in line.strip().strip("|").split("|")]
        tag = "th" if i == 0 else "td"
        rows.append("<tr>" + "".join(f"<{tag}>{cell}</{tag}>" for cell in cells) + "</tr>")
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def render_markdown(text: str) -> str:
    out: list[str] = []
    lines = text.splitlines()
    i = 0
    in_ul = False
    in_ol = False

    def close_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            close_lists()
            i += 1
            continue

        if stripped.startswith("```"):
            close_lists()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            out.append("<pre><code>" + html.escape("\n".join(code_lines)) + "</code></pre>")
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            close_lists()
            table_lines = [stripped]
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            out.append(table_html(table_lines))
            continue

        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            close_lists()
            level = len(heading.group(1))
            out.append(f"<h{level}>{inline(heading.group(2))}</h{level}>")
            i += 1
            continue

        if stripped.startswith(">"):
            close_lists()
            out.append(f"<blockquote>{inline(stripped.lstrip('> ').strip())}</blockquote>")
            i += 1
            continue

        if stripped.startswith("- "):
            if not in_ul:
                close_lists()
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline(stripped[2:])}</li>")
            i += 1
            continue

        ordered = re.match(r"^\d+\.\s+(.*)$", stripped)
        if ordered:
            if not in_ol:
                close_lists()
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline(ordered.group(1))}</li>")
            i += 1
            continue

        close_lists()
        paragraph = [stripped]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,6})\s+", lines[i].strip()) and not lines[i].strip().startswith(("```", "|", "- ", ">")) and not re.match(r"^\d+\.\s+", lines[i].strip()):
            paragraph.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(paragraph))}</p>")

    close_lists()
    return "\n".join(out)


def main() -> None:
    body = render_markdown(SOURCE.read_text(encoding="utf-8"))
    html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Legal Retirement Eligibility and Mental Health</title>
<style>
  :root {{
    color: #1f2933;
    background: #f6f7f9;
    font-family: "Segoe UI", Arial, sans-serif;
    line-height: 1.55;
  }}
  body {{ margin: 0; }}
  main {{
    max-width: 920px;
    margin: 0 auto;
    padding: 48px 28px 72px;
    background: #fff;
    min-height: 100vh;
  }}
  h1 {{ font-size: 2.1rem; line-height: 1.2; margin: 0 0 24px; color: #111827; }}
  h2 {{ font-size: 1.45rem; margin: 34px 0 12px; color: #111827; border-top: 1px solid #e5e7eb; padding-top: 22px; }}
  h3 {{ font-size: 1.12rem; margin: 26px 0 10px; color: #111827; }}
  p {{ margin: 0 0 14px; }}
  ul, ol {{ margin: 0 0 16px 24px; padding: 0; }}
  li {{ margin: 4px 0; }}
  blockquote {{
    margin: 18px 0;
    padding: 12px 16px;
    border-left: 4px solid #5b7c99;
    background: #f3f6f8;
    color: #243746;
  }}
  code {{
    font-family: Consolas, "Courier New", monospace;
    background: #eef2f5;
    padding: 1px 4px;
    border-radius: 4px;
  }}
  pre {{
    overflow-x: auto;
    background: #18212b;
    color: #eef5fb;
    padding: 16px;
    border-radius: 6px;
  }}
  pre code {{ background: transparent; padding: 0; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 16px 0 24px;
    font-size: 0.94rem;
  }}
  th, td {{
    border: 1px solid #d7dde3;
    padding: 8px 10px;
    text-align: left;
    vertical-align: top;
  }}
  th {{ background: #edf1f5; font-weight: 600; }}
  tr:nth-child(even) td {{ background: #fafbfc; }}
  @media print {{
    :root {{ background: #fff; }}
    main {{ max-width: none; padding: 0; }}
    h2 {{ break-after: avoid; }}
    table, pre {{ break-inside: avoid; }}
  }}
</style>
</head>
<body>
<main>
{body}
</main>
</body>
</html>
"""
    TARGET.write_text(html_doc, encoding="utf-8")
    print(TARGET)


if __name__ == "__main__":
    main()
