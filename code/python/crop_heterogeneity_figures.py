from pathlib import Path

from PIL import Image, ImageChops


ROOT = Path(__file__).resolve().parent
FIGS = ROOT / "viudedad DiD" / "a. salidas_paper" / "figures"
OUT = ROOT / "presentation_outputs" / "ppt_assets"
OUT.mkdir(parents=True, exist_ok=True)


def trim_white(path: Path, out: Path, pad: int = 20) -> None:
    img = Image.open(path).convert("RGB")
    bg = Image.new("RGB", img.size, "white")
    diff = ImageChops.difference(img, bg)
    bbox = diff.getbbox()
    if bbox is None:
        img.save(out)
        return
    left, top, right, bottom = bbox
    left = max(0, left - pad)
    top = max(0, top - pad)
    right = min(img.width, right + pad)
    bottom = min(img.height, bottom + pad)
    img.crop((left, top, right, bottom)).save(out)


trim_white(
    FIGS / "figure_heterogeneity_partner_prior_health.png",
    OUT / "heterogeneity_partner_prior_health_cropped.png",
)
trim_white(
    FIGS / "figure_heterogeneity_region_european_area.png",
    OUT / "heterogeneity_region_european_area_cropped.png",
)

print(OUT)
