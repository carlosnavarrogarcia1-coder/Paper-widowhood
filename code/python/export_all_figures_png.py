import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent
FIG_DIR = ROOT / "viudedad DiD" / "a. salidas_paper" / "figures"


def convert_with_cairosvg(svg_path: Path, png_path: Path) -> None:
    import cairosvg

    cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), output_width=1800)


def find_browser() -> Path | None:
    candidates = [
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def svg_aspect(svg_path: Path) -> float:
    text = svg_path.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"<svg[^>]*\bviewBox=['\"]\s*[-.\d]+\s+[-.\d]+\s+([.\d]+)\s+([.\d]+)", text)
    if m:
        w, h = float(m.group(1)), float(m.group(2))
        if w > 0 and h > 0:
            return h / w
    wm = re.search(r"<svg[^>]*\bwidth=['\"]([.\d]+)", text)
    hm = re.search(r"<svg[^>]*\bheight=['\"]([.\d]+)", text)
    if wm and hm:
        w, h = float(wm.group(1)), float(hm.group(1))
        if w > 0 and h > 0:
            return h / w
    return 0.6


def convert_with_browser(browser: Path, svg_path: Path, png_path: Path) -> None:
    width = 1800
    height = max(700, min(1800, int(width * svg_aspect(svg_path))))
    html_path = svg_path.with_suffix(".export_tmp.html")
    svg_uri = svg_path.resolve().as_uri()
    html_path.write_text(
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<style>html,body{margin:0;background:white;} img{display:block;width:100vw;height:100vh;object-fit:contain;}</style>"
        f"</head><body><img src='{svg_uri}'></body></html>",
        encoding="utf-8",
    )
    try:
        subprocess.run(
            [
                str(browser),
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                f"--window-size={width},{height}",
                f"--screenshot={png_path}",
                html_path.resolve().as_uri(),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    finally:
        html_path.unlink(missing_ok=True)


def main() -> None:
    try:
        import cairosvg  # noqa: F401

        converter = convert_with_cairosvg
        converter_name = "cairosvg"
    except Exception:
        browser = find_browser()
        if browser is None:
            raise SystemExit(
                "No SVG-to-PNG converter is available. Install cairosvg with Cairo DLLs, or install Chrome/Edge."
            )

        def converter(svg_path: Path, png_path: Path) -> None:
            convert_with_browser(browser, svg_path, png_path)

        converter_name = f"browser:{browser}"

    converted = []
    failed = []
    for svg_path in sorted(FIG_DIR.glob("*.svg")):
        png_path = svg_path.with_suffix(".png")
        try:
            converter(svg_path, png_path)
            converted.append(png_path)
        except Exception as exc:  # keep going and report all failures
            failed.append((svg_path, exc))

    print(f"Converter: {converter_name}")
    print(f"SVG files: {len(list(FIG_DIR.glob('*.svg')))}")
    print(f"PNG written: {len(converted)}")
    for p in converted:
        print(p.relative_to(ROOT))

    if failed:
        print("\nFailures:")
        for p, exc in failed:
            print(f"{p.relative_to(ROOT)}: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
