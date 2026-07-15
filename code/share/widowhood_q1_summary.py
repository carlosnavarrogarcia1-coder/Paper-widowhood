from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from widowhood_event_study_share import render_svg, twfe_event_study


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WIDOW_DIR = PROJECT_ROOT / "viudedad DiD"
FIGS = PROJECT_ROOT / "docs" / "figures"

PANEL_PATH = WIDOW_DIR / "widowhood_panel_preliminar.csv"

PRIMARY_OUTCOMES = ["eurod", "casp", "sphus", "log_equiv_household_income", "log_household_income", "adl", "iadl"]
MENTAL_OUTCOMES = ["eurod", "casp", "sphus"]
EVENT_BINS_33 = ["-3", "-2", "-1", "0", "1", "2", "3"]
EVENT_BINS_33_ALT_REF = ["-3", "-2", "0", "1", "2", "3"]


def load_panel() -> pd.DataFrame:
    panel = pd.read_csv(PANEL_PATH)
    panel["event_bin_q1"] = pd.Categorical(
        panel["event_time_years"].where(panel["event_time_years"].between(-3, 3)).astype("Int64").astype(str).replace("<NA>", "never"),
        categories=["never"] + EVENT_BINS_33,
        ordered=True,
    )
    panel["event_bin_q1_ref_m2"] = pd.Categorical(
        panel["event_time_years"].where(panel["event_time_years"].between(-3, 3)).astype("Int64").astype(str).replace("<NA>", "never"),
        categories=["never"] + EVENT_BINS_33_ALT_REF,
        ordered=True,
    )
    panel["event_age"] = panel["partner_deceased_year"] - panel["yrbirth"]
    panel["widow_age_group"] = np.where(panel["event_age"].lt(75), "below_75", "75_plus")
    panel.loc[panel["event_age"].isna(), "widow_age_group"] = np.nan
    panel["has_child_close_pre"] = panel.groupby("mergeid")["has_child_close_25km"].transform("first")
    panel["country_year"] = panel["country"].astype(str) + "_" + panel["survey_year"].astype(str)
    return panel


def estimate_set(
    panel: pd.DataFrame,
    sample_name: str,
    outcomes: list[str],
    reference_bin: str = "-1",
    event_col: str = "event_bin_q1",
    event_bins: list[str] | None = None,
    controls: list[str] | None = None,
    country_year_fe: bool = False,
) -> pd.DataFrame:
    rows = []
    event_bins = event_bins or EVENT_BINS_33
    controls = controls or ["age_int_sq_centered"]
    data = panel.loc[panel["event_time_years"].between(-3, 3)].copy()
    if country_year_fe:
        data = data.rename(columns={"survey_year": "survey_year_original"})
        data["survey_year"] = data["country_year"]
    for outcome in outcomes:
        if outcome not in data.columns:
            continue
        result = twfe_event_study(
            data,
            outcome,
            event_col=event_col,
            event_bins=event_bins,
            reference_bin=reference_bin,
            control_cols=[c for c in controls if c in data.columns],
            sample_name=sample_name,
        )
        rows.extend(result["rows"])
    return pd.DataFrame(rows)


def build_primary(panel: pd.DataFrame) -> pd.DataFrame:
    frames = [
        estimate_set(panel, "primary_window_-3_3", PRIMARY_OUTCOMES),
        estimate_set(panel, "country_year_fe_window_-3_3", PRIMARY_OUTCOMES, country_year_fe=True),
        estimate_set(
            panel,
            "anticipation_ref_-2_window_-3_3",
            PRIMARY_OUTCOMES,
            reference_bin="-2",
            event_col="event_bin_q1_ref_m2",
            event_bins=EVENT_BINS_33_ALT_REF,
        ),
    ]
    return pd.concat(frames, ignore_index=True)


def build_heterogeneity(panel: pd.DataFrame) -> pd.DataFrame:
    frames = []
    for value, label in [(1, "male"), (2, "female")]:
        frames.append(estimate_set(panel.loc[panel["gender"].eq(value)], f"sex_{label}", PRIMARY_OUTCOMES))
    for value, label in [(0, "no_close_child_pre"), (1, "close_child_pre")]:
        frames.append(estimate_set(panel.loc[panel["has_child_close_pre"].eq(value)], f"children_{label}", MENTAL_OUTCOMES))
    for value in sorted(panel["welfare_regime"].dropna().unique()):
        if value == "other":
            continue
        frames.append(estimate_set(panel.loc[panel["welfare_regime"].eq(value)], f"welfare_{value}", MENTAL_OUTCOMES))
    for value in ["below_75", "75_plus"]:
        frames.append(estimate_set(panel.loc[panel["widow_age_group"].eq(value)], f"age_{value}", MENTAL_OUTCOMES))
    return pd.concat(frames, ignore_index=True)


def build_mechanism(panel: pd.DataFrame) -> pd.DataFrame:
    frames = [
        estimate_set(panel, "mental_baseline", MENTAL_OUTCOMES),
        estimate_set(panel, "mental_plus_income", MENTAL_OUTCOMES, controls=["age_int_sq_centered", "log_equiv_household_income"]),
        estimate_set(
            panel,
            "mental_plus_income_wealth",
            MENTAL_OUTCOMES,
            controls=["age_int_sq_centered", "log_equiv_household_income", "asinh_net_worth"],
        ),
        estimate_set(panel, "mental_plus_income_and_function", MENTAL_OUTCOMES, controls=["age_int_sq_centered", "log_equiv_household_income", "adl", "iadl"]),
        estimate_set(
            panel,
            "mental_plus_income_wealth_function",
            MENTAL_OUTCOMES,
            controls=["age_int_sq_centered", "log_equiv_household_income", "asinh_net_worth", "adl", "iadl"],
        ),
    ]
    return pd.concat(frames, ignore_index=True)


def compact_event0(results: pd.DataFrame) -> pd.DataFrame:
    cols = ["sample", "outcome", "event_bin", "coef", "se_cluster_person", "t_stat", "n_obs", "n_persons", "pretrend_p"]
    return results.loc[results["event_bin"].astype(str).isin(["0", "1"]), cols].copy()


def render_all_figures(primary: pd.DataFrame, heterogeneity: pd.DataFrame, mechanism: pd.DataFrame) -> None:
    order = ["-3", "-2", "0", "1", "2", "3"]
    subtitle = "Preferred Q1 window -3 to +3; individual FE, year FE, age-squared control; reference bin: -1."
    pref = primary.loc[primary["sample"].eq("primary_window_-3_3")].copy()
    pref["event_bin"] = pref["event_bin"].astype(str)
    for outcome, title in [
        ("eurod", "Widowhood and depressive symptoms"),
        ("casp", "Widowhood and quality of life"),
        ("sphus", "Widowhood and self-rated health"),
        ("log_equiv_household_income", "Widowhood and equivalized household income"),
        ("adl", "Widowhood and ADL limitations"),
        ("iadl", "Widowhood and IADL limitations"),
    ]:
        render_svg(pref, outcome, title, subtitle, FIGS / f"figure_widowhood_q1_{outcome}.svg", order)

    for sample in ["sex_female", "sex_male"]:
        sub = heterogeneity.loc[heterogeneity["sample"].eq(sample)].copy()
        sub["event_bin"] = sub["event_bin"].astype(str)
        for outcome in ["eurod", "casp", "sphus"]:
            render_svg(sub, outcome, f"{outcome.upper()} by {sample.removeprefix('sex_')}", subtitle, FIGS / f"figure_widowhood_q1_{outcome}_{sample}.svg", order)


def table_html(df: pd.DataFrame, float_cols: list[str] | None = None) -> str:
    float_cols = float_cols or ["coef", "se_cluster_person", "t_stat", "pretrend_p"]
    out = df.copy()
    for col in float_cols:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce").map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
    headers = "".join(f"<th>{html.escape(str(c))}</th>" for c in out.columns)
    rows = []
    for _, row in out.iterrows():
        cells = "".join(f"<td>{html.escape(str(v))}</td>" for v in row)
        rows.append(f"<tr>{cells}</tr>")
    return f"<table><thead><tr>{headers}</tr></thead><tbody>{''.join(rows)}</tbody></table>"


def render_html(primary: pd.DataFrame, heterogeneity: pd.DataFrame, mechanism: pd.DataFrame) -> str:
    primary0 = compact_event0(primary)
    heter0 = compact_event0(heterogeneity)
    mech0 = compact_event0(mechanism)
    preferred = primary0.loc[primary0["sample"].eq("primary_window_-3_3")]
    country = primary0.loc[primary0["sample"].eq("country_year_fe_window_-3_3")]
    anticipation = primary0.loc[primary0["sample"].eq("anticipation_ref_-2_window_-3_3")]

    css = """
body{font-family:Arial,Helvetica,sans-serif;margin:38px;color:#1b1b1b;line-height:1.45}
h1{font-size:26px;margin-bottom:6px} h2{font-size:18px;margin-top:28px;border-bottom:1px solid #ddd;padding-bottom:4px}
p{max-width:980px} .note{color:#555}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
figure{margin:0 0 18px 0} img{width:100%;border:1px solid #ddd} figcaption{font-size:12px;color:#555}
table{border-collapse:collapse;font-size:12px;margin:12px 0 22px 0;max-width:100%;} th,td{border:1px solid #ddd;padding:5px 7px;text-align:right}
th:first-child,td:first-child,th:nth-child(2),td:nth-child(2){text-align:left} th{background:#f3f3f3}
.verdict{background:#f7f7f7;border-left:4px solid #444;padding:10px 14px;max-width:980px}
"""
    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Widowhood DiD results summary</title><style>{css}</style></head>
<body>
<h1>Widowhood, Health, and Material Conditions: Results Summary</h1>
<p class="note">Preferred specification: event window -3 to +3, individual fixed effects, year fixed effects, centered age-squared control, clustered standard errors by person. Reference period is event year -1.</p>
<div class="verdict"><strong>Bottom line.</strong> The strongest Q1-ready evidence is for quality of life (CASP), depressive symptoms (EURO-D), and household income. Self-rated health is clean but smaller. ADL/IADL are robust nulls. Income effects are substantively important but need caution because pre-event Wald diagnostics are not clean.</div>

<h2>Preferred Event-Study Figures</h2>
<div class="grid">
<figure><img src="figures/figure_widowhood_q1_eurod.svg"><figcaption>EURO-D depressive symptoms.</figcaption></figure>
<figure><img src="figures/figure_widowhood_q1_casp.svg"><figcaption>CASP quality of life.</figcaption></figure>
<figure><img src="figures/figure_widowhood_q1_sphus.svg"><figcaption>Self-rated health.</figcaption></figure>
<figure><img src="figures/figure_widowhood_q1_log_equiv_household_income.svg"><figcaption>Equivalized household income.</figcaption></figure>
<figure><img src="figures/figure_widowhood_q1_adl.svg"><figcaption>ADL limitations.</figcaption></figure>
<figure><img src="figures/figure_widowhood_q1_iadl.svg"><figcaption>IADL limitations.</figcaption></figure>
</div>

<h2>Preferred Estimates: Event 0 and +1</h2>
{table_html(preferred)}

<h2>Country-Year FE Robustness</h2>
<p>Country-year fixed effects absorb country-specific shocks and institutional timing. This is stricter than the baseline year FE.</p>
{table_html(country)}

<h2>Anticipation Check: Reference = -2</h2>
<p>This drops the usual -1 reference concern by using event year -2 as reference. It is a useful stress test for illness/caregiving anticipation immediately before partner death.</p>
{table_html(anticipation)}

<h2>Heterogeneity</h2>
<p>Sex, child proximity, welfare-regime, and age-at-widowhood splits. These are exploratory but useful for framing mechanisms.</p>
{table_html(heter0)}

<h2>Mechanism: Income Adjustment</h2>
    <p>These specifications compare mental-health estimates before and after adding equivalized household income, net worth, and then functional-health controls. Attenuation is descriptive, not causal mediation.</p>
{table_html(mech0)}

<h2>Robustness Assessment</h2>
<ul>
<li><strong>EURO-D:</strong> large and stable, but pre-event diagnostics remain a concern. Strong substantive result, moderate identification robustness.</li>
<li><strong>CASP:</strong> large, stable, and cleaner in the -3/+3 window. Best headline outcome.</li>
<li><strong>Self-rated health:</strong> smaller effect, clean pre-trends, especially visible among women. Good secondary physical-health outcome.</li>
<li><strong>ADL/IADL:</strong> no immediate functional deterioration. Treat as meaningful null results.</li>
<li><strong>Income:</strong> robust fall in raw and equivalized household income, but pre-trends require caution and careful framing.</li>
</ul>
</body></html>"""


def main() -> None:
    panel = load_panel()
    primary = build_primary(panel)
    heterogeneity = build_heterogeneity(panel)
    mechanism = build_mechanism(panel)

    primary.to_csv(WIDOW_DIR / "widowhood_q1_primary_results.csv", index=False)
    heterogeneity.to_csv(WIDOW_DIR / "widowhood_q1_heterogeneity_results.csv", index=False)
    mechanism.to_csv(WIDOW_DIR / "widowhood_q1_mechanism_results.csv", index=False)
    compact_event0(pd.concat([primary, heterogeneity, mechanism], ignore_index=True)).to_csv(
        WIDOW_DIR / "widowhood_q1_event0_summary.csv", index=False
    )
    render_all_figures(primary, heterogeneity, mechanism)
    (PROJECT_ROOT / "docs" / "widowhood_q1_results_summary.html").write_text(
        render_html(primary, heterogeneity, mechanism),
        encoding="utf-8",
    )
    print("Wrote Q1 summary outputs")


if __name__ == "__main__":
    main()
