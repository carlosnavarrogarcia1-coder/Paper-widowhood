from __future__ import annotations

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
FIGS = PROJECT_ROOT / "docs" / "figures"

BIN_ORDER = ["[-48,-37]", "[-36,-25]", "[-24,-13]", "[-6,-1]", "0", "[1,6]", "[7,12]", "[13,24]", "[25,36]"]
BIN_LABELS = {
    "[-48,-37]": "48-37",
    "[-36,-25]": "36-25",
    "[-24,-13]": "24-13",
    "[-6,-1]": "6-1",
    "0": "0",
    "[1,6]": "1-6",
    "[7,12]": "7-12",
    "[13,24]": "13-24",
    "[25,36]": "25-36",
}

MENTAL = [
    ("eurod", "EURO-D"),
    ("casp", "CASP"),
    ("loneliness", "Soledad"),
]

FUNCTIONAL = [
    ("adl", "ADL"),
    ("iadl", "IADL"),
    ("sphus", "Salud percibida"),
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


def panel_svg(df: pd.DataFrame, title: str, top: int, width: int = 1140, height: int = 185) -> str:
    left = 50
    plot_left = left + 70
    plot_right = left + width - 35
    plot_top = top + 25
    plot_bottom = top + height - 38

    y_min = min((df["coef"] - 1.96 * df["se"]).min(), df["coef"].min()) - 0.05
    y_max = max((df["coef"] + 1.96 * df["se"]).max(), df["coef"].max()) + 0.05

    def sy(y: float) -> float:
        return scale(y, y_min, y_max, plot_bottom, plot_top)

    step = (plot_right - plot_left) / (len(BIN_ORDER) - 1)
    x_positions = [plot_left + i * step for i in range(len(BIN_ORDER))]

    lines = [
        f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="white" stroke="#d9d9d9"/>',
        f'<text x="{left + 10}" y="{top + 16}" font-size="14" font-family="Arial" font-weight="700">{esc(title)}</text>',
        f'<line x1="{plot_left}" y1="{sy(0):.1f}" x2="{plot_right}" y2="{sy(0):.1f}" stroke="#888" stroke-width="1"/>',
        f'<line x1="{plot_left}" y1="{plot_top}" x2="{plot_left}" y2="{plot_bottom}" stroke="#999" stroke-width="0.8"/>',
    ]

    for x, label in zip(x_positions, BIN_ORDER):
        lines.append(f'<line x1="{x:.1f}" y1="{plot_bottom}" x2="{x:.1f}" y2="{plot_bottom + 4}" stroke="#999" stroke-width="0.8"/>')
        lines.append(f'<text x="{x:.1f}" y="{plot_bottom + 16}" font-size="9" text-anchor="middle" font-family="Arial">{esc(BIN_LABELS[label])}</text>')

    df = df.set_index("event_bin").reindex(BIN_ORDER).reset_index()
    points = []
    for i, row in df.iterrows():
        coef = float(row["coef"])
        se = float(row["se"])
        x = x_positions[i]
        y = sy(coef)
        lo = sy(coef - 1.96 * se)
        hi = sy(coef + 1.96 * se)
        points.append((x, y))
        lines.append(f'<line x1="{x:.1f}" y1="{lo:.1f}" x2="{x:.1f}" y2="{hi:.1f}" stroke="#1f5aa6" stroke-width="1.4"/>')
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.8" fill="#1f5aa6"/>')

    for (x1, y1), (x2, y2) in zip(points[:-1], points[1:]):
        lines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#1f5aa6" stroke-width="0.9" opacity="0.8"/>')

    lines.append(f'<text x="{left + width - 18}" y="{top + 16}" font-size="11" font-family="Arial" fill="#555" text-anchor="end">IC 95%</text>')
    return "\n".join(lines)


def render_group(df: pd.DataFrame, outcomes: list[tuple[str, str]], title: str, subtitle: str, out_path: Path) -> None:
    panels = []
    top = 65
    for outcome, label in outcomes:
        sub = df[df["outcome"].eq(outcome)].copy()
        sub = sub.rename(columns={"se_cluster_person": "se"})
        sub["event_bin"] = pd.Categorical(sub["event_bin"], categories=BIN_ORDER, ordered=True)
        sub = sub.sort_values("event_bin")
        panels.append(panel_svg(sub, label, top))
        top += 210

    height = top + 40
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="{height}" viewBox="0 0 1240 {height}">
<rect x="0" y="0" width="1240" height="{height}" fill="white"/>
<text x="50" y="30" font-size="19" font-family="Arial" font-weight="700">{esc(title)}</text>
<text x="50" y="48" font-size="11" font-family="Arial" fill="#444">{esc(subtitle)}</text>
{''.join(panels)}
<text x="620" y="{height - 10}" text-anchor="middle" font-size="12" font-family="Arial">Meses respecto a la elegibilidad legal</text>
</svg>'''
    out_path.write_text(svg, encoding="utf-8")
    print("Wrote", out_path)


def main() -> None:
    df = pd.read_csv(OUT / "eligibility_month_event_study_results.csv")
    spain = df[df["country"].eq("Spain")].copy()
    render_group(
        spain,
        MENTAL,
        "España: event study mensual de salud mental alrededor de la elegibilidad legal",
        "FE de edad en meses, FE de ola y FE de cohorte. La referencia omitida es [-12,-7].",
        FIGS / "figure_spain_monthly_health_event_study_mental.svg",
    )
    render_group(
        spain,
        FUNCTIONAL,
        "España: event study mensual de salud funcional alrededor de la elegibilidad legal",
        "FE de edad en meses, FE de ola y FE de cohorte. La referencia omitida es [-12,-7].",
        FIGS / "figure_spain_monthly_health_event_study_functional.svg",
    )


if __name__ == "__main__":
    main()
