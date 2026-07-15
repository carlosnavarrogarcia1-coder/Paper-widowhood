from pathlib import Path

from pypdf import PdfReader

path = Path("presentation_outputs/2026A06_widowhood_research_presentation_EN_revised_v3.pdf")
reader = PdfReader(str(path))
print(f"pages={len(reader.pages)}")
text = "\n".join((page.extract_text() or "") for page in reader.pages)
print(text[:900])
print("has_title=", "Household Adjustment" in text)
print("has_identification=", "Identification discipline" in text)
