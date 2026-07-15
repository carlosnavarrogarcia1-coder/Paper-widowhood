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


def prep(df: pd.DataFrame, label: str) -> pd.DataFrame:
    if "country" in df.columns:
        sub = df[df["country"].eq("Spain") & df["outcome"].eq("eurod")].copy()
    else:
        sub = df[df["outcome"].eq("eurod")].copy()
    sub = sub.rename(columns={"se_cluster_person": "se"})
    sub["spec"] = label
    sub["event_bin"] = pd.Categorical(sub["event_bin"], categories=BIN_ORDER, ordered=True)
    return sub.sort_values("event_bin")


def panel_svg(df: pd.DataFrame, title: str, top: int) -> str:
    left = 60
    width = 1120
    height = 185
    plot_left = left + 55
    plot_right = left + width - 40
    plot_top = top + 28
    plot_bottom = top + height - 40

    y_min = min((df["coef"] - 1.96 * df["se"]).min(), df["coef"].min()) - 0.05
    y_max = max((df["coef"] + 1.96 * df["se"]).max(), df["coef"].max()) + 0.05

    def sy(y: float) -> float:
        return scale(y, y_min, y_max, plot_bottom, plot_top)

    step = (plot_right - plot_left) / (len(BIN_ORDER) - 1)
    xs = [plot_left + i * step for i in range(len(BIN_ORDER))]
    df = df.set_index("event_bin").reindex(BIN_ORDER).reset_index()

    lines = [
        f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="white" stroke="#d9d9d9"/>',
        f'<text x="{left + 8}" y="{top + 16}" font-size="14" font-family="Arial" font-weight="700">{esc(title)}</text>',
        f'<line x1="{plot_left}" y1="{sy(0):.1f}" x2="{plot_right}" y2="{sy(0):.1f}" stroke="#888" stroke-width="1"/>',
        f'<line x1="{plot_left}" y1="{plot_top}" x2="{plot_left}" y2="{plot_bottom}" stroke="#999" stroke-width="0.8"/>',
    ]

    for x, b in zip(xs, BIN_ORDER):
        lines.append(f'<line x1="{x:.1f}" y1="{plot_bottom}" x2="{x:.1f}" y2="{plot_bottom + 4}" stroke="#999" stroke-width="0.8"/>')
        lines.append(f'<text x="{x:.1f}" y="{plot_bottom + 16}" font-size="9" text-anchor="middle" font-family="Arial">{esc(BIN_LABELS[b])}</text>')

    points = []
    for i, row in df.iterrows():
        coef = float(row["coef"])
        se = float(row["se"])
        x = xs[i]
        y = sy(coef)
        lo = sy(coef - 1.96 * se)
        hi = sy(coef + 1.96 * se)
        points.append((x, y))
        lines.append(f'<line x1="{x:.1f}" y1="{lo:.1f}" x2="{x:.1f}" y2="{hi:.1f}" stroke="#1f5aa6" stroke-width="1.4"/>')
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#1f5aa6"/>')

    for (x1, y1), (x2, y2) in zip(points[:-1], points[1:]):
        lines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#1f5aa6" stroke-width="0.9" opacity="0.75"/>')

    return "\n".join(lines)


def main() -> None:
    base = pd.read_csv(OUT / "eligibility_month_event_study_results.csv")
    adj = pd.read_csv(OUT / "eligibility_month_event_study_results_adjusted.csv")
    base = prep(base, "Base")
    adj = prep(adj, "Adjusted")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="460" viewBox="0 0 1240 460">
<rect x="0" y="0" width="1240" height="460" fill="white"/>
<text x="60" y="30" font-size="19" font-family="Arial" font-weight="700">España: EURO-D alrededor de la elegibilidad legal</text>
<text x="60" y="48" font-size="11" font-family="Arial" fill="#444">Línea superior: especificación base. Línea inferior: con covariables predeterminadas. Referencia omitida: [-12,-7].</text>
{panel_svg(base, "Base: FE de edad en meses, ola y cohorte", 65)}
{panel_svg(adj, "Ajustada: + sexo, educación, riqueza y trayectoria laboral predeterminadas", 250)}
<text x="620" y="445" text-anchor="middle" font-size="12" font-family="Arial">Meses respecto a la elegibilidad legal</text>
</svg>"""

    out_path = FIGS / "figure_spain_eurod_event_study_adjusted.svg"
    out_path.write_text(svg, encoding="utf-8")
    print("Wrote", out_path)


if __name__ == "__main__":
    main()
