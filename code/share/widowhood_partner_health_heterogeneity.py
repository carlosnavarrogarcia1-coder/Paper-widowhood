from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from widowhood_event_study_share import render_svg, twfe_event_study
from widowhood_sa_cs_estimators import estimate_sun_abraham
from widowhood_stacked_did import OUTCOMES


ROOT = Path(__file__).resolve().parents[1]
WIDOW_DIR = ROOT / "viudedad DiD"
DOCS = ROOT / "docs"
FIGS = DOCS / "figures"
PANEL_PATH = WIDOW_DIR / "widowhood_panel_preliminar.csv"

ENRICHED_PANEL_PATH = WIDOW_DIR / "widowhood_panel_partner_predeath_health.csv"
RESULTS_PATH = WIDOW_DIR / "widowhood_partner_health_heterogeneity.csv"
SA_RESULTS_PATH = WIDOW_DIR / "widowhood_partner_health_sun_abraham_heterogeneity.csv"
COUNTS_PATH = WIDOW_DIR / "widowhood_partner_health_heterogeneity_counts.csv"
HTML_PATH = DOCS / "widowhood_partner_health_heterogeneity_es.html"

OUTCOMES_FOCUS = ["eurod", "log_equiv_household_income", "adl", "casp"]
WINDOW = (-5, 5)
REFERENCE = "-2"
EVENT_TIMES = list(range(WINDOW[0], WINDOW[1] + 1))
GROUP_ORDER = ["less_anticipable", "anticipable_health_decline"]
GROUP_LABELS = {
    "less_anticipable": "Menos anticipable",
    "anticipable_health_decline": "Anticipable por salud previa",
}
OUTCOME_LABELS = {
    "eurod": "EURO-D",
    "log_equiv_household_income": "Log renta equivalente",
    "adl": "Limitaciones ADL",
    "casp": "CASP-12",
}
PARTNER_HEALTH_COLS = [
    "sphus",
    "adl",
    "iadl",
    "eurod",
    "formal_home_care",
    "any_formal_care",
    "nursing_home_12m",
]


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def load_panel() -> pd.DataFrame:
    cols = [
        "mergeid",
        "survey_year",
        "partner_deceased_year",
        "partner_mergeid",
        "event_time_years",
        "age_int_sq_centered",
    ] + sorted(set(OUTCOMES + PARTNER_HEALTH_COLS))
    panel = pd.read_csv(PANEL_PATH, usecols=lambda c: c in cols)
    for col in ["survey_year", "partner_deceased_year", "event_time_years", "age_int_sq_centered"] + PARTNER_HEALTH_COLS:
        if col in panel:
            panel[col] = pd.to_numeric(panel[col], errors="coerce")
    return panel


def build_partner_predeath_health(panel: pd.DataFrame) -> pd.DataFrame:
    events = (
        panel.loc[
            panel["partner_deceased_year"].notna() & panel["partner_mergeid"].notna(),
            ["mergeid", "partner_mergeid", "partner_deceased_year"],
        ]
        .drop_duplicates("mergeid")
        .copy()
    )
    partner_history = panel[["mergeid", "survey_year"] + PARTNER_HEALTH_COLS].copy()
    merged = events.merge(
        partner_history,
        left_on="partner_mergeid",
        right_on="mergeid",
        how="left",
        suffixes=("", "_partner_record"),
    )
    merged = merged.loc[merged["survey_year"].lt(merged["partner_deceased_year"])].copy()
    merged["partner_last_health_gap_years"] = merged["partner_deceased_year"] - merged["survey_year"]
    merged = merged.sort_values(["mergeid", "survey_year"])
    last = merged.drop_duplicates("mergeid", keep="last").copy()

    rename = {"survey_year": "partner_last_health_year"}
    rename.update({col: f"partner_predeath_{col}" for col in PARTNER_HEALTH_COLS})
    last = last.rename(columns=rename)

    health_cols = [f"partner_predeath_{col}" for col in PARTNER_HEALTH_COLS]
    last["partner_predeath_health_observed"] = last[health_cols].notna().any(axis=1)
    last["partner_recent_predeath_health"] = (
        last["partner_predeath_health_observed"] & last["partner_last_health_gap_years"].le(5)
    )
    last["partner_predeath_poor_sphus"] = last["partner_predeath_sphus"].ge(4)
    last["partner_predeath_adl_limited"] = last["partner_predeath_adl"].ge(1)
    last["partner_predeath_iadl_limited"] = last["partner_predeath_iadl"].ge(1)
    last["partner_predeath_high_eurod"] = last["partner_predeath_eurod"].ge(4)
    last["partner_predeath_uses_care"] = (
        last["partner_predeath_formal_home_care"].eq(1)
        | last["partner_predeath_any_formal_care"].eq(1)
        | last["partner_predeath_nursing_home_12m"].eq(1)
    )

    flags = [
        "partner_predeath_poor_sphus",
        "partner_predeath_adl_limited",
        "partner_predeath_iadl_limited",
        "partner_predeath_high_eurod",
        "partner_predeath_uses_care",
    ]
    for col in flags:
        last[col] = last[col].astype("float").where(last["partner_recent_predeath_health"])
    last["partner_predeath_health_score"] = last[flags].sum(axis=1, min_count=1)
    last["partner_death_anticipability_group"] = pd.Series(pd.NA, index=last.index, dtype="object")
    last.loc[
        last["partner_recent_predeath_health"] & last["partner_predeath_health_score"].ge(1),
        "partner_death_anticipability_group",
    ] = "anticipable_health_decline"
    last.loc[
        last["partner_recent_predeath_health"] & last["partner_predeath_health_score"].eq(0),
        "partner_death_anticipability_group",
    ] = "less_anticipable"

    keep = [
        "mergeid",
        "partner_last_health_year",
        "partner_last_health_gap_years",
        "partner_predeath_health_observed",
        "partner_recent_predeath_health",
        "partner_predeath_health_score",
        "partner_death_anticipability_group",
    ] + health_cols + flags
    return last[keep]


def attach_partner_health(panel: pd.DataFrame, partner_health: pd.DataFrame) -> pd.DataFrame:
    enriched = panel.merge(partner_health, on="mergeid", how="left")
    return enriched


def make_counts(enriched: pd.DataFrame) -> pd.DataFrame:
    persons = enriched.drop_duplicates("mergeid").copy()
    persons["ever_widowed"] = persons["partner_deceased_year"].notna()
    return (
        persons.groupby("partner_death_anticipability_group", dropna=False)
        .agg(
            persons=("mergeid", "nunique"),
            ever_widowed_persons=("ever_widowed", "sum"),
            median_partner_last_health_gap_years=("partner_last_health_gap_years", "median"),
            mean_partner_predeath_health_score=("partner_predeath_health_score", "mean"),
            share_poor_sphus=("partner_predeath_poor_sphus", "mean"),
            share_adl_limited=("partner_predeath_adl_limited", "mean"),
            share_iadl_limited=("partner_predeath_iadl_limited", "mean"),
            share_high_eurod=("partner_predeath_high_eurod", "mean"),
            share_uses_care=("partner_predeath_uses_care", "mean"),
        )
        .reset_index()
        .sort_values("partner_death_anticipability_group", na_position="last")
    )


def estimate(enriched: pd.DataFrame) -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for group in GROUP_ORDER:
        sub = enriched.loc[enriched["partner_death_anticipability_group"].eq(group)].copy()
        sub = sub.loc[sub["event_time_years"].between(*WINDOW)].copy()
        sub["partner_health_event_bin"] = pd.Categorical(
            sub["event_time_years"].astype("Int64").astype(str),
            categories=["never"] + [str(k) for k in EVENT_TIMES],
            ordered=True,
        )
        n_treated = sub.loc[sub["partner_deceased_year"].notna(), "mergeid"].nunique()
        rows: list[dict[str, object]] = []
        for outcome in OUTCOMES_FOCUS:
            result = twfe_event_study(
                sub,
                outcome,
                event_col="partner_health_event_bin",
                event_bins=[str(k) for k in EVENT_TIMES],
                reference_bin=REFERENCE,
                control_cols=["age_int_sq_centered"],
                sample_name=f"partner_predeath_health_{group}",
            )
            outcome_rows = result["rows"]
            for row in outcome_rows:
                row["estimator"] = "widowed_only_twfe_ref_m2_by_partner_predeath_health"
                row["group"] = "partner_predeath_health"
                row["group_value"] = group
                row["n_treated_group"] = int(n_treated)
                row["event_time"] = int(row.pop("event_bin"))
                row["reference"] = int(REFERENCE)
                row["n_persons"] = row.pop("n_persons")
            rows.extend(outcome_rows)
            print(f"Estimated {outcome} for {group}: {len(outcome_rows)} rows")
        ref_rows = []
        for outcome in OUTCOMES_FOCUS:
            base = [row for row in rows if row["outcome"] == outcome]
            if not base:
                continue
            ref = base[0].copy()
            ref.update(
                {
                    "event_time": int(REFERENCE),
                    "coef": 0.0,
                    "se_cluster_person": 0.0,
                    "t_stat": np.nan,
                }
            )
            ref_rows.append(ref)
        rows.extend(ref_rows)
        frames.append(pd.DataFrame(rows))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def estimate_sun_abraham_by_partner_health(enriched: pd.DataFrame) -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    min_year = int(enriched["survey_year"].min())
    max_year = int(enriched["survey_year"].max())
    cohorts_all = sorted(int(c) for c in enriched["partner_deceased_year"].dropna().unique())
    cohorts_all = [c for c in cohorts_all if c - 3 >= min_year and c + 3 <= max_year]

    for group in GROUP_ORDER:
        is_group_treated = enriched["partner_death_anticipability_group"].eq(group)
        is_never = enriched["partner_deceased_year"].isna()
        sub = enriched.loc[is_never | is_group_treated].copy()
        sub["cohort"] = sub["partner_deceased_year"]
        sub["never_treated"] = sub["cohort"].isna()
        sub["event_time"] = sub["survey_year"] - sub["cohort"]
        cohorts = [c for c in cohorts_all if sub["cohort"].eq(c).any()]
        n_treated = sub.loc[sub["partner_deceased_year"].notna(), "mergeid"].nunique()
        rows = []
        for outcome in OUTCOMES_FOCUS:
            out = estimate_sun_abraham(sub, outcome, cohorts)
            if out.empty:
                continue
            out["estimator"] = "sun_abraham_iw_never_controls_by_partner_predeath_health"
            out["group"] = "partner_predeath_health"
            out["group_value"] = group
            out["n_treated_group"] = int(n_treated)
            rows.append(out)
            print(f"Estimated Sun-Abraham {outcome} for {group}: {len(out)} rows")
        if rows:
            frames.append(pd.concat(rows, ignore_index=True))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def write_figures(results: pd.DataFrame) -> None:
    FIGS.mkdir(parents=True, exist_ok=True)
    plot = results.rename(columns={"event_time": "event_bin"}).copy()
    plot["event_bin"] = plot["event_bin"].astype(str)
    order = [str(k) for k in EVENT_TIMES]
    for group in GROUP_ORDER:
        sub = plot.loc[plot["group_value"].eq(group)].copy()
        for outcome in OUTCOMES_FOCUS:
            render_svg(
                sub,
                outcome,
                f"{OUTCOME_LABELS[outcome]}: {GROUP_LABELS[group]}",
                "Stacked DiD window -5/+5; reference t=-2; t=-1 estimates immediate anticipation.",
                FIGS / f"figure_widowhood_partner_health_{outcome}_{group}.svg",
                order,
            )


def write_sa_figures(results: pd.DataFrame) -> None:
    FIGS.mkdir(parents=True, exist_ok=True)
    plot = results.rename(columns={"event_time": "event_bin"}).copy()
    plot["event_bin"] = plot["event_bin"].astype(str)
    order = ["-3", "-2", "0", "1", "2", "3"]
    for group in GROUP_ORDER:
        sub = plot.loc[plot["group_value"].eq(group)].copy()
        for outcome in OUTCOMES_FOCUS:
            render_svg(
                sub,
                outcome,
                f"Sun-Abraham {OUTCOME_LABELS[outcome]}: {GROUP_LABELS[group]}",
                "Sun-Abraham IW with never-treated controls; window -3/+3; reference t=-1.",
                FIGS / f"figure_widowhood_partner_health_sa_{outcome}_{group}.svg",
                order,
            )


def fmt_table(df: pd.DataFrame) -> str:
    out = df.copy()
    for col in out.select_dtypes(include=[float]).columns:
        out[col] = out[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
    return out.to_html(index=False, escape=False)


def render_html(sa_results: pd.DataFrame, twfe_results: pd.DataFrame, counts: pd.DataFrame) -> str:
    focus = sa_results.loc[
        sa_results["event_time"].isin([0, 1]),
        [
            "group_value",
            "outcome",
            "event_time",
            "coef",
            "se_cluster_person",
            "t_stat",
            "pretrend_p",
            "n_treated_group",
            "n_persons",
        ],
    ].copy()
    focus["group_value"] = focus["group_value"].map(GROUP_LABELS)
    focus["outcome"] = focus["outcome"].map(OUTCOME_LABELS)

    twfe_focus = twfe_results.loc[
        twfe_results["event_time"].isin([-1, 0, 1]),
        [
            "group_value",
            "outcome",
            "event_time",
            "coef",
            "se_cluster_person",
            "t_stat",
            "pretrend_p",
            "n_treated_group",
            "n_persons",
        ],
    ].copy()
    twfe_focus["group_value"] = twfe_focus["group_value"].map(GROUP_LABELS)
    twfe_focus["outcome"] = twfe_focus["outcome"].map(OUTCOME_LABELS)

    figures = []
    for outcome in OUTCOMES_FOCUS:
        for group in GROUP_ORDER:
            figures.append(
                f'<figure><img src="figures/figure_widowhood_partner_health_sa_{outcome}_{group}.svg">'
                f"<figcaption>{esc(OUTCOME_LABELS[outcome])}, {esc(GROUP_LABELS[group])}.</figcaption></figure>"
            )

    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Viudedad: salud previa del conyuge fallecido</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;margin:38px;line-height:1.45;color:#1f1f1f}}
h1{{font-size:27px}} h2{{font-size:19px;margin-top:30px;border-bottom:1px solid #ddd;padding-bottom:4px}}
table{{border-collapse:collapse;font-size:12px;margin:12px 0 24px;max-width:1150px}} th,td{{border:1px solid #ddd;padding:5px 7px;text-align:right}} th{{background:#f2f2f2}} td:first-child,th:first-child,td:nth-child(2),th:nth-child(2){{text-align:left}}
.box{{background:#f7f7f7;border-left:4px solid #333;padding:12px 14px;max-width:1050px;margin:16px 0}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;max-width:1150px}} img{{width:100%;border:1px solid #ddd}} figure{{margin:0 0 18px}} figcaption{{font-size:12px;color:#555}}
</style></head><body>
<h1>Heterogeneidad por salud previa del conyuge fallecido</h1>
<div class="box">La muerte se clasifica como anticipable cuando la ultima entrevista disponible del conyuge antes de morir, dentro de los cinco anos previos, muestra mala salud autopercibida, ADL/IADL, EURO-D alto o uso de cuidados. Si hay medicion reciente sin esos indicadores, se clasifica como menos anticipable. Casos sin medicion reciente quedan fuera de esta comparacion.</div>
<h2>Composicion</h2>{fmt_table(counts)}
<h2>Resultados principales: Sun-Abraham, t=0 y t=+1</h2>{fmt_table(focus)}
<h2>Diagnostico auxiliar dentro de viudos/as: t=-1, t=0 y t=+1</h2>{fmt_table(twfe_focus)}
<h2>Figuras</h2><div class="grid">{''.join(figures)}</div>
</body></html>"""


def main() -> None:
    panel = load_panel()
    partner_health = build_partner_predeath_health(panel)
    enriched = attach_partner_health(panel, partner_health)
    enriched.to_csv(ENRICHED_PANEL_PATH, index=False)

    counts = make_counts(enriched)
    counts.to_csv(COUNTS_PATH, index=False)

    sa_results = estimate_sun_abraham_by_partner_health(enriched)
    sa_results = sa_results.sort_values(["group_value", "outcome", "event_time"])
    sa_results.to_csv(SA_RESULTS_PATH, index=False)
    write_sa_figures(sa_results)

    results = estimate(enriched)
    results = results.sort_values(["group_value", "outcome", "event_time"])
    results.to_csv(RESULTS_PATH, index=False)
    write_figures(results)
    HTML_PATH.write_text(render_html(sa_results, results, counts), encoding="utf-8")

    print(f"Wrote {ENRICHED_PANEL_PATH}")
    print(f"Wrote {COUNTS_PATH}")
    print(f"Wrote {SA_RESULTS_PATH}")
    print(f"Wrote {RESULTS_PATH}")
    print(f"Wrote {HTML_PATH}")


if __name__ == "__main__":
    main()
