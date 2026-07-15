from pathlib import Path

from PIL import Image, ImageOps, ImageDraw

src = Path("presentation_outputs/slide_review_png")
imgs = sorted(src.glob("slide_*.png"))
thumb_w, thumb_h = 480, 270
pad = 28
cols = 3
rows = (len(imgs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * thumb_w + (cols + 1) * pad, rows * (thumb_h + 34) + (rows + 1) * pad), "#f7f9f8")
draw = ImageDraw.Draw(sheet)

for i, path in enumerate(imgs):
    img = Image.open(path).convert("RGB")
    img = ImageOps.contain(img, (thumb_w, thumb_h), Image.Resampling.LANCZOS)
    x = pad + (i % cols) * (thumb_w + pad)
    y = pad + (i // cols) * (thumb_h + 34 + pad)
    sheet.paste(img, (x, y))
    draw.text((x, y + thumb_h + 8), path.stem, fill="#607078")

out = src / "contact_sheet.png"
sheet.save(out)
print(out)
