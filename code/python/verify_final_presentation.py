from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "presentation_outputs"
PDF = OUT / "2026A06_widowhood_multidimensional_adjustment_15min.pdf"
REVIEW = OUT / "final_2026A06_slide_png"

slides = sorted(REVIEW.glob("slide_*.png"))
print(f"PDF exists: {PDF.exists()} size={PDF.stat().st_size if PDF.exists() else 0}")
print(f"Slide PNGs: {len(slides)}")
bad = []
for p in slides:
    img = Image.open(p)
    if img.size[0] < 1000 or img.size[1] < 500 or p.stat().st_size < 10_000:
        bad.append((p.name, img.size, p.stat().st_size))
print(f"Suspicious slides: {len(bad)}")
for item in bad:
    print(item)
