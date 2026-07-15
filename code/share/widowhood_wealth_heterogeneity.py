from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from widowhood_stacked_did import eligible_cohorts, estimate_outcome


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "viudedad DiD"
DOCS = ROOT / "docs"
FIGS = DOCS / "figures"
PANEL_PATH = OUT / "widowhood_panel_preliminar.csv"

RESULTS_PATH = OUT / "widowhood_stacked_wealth_heterogeneity.csv"
COUNTS_PATH = OUT / "widowhood_wealth_heterogeneity_counts.csv"
HTML_PATH = DOCS / "widowhood_wealth_heterogeneity_es.html"

OUTCOMES = ["eurod", "log_equiv_household_income", "adl", "casp"]
LABELS = {
    "eurod": "EURO-D",
    "log_equiv_household_income": "Log renta equivalente",
    "adl": "Limitaciones ADL",
    "casp": "CASP-12",
}
GROUP_ORDER = ["low_initial_wealth", "high_initial_wealth"]
GROUP_LABELS = {
    "low_initial_wealth": "Baja riqueza inicial",
    "high_initial_wealth": "Alta riqueza inicial",
}


def esc(x: object) -> str:
    return html.escape(str(x), quote=True)


def load_panel() -> pd.DataFrame:
    cols = [
        "mergeid",
        "survey_year",
        "partner_deceased_year",
        "age_int_sq_centered",
        "country",
        "net_worth",
    ] + OUTCOMES
    panel = pd.read_csv(PANEL_PATH, usecols=lambda c: c in cols)
    panel["survey_year"] = pd.to_numeric(panel["survey_year"], errors="coerce")
    panel["partner_deceased_year"] = pd.to_numeric(panel["partner_deceased_year"], errors="coerce")
    panel["net_worth"] = pd.to_numeric(panel["net_worth"], errors="coerce")

    ordered = panel.sort_values(["mergeid", "survey_year"])
    baseline = (
        ordered.dropna(subset=["net_worth"])
        .drop_duplicates("mergeid")[["mergeid", "country", "net_worth"]]
        .rename(columns={"country": "baseline_country", "net_worth": "baseline_net_worth"})
    )
    med = (
        baseline.groupby("baseline_country", dropna=False)["baseline_net_worth"]
        .median()
        .rename("country_median_baseline_net_worth")
        .reset_index()
    )
    baseline = baseline.merge(med, on="baseline_country", how="left")
    baseline["wealth_group"] = np.where(
        baseline["baseline_net_worth"].le(baseline["country_median_baseline_net_worth"]),
        "low_initial_wealth",
        "high_initial_wealth",
    )
    baseline.loc[
        baseline["baseline_net_worth"].isna()
        | baseline["country_median_baseline_net_worth"].isna(),
        "wealth_group",
    ] = np.nan
    return panel.merge(
        baseline[
            [
                "mergeid",
                "baseline_country",
                "baseline_net_worth",
                "country_median_baseline_net_worth",
                "wealth_group",
            ]
        ],
        on="mergeid",
        how="left",
    )


def make_counts(panel: pd.DataFrame) -> pd.DataFrame:
    persons = panel.drop_duplicates("mergeid").copy()
    treated = panel.loc[panel["partner_deceased_year"].notna(), ["mergeid"]].drop_duplicates()
    persons["ever_widowed"] = persons["mergeid"].isin(set(treated["mergeid"]))
    return (
        persons.groupby("wealth_group", dropna=False)
        .agg(
            persons=("mergeid", "nunique"),
            ever_widowed_persons=("ever_widowed", "sum"),
            countries=("baseline_country", "nunique"),
            median_baseline_net_worth=("baseline_net_worth", "median"),
            mean_baseline_net_worth=("baseline_net_worth", "mean"),
        )
        .reset_index()
        .sort_values("wealth_group")
    )


def estimate(panel: pd.DataFrame) -> pd.DataFrame:
    cohorts_all = eligible_cohorts(panel)
    frames: list[pd.DataFrame] = []
    for group in GROUP_ORDER:
        sub = panel.loc[panel["wealth_group"].eq(group)].copy()
        n_treated = sub.loc[sub["partner_deceased_year"].notna(), "mergeid"].nunique()
        rows = []
        for outcome in OUTCOMES:
            result_rows, _ = estimate_outcome(sub, outcome, cohorts_all)
            for row in result_rows:
                row["estimator"] = "stacked_did_by_initial_wealth"
                row["group"] = "initial_wealth"
                row["group_value"] = group
                row["n_treated_group"] = int(n_treated)
            rows.extend(result_rows)
            print(f"Estimated {outcome} for {group}: {len(result_rows)} rows")
        frames.append(pd.DataFrame(rows))
    return pd.concat(frames, ignore_index=True)


def nice_num(x: float) -> str:
    if abs(x) >= 1:
        return f"{x:.1f}"
    return f"{x:.2f}"


def make_two_panel_svg(results: pd.DataFrame, outcome: str) -> str:
    data = results[(results["outcome"].eq(outcome)) & (results["event_time"].isin([-3, -2, 0, 1, 2, 3]))].copy()
    refs = []
    for group in GROUP_ORDER:
        base = data[data["group_value"].eq(group)]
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

    width, height = 980, 390
    margin_l, margin_t = 70, 72
    panel_w, panel_h, gap_x = 410, 245, 42
    plot_l, plot_r, plot_t, plot_b = 48, 18, 28, 42
    xs = [-3, -2, -1, 0, 1, 2, 3]

    def sx(x: float, col: int) -> float:
        left = margin_l + col * (panel_w + gap_x) + plot_l
        return left + ((x + 3) / 6) * (panel_w - plot_l - plot_r)

    def sy(y: float) -> float:
        top = margin_t + plot_t
        return top + (1 - ((y - y_min) / (y_max - y_min))) * (panel_h - plot_t - plot_b)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<style>",
        "text{font-family:Arial,Helvetica,sans-serif;fill:#1f2a2d}.title{font-size:22px;font-weight:700}.sub{font-size:13px;fill:#607077}.panel-title{font-size:15px;font-weight:700}.axis{stroke:#8b989e;stroke-width:1}.grid{stroke:#dce3e6;stroke-width:1}.zero{stroke:#56656b;stroke-width:1.2}.line{fill:none;stroke:#0f6b63;stroke-width:2.4}.ci{stroke:#0f6b63;stroke-width:1.4}.dot{fill:#0f6b63}.ref{stroke:#9a6a00;stroke-width:1.3;stroke-dasharray:4 4}.tick{font-size:11px;fill:#607077}.note{font-size:12px;fill:#607077}",
        "</style>",
        f'<text x="40" y="36" class="title">Heterogeneidad por riqueza inicial: {esc(LABELS[outcome])}</text>',
        '<text x="40" y="58" class="sub">Stacked DiD; grupos definidos por mediana de riqueza neta inicial dentro de pais; referencia t=-1.</text>',
    ]
    ticks = [y_min, 0, y_max]
    for col, group in enumerate(GROUP_ORDER):
        left = margin_l + col * (panel_w + gap_x)
        top = margin_t
        plot_left = left + plot_l
        plot_right = left + panel_w - plot_r
        plot_top = top + plot_t
        plot_bottom = top + panel_h - plot_b
        sub = data[data["group_value"].eq(group)].sort_values("event_time")
        pre = sub["pretrend_p"].iloc[0] if not sub.empty else np.nan
        treated = sub["n_treated_group"].iloc[0] if "n_treated_group" in sub and not sub.empty else np.nan

        parts.append(f'<rect x="{left}" y="{top}" width="{panel_w}" height="{panel_h}" fill="#ffffff" stroke="#d9e0e4"/>')
        parts.append(f'<text x="{left + 12}" y="{top + 20}" class="panel-title">{esc(GROUP_LABELS[group])}</text>')
        parts.append(f'<text x="{left + 12}" y="{top + 39}" class="note">N tratados={int(treated):,}; p pretrend={pre:.3f}</text>'.replace(",", "."))
        parts.append(f'<line x1="{plot_left}" y1="{plot_bottom}" x2="{plot_right}" y2="{plot_bottom}" class="axis"/>')
        parts.append(f'<line x1="{plot_left}" y1="{plot_top}" x2="{plot_left}" y2="{plot_bottom}" class="axis"/>')
        parts.append(f'<line x1="{sx(0, col)}" y1="{plot_top}" x2="{sx(0, col)}" y2="{plot_bottom}" class="ref"/>')
        parts.append(f'<line x1="{plot_left}" y1="{sy(0)}" x2="{plot_right}" y2="{sy(0)}" class="zero"/>')

        for t in ticks:
            y = sy(t)
            parts.append(f'<line x1="{plot_left}" y1="{y}" x2="{plot_right}" y2="{y}" class="grid"/>')
            parts.append(f'<text x="{plot_left - 8}" y="{y + 4}" text-anchor="end" class="tick">{nice_num(t)}</text>')
        for x in xs:
            x_pos = sx(x, col)
            parts.append(f'<line x1="{x_pos}" y1="{plot_bottom}" x2="{x_pos}" y2="{plot_bottom + 4}" class="axis"/>')
            parts.append(f'<text x="{x_pos}" y="{plot_bottom + 19}" text-anchor="middle" class="tick">{x}</text>')

        coords = []
        for _, r in sub.iterrows():
            x_pos = sx(float(r["event_time"]), col)
            y_pos = sy(float(r["coef"]))
            lo = sy(float(r["lo"]))
            hi = sy(float(r["hi"]))
            coords.append(f"{x_pos:.1f},{y_pos:.1f}")
            parts.append(f'<line x1="{x_pos:.1f}" y1="{hi:.1f}" x2="{x_pos:.1f}" y2="{lo:.1f}" class="ci"/>')
            parts.append(f'<line x1="{x_pos - 5:.1f}" y1="{hi:.1f}" x2="{x_pos + 5:.1f}" y2="{hi:.1f}" class="ci"/>')
            parts.append(f'<line x1="{x_pos - 5:.1f}" y1="{lo:.1f}" x2="{x_pos + 5:.1f}" y2="{lo:.1f}" class="ci"/>')
        if coords:
            parts.append(f'<polyline points="{" ".join(coords)}" class="line"/>')
        for _, r in sub.iterrows():
            parts.append(f'<circle cx="{sx(float(r["event_time"]), col):.1f}" cy="{sy(float(r["coef"])):.1f}" r="4.2" class="dot"/>')
        parts.append(f'<text x="{(plot_left + plot_right) / 2}" y="{top + panel_h - 8}" text-anchor="middle" class="note">Tiempo relativo a la viudedad</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def fmt_table(df: pd.DataFrame) -> str:
    out = df.copy()
    for col in out.select_dtypes(include=[float]).columns:
        out[col] = out[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
    return out.to_html(index=False, escape=False)


def render_html(results: pd.DataFrame, counts: pd.DataFrame) -> str:
    focus = results.loc[results["event_time"].isin([0, 1]), [
        "outcome",
        "event_time",
        "coef",
        "se_cluster_person",
        "t_stat",
        "pretrend_p",
        "group_value",
        "n_treated_group",
    ]].copy()
    focus["outcome"] = focus["outcome"].map(LABELS)
    focus["group_value"] = focus["group_value"].map(GROUP_LABELS)
    figures = "\n".join(
        f'<figure><img src="figures/figure_widowhood_wealth_panel_{outcome}.svg"><figcaption>{esc(label)} por riqueza inicial.</figcaption></figure>'
        for outcome, label in LABELS.items()
    )
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Heterogeneidad por riqueza inicial</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;margin:38px;line-height:1.45;color:#1f1f1f}}
h1{{font-size:27px}} h2{{font-size:19px;margin-top:30px;border-bottom:1px solid #ddd;padding-bottom:4px}}
table{{border-collapse:collapse;font-size:12px;margin:12px 0 24px;max-width:1100px}} th,td{{border:1px solid #ddd;padding:5px 7px;text-align:right}} th{{background:#f2f2f2}} td:first-child,th:first-child,td:nth-child(7),th:nth-child(7){{text-align:left}}
.box{{background:#f7f7f7;border-left:4px solid #333;padding:12px 14px;max-width:1050px;margin:16px 0}}
.grid{{display:grid;grid-template-columns:1fr;gap:18px;max-width:1050px}} img{{width:100%;border:1px solid #ddd}} figure{{margin:0 0 18px}} figcaption{{font-size:12px;color:#555}}
</style></head><body>
<h1>Heterogeneidad por riqueza inicial</h1>
<div class="box">Los grupos se definen por riqueza neta inicial por debajo o por encima de la mediana de su pais. Esta variable se interpreta como vulnerabilidad pretratamiento, no como control contemporaneo.</div>
<h2>Composicion</h2>{fmt_table(counts)}
<h2>Resultados t=0 y t=+1</h2>{fmt_table(focus)}
<h2>Figuras</h2><div class="grid">{figures}</div>
</body></html>"""


def main() -> None:
    panel = load_panel()
    counts = make_counts(panel)
    counts.to_csv(COUNTS_PATH, index=False)
    results = estimate(panel)
    results.to_csv(RESULTS_PATH, index=False)
    FIGS.mkdir(parents=True, exist_ok=True)
    for outcome in OUTCOMES:
        (FIGS / f"figure_widowhood_wealth_panel_{outcome}.svg").write_text(make_two_panel_svg(results, outcome), encoding="utf-8")
    HTML_PATH.write_text(render_html(results, counts), encoding="utf-8")
    print(f"Wrote {RESULTS_PATH}")
    print(f"Wrote {COUNTS_PATH}")
    print(f"Wrote {HTML_PATH}")


if __name__ == "__main__":
    main()
