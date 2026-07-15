from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from widowhood_event_study_share import render_svg
from widowhood_sa_cs_estimators import estimate_sun_abraham


ROOT = Path(__file__).resolve().parents[1]
WIDOW_DIR = ROOT / "viudedad DiD"
DOCS = ROOT / "docs"
FIGS = DOCS / "figures"
PANEL_PATH = WIDOW_DIR / "widowhood_panel_preliminar.csv"

ENRICHED_PANEL_PATH = WIDOW_DIR / "widowhood_panel_children_pre_event.csv"
RESULTS_PATH = WIDOW_DIR / "widowhood_children_sun_abraham_heterogeneity.csv"
COUNTS_PATH = WIDOW_DIR / "widowhood_children_heterogeneity_counts.csv"
HTML_PATH = DOCS / "widowhood_children_heterogeneity_es.html"

OUTCOMES = ["eurod", "log_equiv_household_income", "adl", "casp"]
CHILD_COLS = [
    "has_children",
    "n_children",
    "has_child_close_25km",
    "n_children_close_25km",
    "has_weekly_child_contact",
    "best_child_contact",
]
EVENT_TIMES = [-3, -2, -1, 0, 1, 2, 3]
GROUPS = {
    "pre_has_children": {
        "order": ["no_children_pre", "has_children_pre"],
        "labels": {
            "no_children_pre": "Sin hijos antes del evento",
            "has_children_pre": "Con hijos antes del evento",
        },
    },
    "pre_close_child": {
        "order": ["no_close_child_pre", "close_child_pre"],
        "labels": {
            "no_close_child_pre": "Sin hijo cercano antes del evento",
            "close_child_pre": "Con hijo cercano antes del evento",
        },
    },
    "pre_weekly_child_contact": {
        "order": ["no_weekly_child_contact_pre", "weekly_child_contact_pre"],
        "labels": {
            "no_weekly_child_contact_pre": "Sin contacto semanal con hijos",
            "weekly_child_contact_pre": "Con contacto semanal con hijos",
        },
    },
}
OUTCOME_LABELS = {
    "eurod": "EURO-D",
    "log_equiv_household_income": "Log renta equivalente",
    "adl": "Limitaciones ADL",
    "casp": "CASP-12",
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def load_panel() -> pd.DataFrame:
    cols = [
        "mergeid",
        "survey_year",
        "partner_deceased_year",
        "age_int_sq_centered",
    ] + OUTCOMES + CHILD_COLS
    panel = pd.read_csv(PANEL_PATH, usecols=lambda c: c in cols)
    for col in ["survey_year", "partner_deceased_year", "age_int_sq_centered"] + OUTCOMES + CHILD_COLS:
        if col in panel:
            panel[col] = pd.to_numeric(panel[col], errors="coerce")
    return panel


def first_observed_child_status(panel: pd.DataFrame) -> pd.DataFrame:
    ordered = panel.sort_values(["mergeid", "survey_year"]).copy()
    baseline = ordered.drop_duplicates("mergeid")[["mergeid"]].copy()
    for col in CHILD_COLS:
        first = ordered.dropna(subset=[col]).drop_duplicates("mergeid")[["mergeid", col]]
        baseline = baseline.merge(first.rename(columns={col: f"baseline_{col}"}), on="mergeid", how="left")
    return baseline


def pre_event_child_status(panel: pd.DataFrame) -> pd.DataFrame:
    treated = panel.loc[panel["partner_deceased_year"].notna(), ["mergeid", "partner_deceased_year"]].drop_duplicates("mergeid")
    hist = panel[["mergeid", "survey_year"] + CHILD_COLS].copy()
    merged = treated.merge(hist, on="mergeid", how="left")
    merged = merged.loc[merged["survey_year"].lt(merged["partner_deceased_year"])].copy()
    merged = merged.sort_values(["mergeid", "survey_year"])

    pre = treated[["mergeid"]].copy()
    for col in CHILD_COLS:
        last = merged.dropna(subset=[col]).drop_duplicates("mergeid", keep="last")[["mergeid", "survey_year", col]]
        last = last.rename(columns={"survey_year": f"pre_{col}_year", col: f"pre_{col}"})
        pre = pre.merge(last, on="mergeid", how="left")
    return pre


def build_child_groups(panel: pd.DataFrame) -> pd.DataFrame:
    baseline = first_observed_child_status(panel)
    pre = pre_event_child_status(panel)
    person = baseline.merge(pre, on="mergeid", how="left")

    for col in CHILD_COLS:
        person[f"event_or_baseline_{col}"] = person[f"pre_{col}"].combine_first(person[f"baseline_{col}"])

    has_children = person["event_or_baseline_has_children"]
    n_children = person["event_or_baseline_n_children"]
    person["pre_has_children"] = np.where(
        has_children.eq(1) | n_children.gt(0),
        "has_children_pre",
        np.where(has_children.eq(0) | n_children.eq(0), "no_children_pre", pd.NA),
    )

    close_child = person["event_or_baseline_has_child_close_25km"]
    n_close = person["event_or_baseline_n_children_close_25km"]
    person["pre_close_child"] = np.where(
        close_child.eq(1) | n_close.gt(0),
        "close_child_pre",
        np.where(close_child.eq(0) | n_close.eq(0), "no_close_child_pre", pd.NA),
    )

    weekly = person["event_or_baseline_has_weekly_child_contact"]
    person["pre_weekly_child_contact"] = np.where(
        weekly.eq(1),
        "weekly_child_contact_pre",
        np.where(weekly.eq(0), "no_weekly_child_contact_pre", pd.NA),
    )
    for col in GROUPS:
        person[col] = pd.Series(person[col], dtype="object")
    return person


def attach_child_groups(panel: pd.DataFrame, person: pd.DataFrame) -> pd.DataFrame:
    group_cols = list(GROUPS.keys())
    support_cols = [
        c
        for c in person.columns
        if (
            c.startswith("baseline_")
            or c.startswith("event_or_baseline_")
            or c.endswith("_year")
            or c in ["pre_n_children", "pre_n_children_close_25km"]
        )
        and c not in group_cols
    ]
    keep = ["mergeid"] + group_cols + support_cols
    return panel.merge(person[keep], on="mergeid", how="left")


def make_counts(enriched: pd.DataFrame) -> pd.DataFrame:
    persons = enriched.drop_duplicates("mergeid").copy()
    persons["ever_widowed"] = persons["partner_deceased_year"].notna()
    frames = []
    for group_col in GROUPS:
        counts = (
            persons.groupby(group_col, dropna=False)
            .agg(
                persons=("mergeid", "nunique"),
                ever_widowed_persons=("ever_widowed", "sum"),
                mean_baseline_n_children=("baseline_n_children", "mean"),
                mean_pre_n_children=("pre_n_children", "mean"),
            )
            .reset_index()
            .rename(columns={group_col: "group_value"})
        )
        counts["group"] = group_col
        frames.append(counts)
    return pd.concat(frames, ignore_index=True)


def eligible_cohorts(panel: pd.DataFrame) -> list[int]:
    min_year = int(panel["survey_year"].min())
    max_year = int(panel["survey_year"].max())
    cohorts = sorted(int(c) for c in panel["partner_deceased_year"].dropna().unique())
    return [c for c in cohorts if c - 3 >= min_year and c + 3 <= max_year]


def estimate(enriched: pd.DataFrame) -> pd.DataFrame:
    cohorts_all = eligible_cohorts(enriched)
    frames = []
    for group_col, spec in GROUPS.items():
        for value in spec["order"]:
            is_group_treated = enriched[group_col].eq(value)
            is_never = enriched["partner_deceased_year"].isna()
            sub = enriched.loc[is_never | is_group_treated].copy()
            sub["cohort"] = sub["partner_deceased_year"]
            sub["never_treated"] = sub["cohort"].isna()
            sub["event_time"] = sub["survey_year"] - sub["cohort"]
            cohorts = [c for c in cohorts_all if sub["cohort"].eq(c).any()]
            n_treated = sub.loc[sub["partner_deceased_year"].notna(), "mergeid"].nunique()
            if n_treated < 250:
                print(f"Skipping {group_col}={value}: n_treated={n_treated}")
                continue
            rows = []
            for outcome in OUTCOMES:
                out = estimate_sun_abraham(sub, outcome, cohorts)
                if out.empty:
                    continue
                out["estimator"] = "sun_abraham_iw_never_controls_by_children"
                out["group"] = group_col
                out["group_value"] = value
                out["n_treated_group"] = int(n_treated)
                rows.append(out)
                print(f"Estimated {outcome} for {group_col}={value}: {len(out)} rows")
            if rows:
                frames.append(pd.concat(rows, ignore_index=True))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def write_figures(results: pd.DataFrame) -> None:
    FIGS.mkdir(parents=True, exist_ok=True)
    plot = results.rename(columns={"event_time": "event_bin"}).copy()
    plot["event_bin"] = plot["event_bin"].astype(str)
    order = [str(k) for k in EVENT_TIMES if k != -1]
    for group_col, spec in GROUPS.items():
        for value in spec["order"]:
            sub = plot.loc[plot["group"].eq(group_col) & plot["group_value"].eq(value)].copy()
            if sub.empty:
                continue
            for outcome in ["eurod", "log_equiv_household_income"]:
                render_svg(
                    sub,
                    outcome,
                    f"{OUTCOME_LABELS[outcome]}: {spec['labels'][value]}",
                    "Sun-Abraham IW with never-treated controls; window -3/+3; reference t=-1.",
                    FIGS / f"figure_widowhood_children_{group_col}_{value}_{outcome}.svg",
                    order,
                )


def fmt_table(df: pd.DataFrame) -> str:
    out = df.copy()
    for col in out.select_dtypes(include=[float]).columns:
        out[col] = out[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
    return out.to_html(index=False, escape=False)


def render_html(results: pd.DataFrame, counts: pd.DataFrame) -> str:
    focus = results.loc[
        results["event_time"].isin([0, 1]),
        [
            "group",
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
    focus["group_value_label"] = focus.apply(
        lambda r: GROUPS.get(r["group"], {}).get("labels", {}).get(r["group_value"], r["group_value"]),
        axis=1,
    )
    focus["outcome"] = focus["outcome"].map(OUTCOME_LABELS)

    figures = []
    for group_col, spec in GROUPS.items():
        for outcome in ["eurod", "log_equiv_household_income"]:
            for value in spec["order"]:
                figures.append(
                    f'<figure><img src="figures/figure_widowhood_children_{group_col}_{value}_{outcome}.svg">'
                    f"<figcaption>{esc(OUTCOME_LABELS[outcome])}, {esc(spec['labels'][value])}.</figcaption></figure>"
                )
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Viudedad: heterogeneidad por hijos</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;margin:38px;line-height:1.45;color:#1f1f1f}}
h1{{font-size:27px}} h2{{font-size:19px;margin-top:30px;border-bottom:1px solid #ddd;padding-bottom:4px}}
table{{border-collapse:collapse;font-size:12px;margin:12px 0 24px;max-width:1150px}} th,td{{border:1px solid #ddd;padding:5px 7px;text-align:right}} th{{background:#f2f2f2}} td:first-child,th:first-child,td:nth-child(2),th:nth-child(2),td:nth-child(3),th:nth-child(3),td:last-child,th:last-child{{text-align:left}}
.box{{background:#f7f7f7;border-left:4px solid #333;padding:12px 14px;max-width:1050px;margin:16px 0}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;max-width:1150px}} img{{width:100%;border:1px solid #ddd}} figure{{margin:0 0 18px}} figcaption{{font-size:12px;color:#555}}
</style></head><body>
<h1>Heterogeneidad por hijos y proximidad familiar</h1>
<div class="box">Los grupos se definen con informacion previa al evento cuando existe: presencia de hijos, al menos un hijo a 25 km o menos, y contacto semanal con hijos. Si no hay medicion previa para nunca tratados, se usa la primera medicion observada como baseline. La salida usa Sun-Abraham IW con controles nunca tratados.</div>
<h2>Composicion</h2>{fmt_table(counts)}
<h2>Resultados t=0 y t=+1</h2>{fmt_table(focus)}
<h2>Figuras</h2><div class="grid">{''.join(figures)}</div>
</body></html>"""


def main() -> None:
    panel = load_panel()
    child_groups = build_child_groups(panel)
    enriched = attach_child_groups(panel, child_groups)
    enriched.to_csv(ENRICHED_PANEL_PATH, index=False)

    counts = make_counts(enriched)
    counts.to_csv(COUNTS_PATH, index=False)

    results = estimate(enriched)
    results = results.sort_values(["group", "group_value", "outcome", "event_time"])
    results.to_csv(RESULTS_PATH, index=False)
    write_figures(results)
    HTML_PATH.write_text(render_html(results, counts), encoding="utf-8")

    print(f"Wrote {ENRICHED_PANEL_PATH}")
    print(f"Wrote {COUNTS_PATH}")
    print(f"Wrote {RESULTS_PATH}")
    print(f"Wrote {HTML_PATH}")


if __name__ == "__main__":
    main()
