from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from widowhood_event_study_share import alternating_demean, render_svg
from widowhood_stacked_did import chi2_sf, cluster_covariance


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "viudedad DiD"
FIGS = ROOT / "docs" / "figures"
PANEL_PATH = OUT / "widowhood_panel_preliminar.csv"
RESULTS_PATH = OUT / "widowhood_stacked_did_ref_m2_wide_results.csv"

REFERENCE = -2
WINDOW = (-5, 5)
EVENT_TIMES = list(range(WINDOW[0], WINDOW[1] + 1))
ESTIMATED_EVENT_TIMES = [k for k in EVENT_TIMES if k != REFERENCE]
OUTCOMES = ["eurod", "casp", "log_equiv_household_income", "adl", "iadl"]


def load_panel() -> pd.DataFrame:
    cols = [
        "mergeid",
        "survey_year",
        "partner_deceased_year",
        "age_int_sq_centered",
    ] + OUTCOMES
    panel = pd.read_csv(PANEL_PATH, usecols=lambda c: c in cols)
    panel["partner_deceased_year"] = pd.to_numeric(panel["partner_deceased_year"], errors="coerce")
    panel["survey_year"] = pd.to_numeric(panel["survey_year"], errors="coerce")
    return panel


def eligible_cohorts_ext(panel: pd.DataFrame) -> list[int]:
    cohorts = sorted(int(x) for x in panel["partner_deceased_year"].dropna().unique())
    min_year = int(panel["survey_year"].min())
    max_year = int(panel["survey_year"].max())
    return [g for g in cohorts if g + WINDOW[0] >= min_year and g + WINDOW[1] <= max_year]


def build_stack_ext(panel: pd.DataFrame, outcome: str, cohorts: list[int]) -> pd.DataFrame:
    pieces = []
    keep_cols = ["mergeid", "survey_year", "partner_deceased_year", "age_int_sq_centered", outcome]
    base = panel[keep_cols].dropna(subset=[outcome, "survey_year"]).copy()
    for cohort in cohorts:
        lo = cohort + WINDOW[0]
        hi = cohort + WINDOW[1]
        in_window = base["survey_year"].between(lo, hi)
        treated = base["partner_deceased_year"].eq(cohort)
        clean_control = base["partner_deceased_year"].isna() | base["partner_deceased_year"].gt(hi)
        sub = base.loc[in_window & (treated | clean_control)].copy()
        if sub.empty or not treated.loc[sub.index].any():
            continue
        sub["stack"] = cohort
        sub["treated_stack"] = treated.loc[sub.index].astype("int8")
        sub["event_time_stack"] = (sub["survey_year"] - cohort).astype("int16")
        pieces.append(sub)
    return pd.concat(pieces, ignore_index=True) if pieces else pd.DataFrame()


def estimate_outcome_ref(panel: pd.DataFrame, outcome: str, cohorts: list[int]) -> list[dict[str, object]]:
    stack = build_stack_ext(panel, outcome, cohorts)
    if stack.empty:
        return []

    for k in ESTIMATED_EVENT_TIMES:
        stack[f"event_{k}"] = (stack["treated_stack"].eq(1) & stack["event_time_stack"].eq(k)).astype(float)

    stack["person_stack"] = stack["mergeid"].astype(str) + "::" + stack["stack"].astype(str)
    stack["year_stack"] = stack["survey_year"].astype(str) + "::" + stack["stack"].astype(str)

    x_cols = [f"event_{k}" for k in ESTIMATED_EVENT_TIMES] + ["age_int_sq_centered"]
    model = stack[["mergeid", "person_stack", "year_stack", outcome] + x_cols].dropna().copy()
    demeaned = alternating_demean(model, [outcome] + x_cols, "person_stack", "year_stack", max_iter=12)
    y = demeaned[outcome].to_numpy(dtype=float)
    X = demeaned[x_cols].to_numpy(dtype=float)
    x_names = x_cols.copy()

    keep = np.nanstd(X, axis=0) > 1e-12
    X = X[:, keep]
    x_names = [name for name, flag in zip(x_names, keep) if flag]
    if X.size == 0:
        return []

    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    residual = y - X @ beta
    xtx_inv = np.linalg.pinv(X.T @ X)
    cov = cluster_covariance(X, residual, model["mergeid"], xtx_inv)

    pre_positions = [
        i
        for i, name in enumerate(x_names)
        if name.startswith("event_")
        and int(name.removeprefix("event_")) < 0
        and int(name.removeprefix("event_")) != REFERENCE
    ]
    pretrend_wald = np.nan
    pretrend_p = np.nan
    if pre_positions:
        b_pre = beta[pre_positions]
        cov_pre = cov[np.ix_(pre_positions, pre_positions)]
        pretrend_wald = float(b_pre.T @ np.linalg.pinv(cov_pre) @ b_pre)
        pretrend_p = chi2_sf(pretrend_wald, len(pre_positions))

    rows = []
    for i, (name, b) in enumerate(zip(x_names, beta)):
        if not name.startswith("event_"):
            continue
        event_time = int(name.removeprefix("event_"))
        se = float(np.sqrt(max(cov[i, i], 0.0)))
        rows.append(
            {
                "estimator": "stacked_did_ref_m2",
                "outcome": outcome,
                "event_time": event_time,
                "reference": REFERENCE,
                "coef": float(b),
                "se_cluster_person": se,
                "t_stat": float(b / se) if se > 0 else np.nan,
                "n_obs_stacked": int(len(model)),
                "n_persons": int(model["mergeid"].nunique()),
                "n_stacks": int(model["year_stack"].str.split("::").str[-1].nunique()),
                "pretrend_wald": pretrend_wald,
                "pretrend_df": len(pre_positions),
                "pretrend_p": pretrend_p,
            }
        )
    rows.append(
        {
            "estimator": "stacked_did_ref_m2",
            "outcome": outcome,
            "event_time": REFERENCE,
            "reference": REFERENCE,
            "coef": 0.0,
            "se_cluster_person": 0.0,
            "t_stat": np.nan,
            "n_obs_stacked": int(len(model)),
            "n_persons": int(model["mergeid"].nunique()),
            "n_stacks": int(model["year_stack"].str.split("::").str[-1].nunique()),
            "pretrend_wald": pretrend_wald,
            "pretrend_df": len(pre_positions),
            "pretrend_p": pretrend_p,
        }
    )
    return rows


def write_figures(results: pd.DataFrame) -> None:
    plot = results.rename(columns={"event_time": "event_bin"}).copy()
    plot["event_bin"] = plot["event_bin"].astype(str)
    order = [str(k) for k in EVENT_TIMES]
    labels = {
        "eurod": "EURO-D",
        "casp": "CASP-12",
        "log_equiv_household_income": "equivalized household income",
        "adl": "ADL limitations",
        "iadl": "IADL limitations",
    }
    for outcome in OUTCOMES:
        render_svg(
            plot,
            outcome,
            f"Stacked DiD ref. t=-2: {labels[outcome]}",
            "Window -5 to +5; reference year t=-2; t=-1 is estimated; vertical line marks widowhood at t=0.",
            FIGS / f"figure_widowhood_stacked_ref_m2_wide_{outcome}.svg",
            order,
        )


def main() -> None:
    panel = load_panel()
    cohorts = eligible_cohorts_ext(panel)
    print(f"Eligible cohorts for window {WINDOW}: {cohorts}")
    rows = []
    for outcome in OUTCOMES:
        rows.extend(estimate_outcome_ref(panel, outcome, cohorts))
        print(f"Estimated {outcome}")
    results = pd.DataFrame(rows)
    results = results.sort_values(["outcome", "event_time"])
    results.to_csv(RESULTS_PATH, index=False)
    write_figures(results)
    print(f"Wrote {RESULTS_PATH}")


if __name__ == "__main__":
    main()
