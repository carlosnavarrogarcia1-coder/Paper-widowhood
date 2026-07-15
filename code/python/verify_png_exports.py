from pathlib import Path


ROOT = Path(__file__).resolve().parent
FIG_DIR = ROOT / "viudedad DiD" / "a. salidas_paper" / "figures"

png = sorted(FIG_DIR.glob("*.png"))
svg = sorted(FIG_DIR.glob("*.svg"))
small = [p for p in png if p.stat().st_size < 1000]

print(f"SVG: {len(svg)}")
print(f"PNG: {len(png)}")
print(f"Small PNG (<1KB): {len(small)}")
for p in small:
    print(f"{p.name}: {p.stat().st_size}")
