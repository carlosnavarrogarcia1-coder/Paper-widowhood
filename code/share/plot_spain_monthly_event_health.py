from __future__ import annotations

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
FIGS = PROJECT_ROOT / "docs" / "figures"

BIN_ORDER = ["[-48,-37]", "[-36,-25]", "[-24,-13]", "[-6,-1]", "0", "[1,6]", "[7,12]", "[13,24]", "[25,36]"]
BIN_LABELS = {
    "[-48,-37]": "48-37 m antes",
    "[-36,-25]": "36-25 m antes",
    "[-24,-13]": "24-13 m antes",
    "[-6,-1]": "6-1 m antes",
    "0": "0",
    "[1,6]": "1-6 m después",
    "[7,12]": "7-12 m después",
    "[13,24]": "13-24 m después",
    "[25,36]": "25-36 m después",
}

OUTCOMES = [
    ("eurod", "EURO-D"),
    ("adl", "ADL"),
    ("iadl", "IADL"),
    ("sphus", "Salud percibida"),
    ("casp", "CASP"),
    ("loneliness", "Soledad"),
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


def panel_svg(df: pd.DataFrame, title: str, idx: int, x_positions: list[float], y_min: float, y_max: float) -> str:
    left = 55 + (idx % 3) * 360
    top = 75 + (idx // 3) * 240
    width = 330
    height = 170
    plot_left = left + 28
    plot_right = left + width - 10
    plot_top = top + 18
    plot_bottom = top + height - 30

    def sy(y: float) -> float:
        return scale(y, y_min, y_max, plot_bottom, plot_top)

    lines = [
        f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="white" stroke="#d9d9d9"/>',
        f'<text x="{left + 7}" y="{top + 13}" font-size="12" font-family="Arial" font-weight="700">{esc(title)}</text>',
        f'<line x1="{plot_left}" y1="{sy(0):.1f}" x2="{plot_right}" y2="{sy(0):.1f}" stroke="#7a7a7a" stroke-width="1"/>',
        f'<line x1="{plot_left}" y1="{plot_top}" x2="{plot_left}" y2="{plot_bottom}" stroke="#999" stroke-width="0.8"/>',
    ]

    for i, bin_label in enumerate(BIN_ORDER):
        x = x_positions[i]
        lines.append(f'<line x1="{x:.1f}" y1="{plot_bottom}" x2="{x:.1f}" y2="{plot_bottom + 4}" stroke="#999" stroke-width="0.8"/>')
        lines.append(
            f'<text x="{x:.1f}" y="{plot_bottom + 15}" font-size="7.8" text-anchor="middle" font-family="Arial">{esc(BIN_LABELS[bin_label])}</text>'
        )

    for _, row in df.iterrows():
        i = BIN_ORDER.index(row["event_bin"])
        x = x_positions[i]
        coef = float(row["coef"])
        se = float(row["se"])
        lo = coef - 1.96 * se
        hi = coef + 1.96 * se
        y = sy(coef)
        y_lo = sy(lo)
        y_hi = sy(hi)
        lines.append(f'<line x1="{x:.1f}" y1="{y_lo:.1f}" x2="{x:.1f}" y2="{y_hi:.1f}" stroke="#1f5aa6" stroke-width="1.2"/>')
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#1f5aa6"/>')

    return "\n".join(lines)


def main() -> None:
    df = pd.read_csv(OUT / "eligibility_month_event_study_results.csv")
    spain = df[df["country"].eq("Spain")].copy()
    spain = spain[spain["outcome"].isin([o for o, _ in OUTCOMES])].copy()

    # Use only the main health outcomes and the age-month FE estimates already embedded in the file.
    all_y = []
    for outcome, _ in OUTCOMES:
        sub = spain[spain["outcome"].eq(outcome)].copy()
        sub["event_bin"] = pd.Categorical(sub["event_bin"], categories=BIN_ORDER, ordered=True)
        sub = sub.sort_values("event_bin")
        all_y.extend(sub["coef"].tolist())
        all_y.extend((sub["coef"] - 1.96 * sub["se"] if "se" in sub.columns else sub["coef"] - 1.96 * sub["se_cluster_person"]).tolist())
        all_y.extend((sub["coef"] + 1.96 * sub["se"] if "se" in sub.columns else sub["coef"] + 1.96 * sub["se_cluster_person"]).tolist())

    # The file stores se_cluster_person.
    if "se" not in spain.columns:
        spain = spain.rename(columns={"se_cluster_person": "se"})

    y_min = min(all_y) - 0.05
    y_max = max(all_y) + 0.05
    x_positions = [110, 145, 190, 240, 280, 330, 380, 430, 480]

    panels = []
    for idx, (outcome, title) in enumerate(OUTCOMES):
        sub = spain[spain["outcome"].eq(outcome)].copy()
        sub["event_bin"] = pd.Categorical(sub["event_bin"], categories=BIN_ORDER, ordered=True)
        sub = sub.sort_values("event_bin")
        panels.append(panel_svg(sub, title, idx, x_positions, y_min, y_max))

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1220" height="580" viewBox="0 0 1220 580">
<rect x="0" y="0" width="1220" height="580" fill="white"/>
<text x="40" y="30" font-size="18" font-family="Arial" font-weight="700">España: event study mensual alrededor de la elegibilidad legal</text>
<text x="40" y="49" font-size="11" font-family="Arial" fill="#444">Barras al 95% con FE de edad en meses, FE de ola y FE de cohorte. La categoría de referencia omitida es [-12,-7].</text>
{''.join(panels)}
<text x="610" y="565" text-anchor="middle" font-size="12" font-family="Arial">Meses respecto a la elegibilidad legal</text>
</svg>"""

    out_path = FIGS / "figure_spain_monthly_health_event_study.svg"
    out_path.write_text(svg, encoding="utf-8")
    print("Wrote", out_path)


if __name__ == "__main__":
    main()
