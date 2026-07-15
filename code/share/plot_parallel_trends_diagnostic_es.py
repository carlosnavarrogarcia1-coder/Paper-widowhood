from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
FIGS = PROJECT_ROOT / "docs" / "figures"

COUNTRY_LABELS = {12: "Alemania", 15: "España", 17: "Francia"}
COUNTRY_COLORS = {12: "#4c78a8", 15: "#d55e00", 17: "#54a24b"}
OUTCOMES = [("retired", "Jubilación"), ("eurod", "EURO-D")]


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def residualize(df: pd.DataFrame, outcome: str) -> pd.Series:
    sub = df[["mergeid", "country", "survey_year", "age_floor", "cohort", outcome]].dropna().copy()
    X = pd.concat(
        [
            pd.Series(1.0, index=sub.index, name="const"),
            pd.get_dummies(sub["age_floor"].astype("Int64").astype(str), prefix="age", drop_first=True, dtype=float),
            pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float),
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


def main() -> None:
    panel = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    panel = panel[panel["country"].isin([12, 15, 17])].copy()
    years = sorted(panel["survey_year"].dropna().unique().tolist())
    year_to_x = {year: 120 + i * 110 for i, year in enumerate(years)}

    panels = []
    for outcome, title in OUTCOMES:
        sub = panel[["mergeid", "country", "survey_year", "age_floor", "cohort", outcome]].dropna().copy()
        sub["resid"] = residualize(sub, outcome)
        grp = sub.groupby(["country", "survey_year"], as_index=False)["resid"].mean()
        all_y = grp["resid"].tolist()
        y_min = min(all_y) - 0.05
        y_max = max(all_y) + 0.05

        left = 60
        top = 70 if outcome == "retired" else 310
        width = 1040
        height = 180
        plot_left = left + 60
        plot_right = left + width - 20
        plot_top = top + 20
        plot_bottom = top + height - 35

        lines = [
            f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="white" stroke="#d9d9d9"/>',
            f'<text x="{left + 8}" y="{top + 16}" font-size="13" font-family="Arial" font-weight="700">{esc(title)}</text>',
            f'<line x1="{scale(2013, min(years), max(years), plot_left, plot_right):.1f}" y1="{plot_top}" x2="{scale(2013, min(years), max(years), plot_left, plot_right):.1f}" y2="{plot_bottom}" stroke="#888" stroke-dasharray="5,4" stroke-width="1.2"/>',
            f'<text x="{scale(2013, min(years), max(years), plot_left, plot_right):.1f}" y="{plot_top + 12}" font-size="10" text-anchor="middle" font-family="Arial" fill="#666">2013</text>',
            f'<line x1="{plot_left}" y1="{scale(0, y_min, y_max, plot_bottom, plot_top):.1f}" x2="{plot_right}" y2="{scale(0, y_min, y_max, plot_bottom, plot_top):.1f}" stroke="#777" stroke-width="1"/>',
        ]

        for year in years:
            x = year_to_x[year]
            lines.append(f'<line x1="{x:.1f}" y1="{plot_bottom}" x2="{x:.1f}" y2="{plot_bottom + 4}" stroke="#999" stroke-width="0.8"/>')
            lines.append(f'<text x="{x:.1f}" y="{plot_bottom + 16}" font-size="9" text-anchor="middle" font-family="Arial">{int(year)}</text>')

        for country, label in COUNTRY_LABELS.items():
            cgrp = grp[grp["country"].eq(country)].sort_values("survey_year")
            pts = []
            for _, row in cgrp.iterrows():
                x = year_to_x[int(row["survey_year"])]
                y = scale(float(row["resid"]), y_min, y_max, plot_bottom, plot_top)
                pts.append(f"{x:.1f},{y:.1f}")
            if pts:
                lines.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{COUNTRY_COLORS[country]}" stroke-width="2.2"/>')
                for _, row in cgrp.iterrows():
                    x = year_to_x[int(row["survey_year"])]
                    y = scale(float(row["resid"]), y_min, y_max, plot_bottom, plot_top)
                    lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{COUNTRY_COLORS[country]}"/>')
        legend_y = top + 18
        for j, country in enumerate([15, 12, 17]):
            x = left + 790 + j * 82
            lines.append(f'<line x1="{x}" y1="{legend_y}" x2="{x + 18}" y2="{legend_y}" stroke="{COUNTRY_COLORS[country]}" stroke-width="2.4"/>')
            lines.append(f'<text x="{x + 24}" y="{legend_y + 4}" font-size="10" font-family="Arial">{COUNTRY_LABELS[country]}</text>')
        lines.append(f'<text x="{left + 60}" y="{top + height - 10}" font-size="10" font-family="Arial" fill="#555">Residuos tras controlar por edad y cohorte. La línea discontinua marca 2013, inicio de la fase-in española.</text>')
        panels.append("\n".join(lines))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="540" viewBox="0 0 1180 540">
<rect x="0" y="0" width="1180" height="540" fill="white"/>
<text x="40" y="34" font-size="18" font-family="Arial" font-weight="700">Diagnóstico de tendencias previas: España frente a Alemania y Francia</text>
<text x="40" y="52" font-size="11" font-family="Arial" fill="#444">Medias residuales por país y año tras controlar por edad fija y cohorte. Este gráfico es un chequeo visual de la hipótesis de tendencias paralelas.</text>
{''.join(panels)}
</svg>'''

    FIGS.mkdir(parents=True, exist_ok=True)
    out_path = FIGS / "figure_parallel_trends_diagnostic_es.svg"
    out_path.write_text(svg, encoding="utf-8")
    print("Wrote", out_path)


if __name__ == "__main__":
    main()
