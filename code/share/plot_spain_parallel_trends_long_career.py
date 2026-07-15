from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
FIGS = PROJECT_ROOT / "docs" / "figures"

OUTCOMES = [("retired", "Jubilación"), ("eurod", "EURO-D")]
GROUP_LABELS = {0: "Sin carrera larga", 1: "Con carrera larga"}
GROUP_COLORS = {0: "#d55e00", 1: "#4c78a8"}


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def residualize(df: pd.DataFrame, outcome: str) -> pd.Series:
    sub = df[["mergeid", "survey_year", "age_floor", "cohort", "gender", outcome]].dropna().copy()
    X = pd.concat(
        [
            pd.Series(1.0, index=sub.index, name="const"),
            pd.get_dummies(sub["age_floor"].astype("Int64").astype(str), prefix="age", drop_first=True, dtype=float),
            pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float),
            pd.get_dummies(sub["gender"].astype("Int64").astype(str), prefix="gender", drop_first=True, dtype=float),
        ],
        axis=1,
    )
    beta = np.linalg.lstsq(X.to_numpy(float), sub[outcome].to_numpy(float), rcond=None)[0]
    resid = sub[outcome].to_numpy(float) - X.to_numpy(float) @ beta
    return pd.Series(resid, index=sub.index, name="resid")


def scale(x: float, dmin: float, dmax: float, rmin: float, rmax: float) -> float:
    if dmax == dmin:
        return (rmin + rmax) / 2
    return rmin + (x - dmin) * (rmax - rmin) / (dmax - dmin)


def panel_svg(grp: pd.DataFrame, title: str, top: int, years: list[int], y_min: float, y_max: float) -> str:
    left = 70
    width = 1040
    height = 175
    plot_left = left + 58
    plot_right = left + width - 22
    plot_top = top + 20
    plot_bottom = top + height - 34
    year_to_x = {year: scale(year, min(years), max(years), plot_left, plot_right) for year in years}

    def sy(y: float) -> float:
        return scale(y, y_min, y_max, plot_bottom, plot_top)

    lines = [
        f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="white" stroke="#d9d9d9"/>',
        f'<text x="{left + 8}" y="{top + 16}" font-size="13" font-family="Arial" font-weight="700">{esc(title)}</text>',
        f'<line x1="{scale(2013, min(years), max(years), plot_left, plot_right):.1f}" y1="{plot_top}" x2="{scale(2013, min(years), max(years), plot_left, plot_right):.1f}" y2="{plot_bottom}" stroke="#666" stroke-dasharray="5,4" stroke-width="1.2"/>',
        f'<text x="{scale(2013, min(years), max(years), plot_left, plot_right):.1f}" y="{plot_top + 12}" font-size="10" text-anchor="middle" font-family="Arial" fill="#555">2013</text>',
        f'<line x1="{plot_left}" y1="{sy(0):.1f}" x2="{plot_right}" y2="{sy(0):.1f}" stroke="#777" stroke-width="1"/>',
    ]

    for year in years:
        x = year_to_x[year]
        lines.append(f'<line x1="{x:.1f}" y1="{plot_bottom}" x2="{x:.1f}" y2="{plot_bottom + 4}" stroke="#999" stroke-width="0.8"/>')
        lines.append(f'<text x="{x:.1f}" y="{plot_bottom + 16}" font-size="9" text-anchor="middle" font-family="Arial">{year}</text>')

    for group, label in GROUP_LABELS.items():
        sub = grp[grp["group"].eq(group)].sort_values("survey_year")
        pts = []
        for _, row in sub.iterrows():
            x = year_to_x[int(row["survey_year"])]
            y = sy(float(row["mean"]))
            pts.append(f"{x:.1f},{y:.1f}")
        if pts:
            lines.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{GROUP_COLORS[group]}" stroke-width="2.4"/>')
            for _, row in sub.iterrows():
                x = year_to_x[int(row["survey_year"])]
                y = sy(float(row["mean"]))
                lo = sy(float(row["mean"]) - 1.96 * float(row["se"]))
                hi = sy(float(row["mean"]) + 1.96 * float(row["se"]))
                lines.append(f'<line x1="{x:.1f}" y1="{lo:.1f}" x2="{x:.1f}" y2="{hi:.1f}" stroke="{GROUP_COLORS[group]}" stroke-width="1.1"/>')
                lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.3" fill="{GROUP_COLORS[group]}"/>')
    legend_y = top + 17
    for j, group in enumerate([0, 1]):
        x = left + 760 + j * 125
        lines.append(f'<line x1="{x}" y1="{legend_y}" x2="{x + 18}" y2="{legend_y}" stroke="{GROUP_COLORS[group]}" stroke-width="2.4"/>')
        lines.append(f'<text x="{x + 24}" y="{legend_y + 4}" font-size="10" font-family="Arial">{GROUP_LABELS[group]}</text>')
    lines.append(f'<text x="{left + 60}" y="{top + height - 10}" font-size="10" font-family="Arial" fill="#555">Medias residuales tras controlar por edad, cohorte y sexo. La línea discontinua marca el inicio de la reforma en 2013.</text>')
    return "\n".join(lines)


def main() -> None:
    panel = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    sp = panel[panel["country"].eq(15)].copy()
    sp = sp[sp["long_career_pre"].notna()].copy()
    sp["group"] = (sp["long_career_pre"].eq(0)).astype(int)  # 1 = treated / no long-career exemption
    years = sorted(sp["survey_year"].dropna().unique().tolist())

    panels = []
    for idx, (outcome, title) in enumerate(OUTCOMES):
        sub = sp[["mergeid", "survey_year", "age_floor", "cohort", "gender", "group", outcome]].dropna().copy()
        sub["resid"] = residualize(sub, outcome)
        grp = sub.groupby(["group", "survey_year"], as_index=False)["resid"].agg(mean="mean", se=lambda x: x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else 0.0)
        yvals = grp["mean"].tolist()
        yvals.extend((grp["mean"] - 1.96 * grp["se"]).tolist())
        yvals.extend((grp["mean"] + 1.96 * grp["se"]).tolist())
        y_min = min(yvals) - 0.05
        y_max = max(yvals) + 0.05
        top = 70 + idx * 190
        panels.append(panel_svg(grp, title, top, years, y_min, y_max))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="1030" viewBox="0 0 1180 1030">
<rect x="0" y="0" width="1180" height="1030" fill="white"/>
<text x="40" y="34" font-size="18" font-family="Arial" font-weight="700">España: tendencias por carrera larga y fase-in de la reforma</text>
<text x="40" y="52" font-size="11" font-family="Arial" fill="#444">Grupo tratado = sin exención por carrera larga. Grupo control = con exención. Medias residuales por año de encuesta.</text>
{''.join(panels)}
</svg>'''

    FIGS.mkdir(parents=True, exist_ok=True)
    out_path = FIGS / "figure_spain_parallel_trends_long_career_es.svg"
    out_path.write_text(svg, encoding="utf-8")
    print("Wrote", out_path)


if __name__ == "__main__":
    main()
