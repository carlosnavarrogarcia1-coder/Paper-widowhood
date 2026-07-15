from pathlib import Path
import textwrap

from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "presentation_outputs"
SRC = OUT / "2026A06_widowhood_presentation_script_and_QA.md"
PDF = OUT / "2026A06_widowhood_presentation_script_and_QA.pdf"


def parse_md(text: str):
    lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            lines.append(("", "blank"))
        elif line.startswith("# "):
            lines.append((line[2:], "h1"))
        elif line.startswith("## "):
            lines.append((line[3:], "h2"))
        elif line.startswith("**Q"):
            clean = line.replace("**", "")
            lines.append((clean, "question"))
        else:
            clean = line.replace("**", "")
            lines.append((clean, "body"))
    return lines


def add_page(pdf, page_no, total=None):
    fig = plt.figure(figsize=(8.27, 11.69), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    fig.text(0.08, 0.04, f"Page {page_no}", fontsize=8.5, color="#6B7280")
    return fig


def build():
    content = SRC.read_text(encoding="utf-8")
    lines = parse_md(content)
    with PdfPages(PDF) as pdf:
        page_no = 1
        fig = add_page(pdf, page_no)
        y = 0.93
        for text, kind in lines:
            if kind == "blank":
                y -= 0.018
                continue
            if kind == "h1":
                wrapped = [text]
                size, weight, color, gap = 18, "bold", "#0B1F3A", 0.045
            elif kind == "h2":
                wrapped = textwrap.wrap(text, width=62)
                size, weight, color, gap = 13.5, "bold", "#16365C", 0.034
            elif kind == "question":
                wrapped = textwrap.wrap(text, width=74)
                size, weight, color, gap = 11.5, "bold", "#B33F3A", 0.028
            else:
                wrapped = textwrap.wrap(text, width=88, break_long_words=False)
                size, weight, color, gap = 10.3, None, "#172026", 0.024

            needed = max(1, len(wrapped)) * gap + 0.012
            if y - needed < 0.075:
                pdf.savefig(fig)
                plt.close(fig)
                page_no += 1
                fig = add_page(pdf, page_no)
                y = 0.93

            for part in wrapped:
                fig.text(0.08, y, part, fontsize=size, weight=weight, color=color, va="top")
                y -= gap
            if kind in {"h1", "h2", "question"}:
                y -= 0.008

        pdf.savefig(fig)
        plt.close(fig)
    print(f"Wrote {PDF}")


if __name__ == "__main__":
    build()
