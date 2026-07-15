from pathlib import Path
import importlib.util

pdf = Path("viudedad DiD/papers viudedad/dp18027.pdf")

text = ""
if importlib.util.find_spec("pypdf"):
    from pypdf import PdfReader
    reader = PdfReader(str(pdf))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
elif importlib.util.find_spec("PyPDF2"):
    from PyPDF2 import PdfReader
    reader = PdfReader(str(pdf))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
elif importlib.util.find_spec("fitz"):
    import fitz
    doc = fitz.open(str(pdf))
    text = "\n".join(page.get_text() for page in doc)
else:
    raise SystemExit("No local PDF text library available")

terms = [
    "Working sample",
    "all individuals who either remain married",
    "observed for (on average)",
    "reference period",
    "choice of the reference",
    "Appendix Fig. A1",
    "sample used for estimation",
    "heterogeneity",
    "strong family ties",
    "event time",
    "event-time",
    "event study",
    "years since",
    "year of",
    "survey wave",
    "wave",
    "EURO-D",
    "widowhood",
    "bereavement",
    "adaptation",
    "anticipation",
]

print(f"characters={len(text)}")
lower = text.lower()
for term in terms:
    idx = lower.find(term.lower())
    print(f"\n--- {term} @ {idx} ---")
    if idx >= 0:
        start = max(0, idx - 700)
        end = min(len(text), idx + 1300)
        snippet = text[start:end].replace("\n", " ")
        print(snippet.encode("ascii", "ignore").decode("ascii"))
