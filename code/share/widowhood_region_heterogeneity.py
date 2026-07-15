from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from widowhood_stacked_did import OUTCOMES, eligible_cohorts, estimate_outcome, render_svg


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WIDOW_DIR = PROJECT_ROOT / "viudedad DiD"
DOCS = PROJECT_ROOT / "docs"
FIGS = DOCS / "figures"
PANEL_PATH = WIDOW_DIR / "widowhood_panel_preliminar.csv"

COUNTRY_NAMES = {
    11: "Austria",
    12: "Germany",
    13: "Sweden",
    14: "Netherlands",
    15: "Spain",
    16: "Italy",
    17: "France",
    18: "Denmark",
    19: "Greece",
    20: "Switzerland",
    23: "Belgium",
    25: "Israel",
    28: "Czech Republic",
    29: "Poland",
    30: "Ireland",
    31: "Luxembourg",
    32: "Hungary",
    33: "Portugal",
    34: "Slovenia",
    35: "Estonia",
    47: "Croatia",
    48: "Lithuania",
    51: "Bulgaria",
    53: "Cyprus",
    55: "Finland",
    57: "Latvia",
    59: "Malta",
    61: "Romania",
    63: "Slovakia",
}

REGIONS = {
    "Northern Europe": [55, 18, 13],
    "Central Europe": [17, 12, 11, 23, 20, 14, 31],
    "Eastern Europe": [34, 29, 35, 48, 32, 28, 63, 47, 51, 57, 61],
    "Southern Europe": [16, 15, 59, 19, 25, 53, 33],
}
REGION_BY_COUNTRY = {country: region for region, countries in REGIONS.items() for country in countries}
STRONG_FAMILY_COUNTRIES = {16, 15, 29, 34, 61}
HET_OUTCOMES = ["eurod", "casp", "log_equiv_household_income", "adl", "iadl"]


def load_panel() -> pd.DataFrame:
    cols = [
        "mergeid",
        "survey_year",
        "partner_deceased_year",
        "age_int_sq_centered",
        "gender",
        "country",
        "yrbirth",
    ] + OUTCOMES
    panel = pd.read_csv(PANEL_PATH, usecols=lambda c: c in cols)
    panel["partner_deceased_year"] = pd.to_numeric(panel["partner_deceased_year"], errors="coerce")
    panel["survey_year"] = pd.to_numeric(panel["survey_year"], errors="coerce")
    panel["geo_region"] = panel["country"].map(REGION_BY_COUNTRY)
    panel["strong_family_ties"] = np.where(panel["country"].isin(STRONG_FAMILY_COUNTRIES), "strong_family_ties", "other_family_ties")
    panel["event_age"] = panel["partner_deceased_year"] - panel["yrbirth"]
    panel["event_age_group"] = pd.cut(
        panel["event_age"],
        bins=[49, 59, 69, 79, 120],
        labels=["50_59", "60_69", "70_79", "80plus"],
    ).astype("object")
    panel["sex"] = panel["gender"].map({1: "male", 2: "female"})
    panel["sex_age_group"] = panel["sex"].astype(str) + "_" + panel["event_age_group"].astype(str)
    panel.loc[panel["event_age_group"].isna() | panel["sex"].isna(), "sex_age_group"] = np.nan
    return panel


def group_counts(panel: pd.DataFrame, group_col: str) -> pd.DataFrame:
    ever = panel.loc[panel["partner_deceased_year"].notna()].drop_duplicates("mergeid")
    return (
        ever.groupby(group_col, dropna=False)
        .agg(
            ever_widowed_persons=("mergeid", "nunique"),
            countries=("country", "nunique"),
            mean_event_age=("event_age", "mean"),
        )
        .reset_index()
        .sort_values("ever_widowed_persons", ascending=False)
    )


def estimate_group(panel: pd.DataFrame, group_col: str, outcomes: list[str] = HET_OUTCOMES) -> pd.DataFrame:
    frames = []
    cohorts_all = eligible_cohorts(panel)
    for value in sorted(panel[group_col].dropna().unique(), key=lambda x: str(x)):
        sub = panel.loc[panel[group_col].eq(value)].copy()
        n_treated = sub.loc[sub["partner_deceased_year"].notna(), "mergeid"].nunique()
        if n_treated < 250:
            print(f"Skipping {group_col}={value}: n_treated={n_treated}")
            continue
        rows = []
        for outcome in outcomes:
            result_rows, _ = estimate_outcome(sub, outcome, cohorts_all)
            for row in result_rows:
                row["group"] = group_col
                row["group_value"] = value
                row["n_treated_group"] = int(n_treated)
                row["estimator"] = f"stacked_did_by_{group_col}"
            rows.extend(result_rows)
            print(f"Estimated {outcome} for {group_col}={value}: {len(result_rows)}")
        frames.append(pd.DataFrame(rows))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def write_figures(results: pd.DataFrame) -> None:
    order = ["-3", "-2", "0", "1", "2", "3"]
    subtitle = "Stacked DiD by group; individual-by-stack FE, year-by-stack FE, age-squared control; reference: -1."
    plot = results.rename(columns={"event_time": "event_bin"}).copy()
    plot["event_bin"] = plot["event_bin"].astype(str)
    for group_col in ["geo_region", "strong_family_ties"]:
        for value in plot.loc[plot["group"].eq(group_col), "group_value"].dropna().unique():
            sub = plot.loc[plot["group"].eq(group_col) & plot["group_value"].eq(value)].copy()
            slug = str(value).lower().replace(" ", "_")
            for outcome in ["eurod", "casp", "log_equiv_household_income"]:
                render_svg(
                    sub,
                    outcome,
                    f"{outcome}: {value}",
                    subtitle,
                    FIGS / f"figure_widowhood_stacked_{outcome}_{group_col}_{slug}.svg",
                    order,
                )


def render_html(results: pd.DataFrame, counts: dict[str, pd.DataFrame]) -> str:
    focus = results.loc[results["event_time"].isin([0, 1])].copy()
    keep = ["group", "group_value", "outcome", "event_time", "coef", "se_cluster_person", "t_stat", "n_persons", "n_treated_group", "pretrend_p"]
    focus = focus[keep].sort_values(["group", "group_value", "outcome", "event_time"])

    def fmt(df: pd.DataFrame, max_rows: int = 120) -> str:
        out = df.head(max_rows).copy()
        for col in out.select_dtypes(include=[float]).columns:
            out[col] = out[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
        return out.to_html(index=False, escape=False)

    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Heterogeneidad regional viudedad</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;margin:38px;line-height:1.45;color:#1f1f1f}}
h1{{font-size:27px}} h2{{font-size:19px;margin-top:30px;border-bottom:1px solid #ddd;padding-bottom:4px}}
table{{border-collapse:collapse;font-size:12px;margin:12px 0 24px 0;max-width:1150px}} th,td{{border:1px solid #ddd;padding:5px 7px;text-align:right}} th{{background:#f2f2f2}} td:first-child,th:first-child,td:nth-child(2),th:nth-child(2),td:nth-child(3),th:nth-child(3){{text-align:left}}
.box{{background:#f7f7f7;border-left:4px solid #333;padding:12px 14px;max-width:1050px;margin:16px 0}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;max-width:1150px}} img{{width:100%;border:1px solid #ddd}} figure{{margin:0 0 18px 0}} figcaption{{font-size:12px;color:#555}}
</style></head><body>
<h1>Heterogeneidad regional e individual en los efectos de la viudedad</h1>
<div class="box">Se replica la agrupacion regional del paper de referencia: Northern, Central, Eastern y Southern Europe. Tambien se estima heterogeneidad por lazos familiares fuertes, siguiendo la clasificacion de Italia, Espana, Polonia, Eslovenia y Rumania como paises con strong family ties. Finalmente se estima sexo por edad al enviudar.</div>
<h2>Composicion por region</h2>{fmt(counts["geo_region"])}
<h2>Composicion por lazos familiares fuertes</h2>{fmt(counts["strong_family_ties"])}
<h2>Composicion por sexo y edad al enviudar</h2>{fmt(counts["sex_age_group"], 80)}
<h2>Resultados stacked DiD por grupos: evento 0 y +1</h2>{fmt(focus, 300)}
<h2>Figuras regionales y family ties</h2>
<div class="grid">
<figure><img src="figures/figure_widowhood_stacked_eurod_geo_region_eastern_europe.svg"><figcaption>EURO-D, Eastern Europe.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_eurod_geo_region_southern_europe.svg"><figcaption>EURO-D, Southern Europe.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_casp_geo_region_eastern_europe.svg"><figcaption>CASP, Eastern Europe.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_casp_geo_region_central_europe.svg"><figcaption>CASP, Central Europe.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_eurod_strong_family_ties_strong_family_ties.svg"><figcaption>EURO-D, strong family ties.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_eurod_strong_family_ties_other_family_ties.svg"><figcaption>EURO-D, other countries.</figcaption></figure>
</div>
</body></html>"""


def main() -> None:
    panel = load_panel()
    counts = {
        "geo_region": group_counts(panel, "geo_region"),
        "strong_family_ties": group_counts(panel, "strong_family_ties"),
        "sex_age_group": group_counts(panel, "sex_age_group"),
    }
    for name, df in counts.items():
        df.to_csv(WIDOW_DIR / f"widowhood_heterogeneity_counts_{name}.csv", index=False)

    results = pd.concat(
        [
            estimate_group(panel, "geo_region"),
            estimate_group(panel, "strong_family_ties"),
            estimate_group(panel, "sex_age_group", outcomes=["eurod", "casp"]),
        ],
        ignore_index=True,
    )
    results.to_csv(WIDOW_DIR / "widowhood_stacked_region_family_heterogeneity.csv", index=False)
    write_figures(results)
    (DOCS / "widowhood_region_family_heterogeneity_es.html").write_text(render_html(results, counts), encoding="utf-8")
    print(f"Wrote {WIDOW_DIR / 'widowhood_stacked_region_family_heterogeneity.csv'}")
    print(f"Wrote {DOCS / 'widowhood_region_family_heterogeneity_es.html'}")


if __name__ == "__main__":
    main()
