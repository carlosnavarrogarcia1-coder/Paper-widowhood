from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from widowhood_stacked_did import OUTCOMES, eligible_cohorts, estimate_outcome, load_panel


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WIDOW_DIR = PROJECT_ROOT / "viudedad DiD"
DOCS = PROJECT_ROOT / "docs"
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

HET_OUTCOMES = ["eurod", "casp", "log_equiv_household_income", "adl", "iadl"]


def load_full_panel() -> pd.DataFrame:
    panel = pd.read_csv(PANEL_PATH)
    panel["country_name"] = panel["country"].map(COUNTRY_NAMES).fillna(panel["country"].astype(str))
    panel["event_age"] = panel["partner_deceased_year"] - panel["yrbirth"]
    panel["age_group"] = np.select(
        [panel["event_age"].lt(70), panel["event_age"].between(70, 79), panel["event_age"].ge(80)],
        ["lt70", "70_79", "80plus"],
        default="missing",
    )
    panel.loc[panel["event_age"].isna(), "age_group"] = np.nan
    panel["has_close_child_pre"] = panel.groupby("mergeid")["has_child_close_25km"].transform("first")
    panel["weekly_child_contact_pre"] = panel.groupby("mergeid")["has_weekly_child_contact"].transform("first")
    panel["baseline_health_poor"] = panel.groupby("mergeid")["sphus"].transform("first").ge(3).astype("float")
    panel.loc[panel.groupby("mergeid")["sphus"].transform("first").isna(), "baseline_health_poor"] = np.nan
    panel["baseline_income"] = panel.groupby("mergeid")["log_equiv_household_income"].transform("first")
    panel["baseline_income_low"] = np.nan
    for country, idx in panel.groupby("country").groups.items():
        values = panel.loc[idx, ["mergeid", "baseline_income"]].drop_duplicates()["baseline_income"].dropna()
        if values.empty:
            continue
        med = values.median()
        panel.loc[idx, "baseline_income_low"] = panel.loc[idx, "baseline_income"].lt(med).astype("float")
    return panel


def descriptive_tables(panel: pd.DataFrame) -> dict[str, pd.DataFrame]:
    ever = panel.loc[panel["partner_deceased_year"].notna()].copy()
    person = panel.sort_values(["mergeid", "survey_year"]).drop_duplicates("mergeid").copy()
    ever_person = ever.sort_values(["mergeid", "survey_year"]).drop_duplicates("mergeid").copy()
    tables = {}
    tables["sample_overview"] = pd.DataFrame(
        [
            {"metric": "panel_rows", "value": len(panel)},
            {"metric": "unique_persons", "value": panel["mergeid"].nunique()},
            {"metric": "ever_widowed_persons", "value": ever["mergeid"].nunique()},
            {"metric": "countries", "value": panel["country"].nunique()},
            {"metric": "waves", "value": panel["wave"].nunique() if "wave" in panel else np.nan},
            {"metric": "min_survey_year", "value": panel["survey_year"].min()},
            {"metric": "max_survey_year", "value": panel["survey_year"].max()},
            {"metric": "min_partner_death_year", "value": ever["partner_deceased_year"].min()},
            {"metric": "max_partner_death_year", "value": ever["partner_deceased_year"].max()},
        ]
    )
    tables["sex_composition"] = (
        ever_person["gender"].map({1: "male", 2: "female"}).value_counts(dropna=False).rename_axis("sex").reset_index(name="n_persons")
    )
    tables["age_at_widowhood"] = ever_person["event_age"].describe(percentiles=[0.1, 0.25, 0.5, 0.75, 0.9]).reset_index()
    tables["country_counts"] = (
        ever_person.groupby(["country", "country_name"], dropna=False)
        .agg(ever_widowed_persons=("mergeid", "nunique"))
        .reset_index()
        .sort_values("ever_widowed_persons", ascending=False)
    )
    tables["welfare_counts"] = (
        ever_person.groupby("welfare_regime", dropna=False)
        .agg(ever_widowed_persons=("mergeid", "nunique"))
        .reset_index()
        .sort_values("ever_widowed_persons", ascending=False)
    )
    tables["event_year_counts"] = (
        ever_person.groupby("partner_deceased_year")
        .agg(ever_widowed_persons=("mergeid", "nunique"))
        .reset_index()
        .sort_values("partner_deceased_year")
    )
    tables["event_time_support"] = (
        ever.groupby("event_time_years")
        .agg(n_obs=("mergeid", "size"), n_persons=("mergeid", "nunique"))
        .reset_index()
        .sort_values("event_time_years")
    )
    outcome_rows = []
    for outcome in OUTCOMES:
        if outcome not in panel.columns:
            continue
        s = panel[outcome].dropna()
        outcome_rows.append(
            {
                "outcome": outcome,
                "n_obs": int(s.shape[0]),
                "mean": s.mean(),
                "sd": s.std(),
                "p25": s.quantile(0.25),
                "median": s.quantile(0.5),
                "p75": s.quantile(0.75),
            }
        )
    tables["outcome_descriptives"] = pd.DataFrame(outcome_rows)
    return tables


def write_descriptives(tables: dict[str, pd.DataFrame]) -> None:
    for name, table in tables.items():
        table.to_csv(WIDOW_DIR / f"widowhood_descriptive_{name}.csv", index=False)


def prepare_for_stacked(panel: pd.DataFrame) -> pd.DataFrame:
    keep = [
        "mergeid",
        "survey_year",
        "partner_deceased_year",
        "age_int_sq_centered",
        "gender",
        "country",
        "welfare_regime",
        "age_group",
        "has_close_child_pre",
        "weekly_child_contact_pre",
        "baseline_health_poor",
        "baseline_income_low",
    ] + OUTCOMES
    return panel[[c for c in keep if c in panel.columns]].copy()


def estimate_group(panel: pd.DataFrame, group_col: str, outcomes: list[str] = HET_OUTCOMES) -> pd.DataFrame:
    base = prepare_for_stacked(panel)
    cohorts = eligible_cohorts(base)
    rows = []
    for value in sorted(base[group_col].dropna().unique(), key=lambda x: str(x)):
        sub = base.loc[base[group_col].eq(value)].copy()
        if sub["partner_deceased_year"].notna().sum() < 100:
            continue
        for outcome in outcomes:
            result_rows, _ = estimate_outcome(sub, outcome, cohorts)
            for row in result_rows:
                row["group"] = group_col
                row["group_value"] = value
                row["estimator"] = f"stacked_did_by_{group_col}"
            rows.extend(result_rows)
            print(f"Estimated {outcome} for {group_col}={value}: {len(result_rows)}")
    return pd.DataFrame(rows)


def render_html(tables: dict[str, pd.DataFrame], heterogeneity: pd.DataFrame) -> str:
    def table_html(df: pd.DataFrame, max_rows: int = 30) -> str:
        out = df.head(max_rows).copy()
        for col in out.select_dtypes(include=[float]).columns:
            out[col] = out[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
        return out.to_html(index=False, escape=False)

    het_focus = heterogeneity.loc[heterogeneity["event_time"].isin([0, 1])].copy()
    keep_cols = ["group", "group_value", "outcome", "event_time", "coef", "se_cluster_person", "t_stat", "n_persons", "pretrend_p"]
    het_focus = het_focus[keep_cols].sort_values(["group", "group_value", "outcome", "event_time"])
    for col in ["coef", "se_cluster_person", "t_stat", "pretrend_p"]:
        het_focus[col] = het_focus[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")

    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Descriptivos y heterogeneidad viudedad</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;margin:38px;line-height:1.45;color:#1f1f1f}}
h1{{font-size:26px}} h2{{font-size:18px;margin-top:28px;border-bottom:1px solid #ddd;padding-bottom:4px}}
table{{border-collapse:collapse;font-size:12px;margin:12px 0 22px 0}} th,td{{border:1px solid #ddd;padding:5px 7px;text-align:right}} th{{background:#f2f2f2}} td:first-child,th:first-child,td:nth-child(2),th:nth-child(2),td:nth-child(3),th:nth-child(3){{text-align:left}}
.box{{background:#f7f7f7;border-left:4px solid #333;padding:12px 14px;max-width:1050px}}
</style></head><body>
<h1>Viudedad: descriptivos, pa&iacute;ses y heterogeneidad individual</h1>
<div class="box">Este documento a&ntilde;ade los descriptivos necesarios para el paper y estima stacked DiD por grupos individuales y contexto de pa&iacute;s/r&eacute;gimen. Los resultados de heterogeneidad deben leerse como exploratorios hasta cerrar la especificaci&oacute;n final.</div>
<h2>Resumen de muestra</h2>{table_html(tables["sample_overview"])}
<h2>Composici&oacute;n por sexo</h2>{table_html(tables["sex_composition"])}
<h2>Edad al enviudar</h2>{table_html(tables["age_at_widowhood"])}
<h2>Pa&iacute;ses con m&aacute;s eventos</h2>{table_html(tables["country_counts"], 40)}
<h2>Reg&iacute;menes de bienestar</h2>{table_html(tables["welfare_counts"])}
<h2>Cohortes de fallecimiento</h2>{table_html(tables["event_year_counts"], 40)}
<h2>Soporte de tiempo de evento</h2>{table_html(tables["event_time_support"], 40)}
<h2>Descriptivos de outcomes</h2>{table_html(tables["outcome_descriptives"])}
<h2>Heterogeneidad stacked DiD: evento 0 y +1</h2>{het_focus.to_html(index=False, escape=False)}
</body></html>"""


def main() -> None:
    panel = load_full_panel()
    tables = descriptive_tables(panel)
    write_descriptives(tables)

    heterogeneity_frames = []
    for group_col in [
        "gender",
        "age_group",
        "has_close_child_pre",
        "weekly_child_contact_pre",
        "baseline_health_poor",
        "baseline_income_low",
        "welfare_regime",
        "country",
    ]:
        heterogeneity_frames.append(estimate_group(panel, group_col))
    heterogeneity = pd.concat(heterogeneity_frames, ignore_index=True)
    heterogeneity.to_csv(WIDOW_DIR / "widowhood_stacked_did_heterogeneity_full.csv", index=False)
    (DOCS / "widowhood_descriptives_heterogeneity_es.html").write_text(render_html(tables, heterogeneity), encoding="utf-8")
    print(f"Wrote {DOCS / 'widowhood_descriptives_heterogeneity_es.html'}")


if __name__ == "__main__":
    main()
