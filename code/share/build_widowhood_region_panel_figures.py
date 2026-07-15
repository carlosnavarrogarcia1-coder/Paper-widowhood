from __future__ import annotations

import html
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "viudedad DiD"
FIGS = ROOT / "docs" / "figures"
RESULTS = OUT / "widowhood_stacked_region_family_heterogeneity.csv"

REGION_ORDER = ["Northern Europe", "Central Europe", "Eastern Europe", "Southern Europe"]
OUTCOMES = {
    "eurod": ("EURO-D", "figure_widowhood_region_panel_eurod.svg"),
    "log_equiv_household_income": (
        "Log renta equivalente",
        "figure_widowhood_region_panel_log_equiv_household_income.svg",
    ),
    "adl": ("Limitaciones ADL", "figure_widowhood_region_panel_adl.svg"),
    "casp": ("CASP-12", "figure_widowhood_region_panel_casp.svg"),
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def nice_num(x: float) -> str:
    if abs(x) >= 1:
        return f"{x:.1f}"
    return f"{x:.2f}"


def make_panel_svg(df: pd.DataFrame, outcome: str, title: str) -> str:
    data = df[
        (df["group"].eq("geo_region"))
        & (df["outcome"].eq(outcome))
        & (df["group_value"].isin(REGION_ORDER))
    ].copy()
    data = data[data["event_time"].isin([-3, -2, 0, 1, 2, 3])]
    if data.empty:
        raise ValueError(f"No data for {outcome}")
    refs = []
    for region in REGION_ORDER:
        base = data[data["group_value"].eq(region)]
        if base.empty:
            continue
        row = base.iloc[0].copy()
        row["event_time"] = -1
        row["coef"] = 0.0
        row["se_cluster_person"] = 0.0
        refs.append(row)
    if refs:
        data = pd.concat([data, pd.DataFrame(refs)], ignore_index=True)

    data["lo"] = data["coef"] - 1.96 * data["se_cluster_person"]
    data["hi"] = data["coef"] + 1.96 * data["se_cluster_person"]
    y_min = min(data["lo"].min(), 0)
    y_max = max(data["hi"].max(), 0)
    pad = max((y_max - y_min) * 0.12, 0.05)
    y_min -= pad
    y_max += pad

    width, height = 980, 720
    margin_l, margin_t = 78, 72
    panel_w, panel_h = 405, 245
    gap_x, gap_y = 54, 70
    plot_pad_l, plot_pad_r, plot_pad_t, plot_pad_b = 48, 18, 28, 42
    xs = [-3, -2, -1, 0, 1, 2, 3]

    def sx(x: float, col: int) -> float:
        left = margin_l + col * (panel_w + gap_x) + plot_pad_l
        span = panel_w - plot_pad_l - plot_pad_r
        return left + ((x + 3) / 6) * span

    def sy(y: float, row: int) -> float:
        top = margin_t + row * (panel_h + gap_y) + plot_pad_t
        span = panel_h - plot_pad_t - plot_pad_b
        return top + (1 - ((y - y_min) / (y_max - y_min))) * span

    parts: list[str] = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
    )
    parts.append("<style>")
    parts.append(
        "text{font-family:Arial,Helvetica,sans-serif;fill:#1f2a2d}"
        ".title{font-size:22px;font-weight:700}.sub{font-size:13px;fill:#607077}"
        ".panel-title{font-size:15px;font-weight:700}.axis{stroke:#8b989e;stroke-width:1}"
        ".grid{stroke:#dce3e6;stroke-width:1}.zero{stroke:#56656b;stroke-width:1.2}"
        ".line{fill:none;stroke:#0f6b63;stroke-width:2.4}.ci{stroke:#0f6b63;stroke-width:1.4}"
        ".dot{fill:#0f6b63}.ref{stroke:#9a6a00;stroke-width:1.3;stroke-dasharray:4 4}"
        ".tick{font-size:11px;fill:#607077}.note{font-size:12px;fill:#607077}"
    )
    parts.append("</style>")
    parts.append(f'<text x="40" y="36" class="title">Heterogeneidad regional: {esc(title)}</text>')
    parts.append(
        '<text x="40" y="58" class="sub">Stacked DiD por regiones europeas; referencia t=-1; barras: IC 95%.</text>'
    )

    ticks = [y_min, 0, y_max]
    for i, region in enumerate(REGION_ORDER):
        row, col = divmod(i, 2)
        left = margin_l + col * (panel_w + gap_x)
        top = margin_t + row * (panel_h + gap_y)
        plot_left = left + plot_pad_l
        plot_right = left + panel_w - plot_pad_r
        plot_top = top + plot_pad_t
        plot_bottom = top + panel_h - plot_pad_b

        sub = data[data["group_value"].eq(region)].sort_values("event_time")
        pre = sub["pretrend_p"].iloc[0] if not sub.empty else float("nan")
        treated = sub["n_treated_group"].iloc[0] if "n_treated_group" in sub else float("nan")

        parts.append(f'<rect x="{left}" y="{top}" width="{panel_w}" height="{panel_h}" fill="#ffffff" stroke="#d9e0e4"/>')
        parts.append(f'<text x="{left + 12}" y="{top + 20}" class="panel-title">{esc(region)}</text>')
        parts.append(
            f'<text x="{left + 12}" y="{top + 39}" class="note">N tratados={int(treated):,}; p pretrend={pre:.3f}</text>'.replace(",", ".")
        )
        parts.append(f'<line x1="{plot_left}" y1="{plot_bottom}" x2="{plot_right}" y2="{plot_bottom}" class="axis"/>')
        parts.append(f'<line x1="{plot_left}" y1="{plot_top}" x2="{plot_left}" y2="{plot_bottom}" class="axis"/>')
        parts.append(f'<line x1="{sx(0, col)}" y1="{plot_top}" x2="{sx(0, col)}" y2="{plot_bottom}" class="ref"/>')
        parts.append(f'<line x1="{plot_left}" y1="{sy(0, row)}" x2="{plot_right}" y2="{sy(0, row)}" class="zero"/>')

        for t in ticks:
            y = sy(t, row)
            parts.append(f'<line x1="{plot_left}" y1="{y}" x2="{plot_right}" y2="{y}" class="grid"/>')
            parts.append(f'<text x="{plot_left - 8}" y="{y + 4}" text-anchor="end" class="tick">{nice_num(t)}</text>')

        for x in xs:
            x_pos = sx(x, col)
            parts.append(f'<line x1="{x_pos}" y1="{plot_bottom}" x2="{x_pos}" y2="{plot_bottom + 4}" class="axis"/>')
            parts.append(f'<text x="{x_pos}" y="{plot_bottom + 19}" text-anchor="middle" class="tick">{x}</text>')

        coords = []
        for _, r in sub.iterrows():
            x_pos = sx(float(r["event_time"]), col)
            y_pos = sy(float(r["coef"]), row)
            lo = sy(float(r["lo"]), row)
            hi = sy(float(r["hi"]), row)
            coords.append(f"{x_pos:.1f},{y_pos:.1f}")
            parts.append(f'<line x1="{x_pos:.1f}" y1="{hi:.1f}" x2="{x_pos:.1f}" y2="{lo:.1f}" class="ci"/>')
            parts.append(f'<line x1="{x_pos - 5:.1f}" y1="{hi:.1f}" x2="{x_pos + 5:.1f}" y2="{hi:.1f}" class="ci"/>')
            parts.append(f'<line x1="{x_pos - 5:.1f}" y1="{lo:.1f}" x2="{x_pos + 5:.1f}" y2="{lo:.1f}" class="ci"/>')
        if coords:
            parts.append(f'<polyline points="{" ".join(coords)}" class="line"/>')
        for _, r in sub.iterrows():
            parts.append(
                f'<circle cx="{sx(float(r["event_time"]), col):.1f}" cy="{sy(float(r["coef"]), row):.1f}" r="4.2" class="dot"/>'
            )

        if row == 1:
            parts.append(f'<text x="{(plot_left + plot_right) / 2}" y="{top + panel_h - 8}" text-anchor="middle" class="note">Tiempo relativo a la viudedad</text>')
        if col == 0:
            parts.append(
                f'<text x="{left + 14}" y="{(plot_top + plot_bottom) / 2}" transform="rotate(-90 {left + 14} {(plot_top + plot_bottom) / 2})" text-anchor="middle" class="note">Coeficiente</text>'
            )

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    df = pd.read_csv(RESULTS)
    FIGS.mkdir(parents=True, exist_ok=True)
    for outcome, (title, filename) in OUTCOMES.items():
        svg = make_panel_svg(df, outcome, title)
        path = FIGS / filename
        path.write_text(svg, encoding="utf-8")
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
