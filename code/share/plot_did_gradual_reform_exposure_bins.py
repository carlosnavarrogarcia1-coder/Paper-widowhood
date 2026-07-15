from __future__ import annotations

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
FIGS = PROJECT_ROOT / "docs" / "figures"

BINS = ["(0,0.25]", "(0.25,0.5]", "(0.5,0.75]", "(0.75,1.0]", "(1.0,1.5]", "(1.5,2.5]"]
OUTCOMES = [
    ("retired", "Retired"),
    ("eurod", "EURO-D"),
    ("adl", "ADL"),
    ("iadl", "IADL"),
    ("casp", "CASP"),
    ("loneliness", "Loneliness"),
]


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def scale(x: float, dmin: float, dmax: float, rmin: float, rmax: float) -> float:
    if dmax == dmin:
        return (rmin + rmax) / 2
    return rmin + (x - dmin) * (rmax - rmin) / (dmax - dmin)


def panel_svg(sub: pd.DataFrame, title: str, idx: int, x_positions: list[float], y_min: float, y_max: float) -> str:
    left = 70 + (idx % 3) * 370
    top = 70 + (idx // 3) * 240
    width = 320
    height = 170
    bottom = top + height
    right = left + width
    plot_left = left + 32
    plot_right = right - 10
    plot_top = top + 18
    plot_bottom = bottom - 28

    def sx(i: int) -> float:
        return x_positions[i]

    def sy(y: float) -> float:
        return scale(y, y_min, y_max, plot_bottom, plot_top)

    lines = [
        f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="white" stroke="#d9d9d9"/>',
        f'<text x="{left + 6}" y="{top + 13}" font-size="12" font-family="Arial" font-weight="700">{esc(title)}</text>',
        f'<line x1="{plot_left}" y1="{sy(0):.1f}" x2="{plot_right}" y2="{sy(0):.1f}" stroke="#7a7a7a" stroke-width="1"/>',
        f'<line x1="{plot_left}" y1="{plot_top}" x2="{plot_left}" y2="{plot_bottom}" stroke="#999" stroke-width="0.8"/>',
    ]
    for i, label in enumerate(["0", "0.25", "0.5", "0.75", "1.0", "1.5"]):
        x = sx(i)
        lines.append(f'<line x1="{x:.1f}" y1="{plot_bottom}" x2="{x:.1f}" y2="{plot_bottom + 4}" stroke="#999" stroke-width="0.8"/>')
        lines.append(f'<text x="{x:.1f}" y="{plot_bottom + 16}" font-size="9" text-anchor="middle" font-family="Arial">{label}</text>')

    for j, row in sub.iterrows():
        x = sx(j)
        y = sy(float(row["coef"]))
        lo = sy(float(row["coef"]) - 1.96 * float(row["se"]))
        hi = sy(float(row["coef"]) + 1.96 * float(row["se"]))
        lines.append(f'<line x1="{x:.1f}" y1="{lo:.1f}" x2="{x:.1f}" y2="{hi:.1f}" stroke="#1f5aa6" stroke-width="1.2"/>')
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#1f5aa6"/>')

    return "\n".join(lines)


def main() -> None:
    df = pd.read_csv(OUT / "did_gradual_reform_exposure_bins.csv")
    sub = df[(df["control_spec"].eq("age_month_fe"))].copy()
    if sub.empty:
        raise SystemExit("No exposure-bin results found.")

    all_y = []
    for outcome, _ in OUTCOMES:
        o = sub[sub["outcome"].eq(outcome)]
        all_y.extend(o["coef"].tolist())
        all_y.extend((o["coef"] - 1.96 * o["se"]).tolist())
        all_y.extend((o["coef"] + 1.96 * o["se"]).tolist())
    y_min = min(all_y) - 0.05
    y_max = max(all_y) + 0.05

    x_positions = [110, 150, 190, 230, 270, 310]
    panels = []
    for idx, (outcome, title) in enumerate(OUTCOMES):
        o = sub[sub["outcome"].eq(outcome)].copy()
        o["delay_bin"] = pd.Categorical(o["delay_bin"], categories=BINS, ordered=True)
        o = o.set_index("delay_bin").reindex(BINS)
        panels.append(panel_svg(o.reset_index(drop=True), title, idx, x_positions, y_min, y_max))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="540" viewBox="0 0 1200 540">
<rect x="0" y="0" width="1200" height="540" fill="white"/>
<text x="40" y="32" font-size="18" font-family="Arial" font-weight="700">Gradual reform exposure and health in SHARE</text>
<text x="40" y="50" font-size="11" font-family="Arial" fill="#444">Age-month fixed effects, wave fixed effects, cohort fixed effects, country fixed effects. Bars show 95% confidence intervals.</text>
{''.join(panels)}
<text x="602" y="525" text-anchor="middle" font-size="12" font-family="Arial">Years of statutory delay relative to pre-reform baseline</text>
</svg>'''

    FIGS.mkdir(parents=True, exist_ok=True)
    out_path = FIGS / "figure_did_gradual_reform_exposure_bins.svg"
    out_path.write_text(svg, encoding="utf-8")
    print("Wrote", out_path)


if __name__ == "__main__":
    main()
