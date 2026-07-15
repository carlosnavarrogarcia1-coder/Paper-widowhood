from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from retirement_first_stage_share import spain_long_career_threshold_years, spain_ordinary_age_months


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
OUTCOMES = ["retired", "eurod", "adl", "sphus", "casp"]
BIN_LABELS = ["[-48,-37]", "[-36,-25]", "[-24,-13]", "[-12,-7]", "[-6,-1]", "0", "[1,6]", "[7,12]", "[13,24]", "[25,36]"]
EVENT_BINS = [label for label in BIN_LABELS if label != "[-12,-7]"]
PRE_BINS = ["[-24,-13]", "[-6,-1]"]


def chi2_sf_2df(x: float) -> float:
    return float(np.exp(-x / 2.0))


def design_controls(sub: pd.DataFrame, spec: str) -> pd.DataFrame:
    if spec == "age_floor_fe":
        controls = [
            pd.get_dummies(sub["age_floor"].astype("Int64").astype(str), prefix="age", drop_first=True, dtype=float),
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float),
        ]
    elif spec == "age_month_fe":
        controls = [
            pd.get_dummies(sub["age_months"].round().astype("Int64").astype(str), prefix="age_month", drop_first=True, dtype=float),
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float),
        ]
    elif spec == "age_poly3":
        age = (sub["age_months"] - sub["age_months"].mean()) / 12.0
        controls = [
            pd.DataFrame(
                {
                    "age_years_c": age,
                    "age_years_c2": age**2,
                    "age_years_c3": age**3,
                },
                index=sub.index,
            ),
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float),
        ]
    elif spec == "cohort_age_trend":
        age = (sub["age_months"] - sub["age_months"].mean()) / 12.0
        cohort = sub["cohort"].astype("Int64").astype(str)
        cohort_dummies = pd.get_dummies(cohort, prefix="cohort", drop_first=True, dtype=float)
        trend_interactions = cohort_dummies.multiply(age, axis=0)
        trend_interactions = trend_interactions.rename(columns={c: f"{c}_x_age" for c in trend_interactions.columns})
        controls = [
            pd.get_dummies(sub["age_floor"].astype("Int64").astype(str), prefix="age", drop_first=True, dtype=float),
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            cohort_dummies,
            trend_interactions,
        ]
    else:
        raise ValueError(f"Unknown control spec: {spec}")
    return pd.concat(controls, axis=1)


def cluster_ols(y: np.ndarray, x: np.ndarray, clusters: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    resid = y - x @ beta
    bread = np.linalg.pinv(x.T @ x)
    meat = np.zeros((x.shape[1], x.shape[1]))
    positions = np.arange(len(clusters))
    for g in pd.unique(clusters):
        pos = positions[clusters == g]
        score = x[pos, :].T @ resid[pos]
        meat += np.outer(score, score)
    cov = bread @ meat @ bread
    return beta, cov


def add_event_bins(df: pd.DataFrame, legal_age_col: str) -> pd.DataFrame:
    out = df.copy()
    out["months_to_eligibility_variant"] = out[legal_age_col] - out["age_months"]
    out["months_from_eligibility_variant"] = -out["months_to_eligibility_variant"]
    out["eligible_variant"] = out["age_months"].ge(out[legal_age_col]).astype(float)
    out.loc[out[legal_age_col].isna() | out["age_months"].isna(), "eligible_variant"] = np.nan
    out["months_bin"] = pd.cut(
        out["months_from_eligibility_variant"],
        bins=[-49, -37, -25, -13, -7, -1, 0, 6, 12, 24, 36],
        labels=BIN_LABELS,
    )
    return out


def reduced_form(df: pd.DataFrame, outcome: str, control_spec: str) -> dict[str, float]:
    sub = df[[outcome, "eligible_variant", "mergeid", "wave", "age_floor", "age_months", "cohort"]].dropna().copy()
    if len(sub) < 100:
        return {"n": len(sub), "coef": np.nan, "se": np.nan, "t": np.nan}
    x = pd.concat(
        [
            pd.Series(1.0, index=sub.index, name="const"),
            sub["eligible_variant"].rename("eligible_variant"),
            design_controls(sub, control_spec),
        ],
        axis=1,
    )
    beta, cov = cluster_ols(sub[outcome].to_numpy(float), x.to_numpy(float), sub["mergeid"].to_numpy())
    se = float(np.sqrt(max(cov[1, 1], 0.0)))
    return {"n": len(sub), "coef": float(beta[1]), "se": se, "t": float(beta[1] / se) if se > 0 else np.nan}


def local_polynomial_threshold(
    df: pd.DataFrame,
    outcome: str,
    bandwidth: int,
    degree: int,
    interacted_slopes: bool,
) -> dict[str, float]:
    sub = df[
        df["months_to_eligibility_variant"].between(-bandwidth, bandwidth)
    ][[outcome, "eligible_variant", "months_from_eligibility_variant", "mergeid", "wave", "cohort"]].dropna().copy()
    if len(sub) < 100:
        return {"n": len(sub), "coef": np.nan, "se": np.nan, "t": np.nan}
    running = sub["months_from_eligibility_variant"] / 12.0
    terms = {"running": running}
    if degree >= 2:
        terms["running2"] = running**2
    if degree >= 3:
        terms["running3"] = running**3
    running_terms = pd.DataFrame(terms, index=sub.index)
    pieces = [
        pd.Series(1.0, index=sub.index, name="const"),
        sub["eligible_variant"].rename("eligible_variant"),
        running_terms,
    ]
    if interacted_slopes:
        for col in running_terms.columns:
            pieces.append((running_terms[col] * sub["eligible_variant"]).rename(f"{col}_x_eligible"))
    pieces.extend(
        [
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float),
        ]
    )
    x = pd.concat(pieces, axis=1)
    beta, cov = cluster_ols(sub[outcome].to_numpy(float), x.to_numpy(float), sub["mergeid"].to_numpy())
    se = float(np.sqrt(max(cov[1, 1], 0.0)))
    return {"n": len(sub), "coef": float(beta[1]), "se": se, "t": float(beta[1] / se) if se > 0 else np.nan}


def event_study(df: pd.DataFrame, outcome: str, control_spec: str) -> tuple[list[dict[str, float | str]], dict[str, float]]:
    sub = df[
        df["months_to_eligibility_variant"].between(-36, 48)
    ][[outcome, "months_bin", "mergeid", "wave", "age_floor", "age_months", "cohort"]].dropna().copy()
    if len(sub) < 100 or sub["months_bin"].nunique() < 3:
        return [], {"pretrend_wald": np.nan, "pretrend_df": 0, "pretrend_p": np.nan, "n": len(sub)}
    event_dummies = pd.get_dummies(sub["months_bin"].astype(str), prefix="event", dtype=float)
    event_cols = [f"event_{label}" for label in EVENT_BINS if f"event_{label}" in event_dummies.columns]
    x = pd.concat(
        [
            pd.Series(1.0, index=sub.index, name="const"),
            event_dummies[event_cols],
            design_controls(sub, control_spec),
        ],
        axis=1,
    )
    beta, cov = cluster_ols(sub[outcome].to_numpy(float), x.to_numpy(float), sub["mergeid"].to_numpy())
    x_cols = list(x.columns)
    rows = []
    for event_col in event_cols:
        idx = x_cols.index(event_col)
        se = float(np.sqrt(max(cov[idx, idx], 0.0)))
        rows.append(
            {
                "outcome": outcome,
                "control_spec": control_spec,
                "event_bin": event_col.removeprefix("event_"),
                "n": int(len(sub)),
                "coef": float(beta[idx]),
                "se": se,
                "t": float(beta[idx] / se) if se > 0 else np.nan,
            }
        )
    pre_cols = [f"event_{label}" for label in PRE_BINS if f"event_{label}" in event_cols]
    if len(pre_cols) == 2:
        idx = [x_cols.index(col) for col in pre_cols]
        b = beta[idx]
        v = cov[np.ix_(idx, idx)]
        wald = float(b.T @ np.linalg.pinv(v) @ b)
        pretest = {"pretrend_wald": wald, "pretrend_df": 2, "pretrend_p": chi2_sf_2df(wald), "n": int(len(sub))}
    else:
        pretest = {"pretrend_wald": np.nan, "pretrend_df": len(pre_cols), "pretrend_p": np.nan, "n": int(len(sub))}
    return rows, pretest


def prepare_variants(panel: pd.DataFrame) -> dict[str, pd.DataFrame]:
    spain = panel[panel["country"].eq(15)].copy()
    spain["legal_age_current"] = spain["legal_age_months"]
    spain["legal_age_ordinary_only"] = spain_ordinary_age_months(spain["int_year"])

    complete = spain[spain["years_worked_pre"].notna()].copy()

    threshold = spain_long_career_threshold_years(spain["int_year"])
    distance = spain["years_worked_pre"] - threshold
    unambiguous = spain[spain["years_worked_pre"].notna() & distance.abs().gt(1.0)].copy()

    return {
        "current_long_career_proxy": spain,
        "ordinary_age_only": spain,
        "complete_jobepisodes_only": complete,
        "exclude_within_1yr_threshold": unambiguous,
    }


def placebo_thresholds(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    base = df.copy()
    placebo = {}
    early = base[base["months_to_eligibility"].between(1, 72)].copy()
    early["legal_age_placebo_24m_before"] = early["legal_age_current"] - 24
    placebo["placebo_24m_before_true_eligibility"] = early

    late = base[base["months_to_eligibility"].between(-72, -1)].copy()
    late["legal_age_placebo_24m_after"] = late["legal_age_current"] + 24
    placebo["placebo_24m_after_true_eligibility"] = late
    return placebo


def main() -> None:
    panel = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    variants = prepare_variants(panel)
    rf_rows = []
    es_rows = []
    pre_rows = []
    effect_rows = []
    placebo_rows = []
    local_rows = []

    for variant, df in variants.items():
        legal_col = "legal_age_ordinary_only" if variant == "ordinary_age_only" else "legal_age_current"
        df = add_event_bins(df, legal_col)
        eurod_sd = float(df["eurod"].std(skipna=True))
        for control_spec in ["age_floor_fe", "age_month_fe", "age_poly3", "cohort_age_trend"]:
            for outcome in OUTCOMES:
                rf = reduced_form(df, outcome, control_spec)
                rf.update({"variant": variant, "control_spec": control_spec, "outcome": outcome})
                rf_rows.append(rf)
                if outcome == "eurod" and np.isfinite(rf["coef"]) and eurod_sd > 0:
                    effect_rows.append(
                        {
                            "variant": variant,
                            "control_spec": control_spec,
                            "outcome": outcome,
                            "coef": rf["coef"],
                            "sd_outcome": eurod_sd,
                            "coef_in_sd": rf["coef"] / eurod_sd,
                        }
                    )
            for outcome in ["retired", "eurod", "adl"]:
                rows, pretest = event_study(df, outcome, control_spec)
                for row in rows:
                    row["variant"] = variant
                    es_rows.append(row)
                pretest.update({"variant": variant, "control_spec": control_spec, "outcome": outcome})
                pre_rows.append(pretest)

        if variant == "current_long_career_proxy":
            for outcome in ["retired", "eurod", "adl"]:
                for bandwidth in [12, 18, 24]:
                    for degree in [1, 2]:
                        for interacted in [False, True]:
                            lp = local_polynomial_threshold(df, outcome, bandwidth, degree, interacted)
                            lp.update(
                                {
                                    "variant": variant,
                                    "outcome": outcome,
                                    "bandwidth_months": bandwidth,
                                    "degree": degree,
                                    "interacted_slopes": interacted,
                                }
                            )
                            local_rows.append(lp)

        if variant == "current_long_career_proxy":
            for placebo_name, placebo_df in placebo_thresholds(df).items():
                legal_col = (
                    "legal_age_placebo_24m_before"
                    if "before" in placebo_name
                    else "legal_age_placebo_24m_after"
                )
                placebo_df = add_event_bins(placebo_df, legal_col)
                for control_spec in ["age_floor_fe", "age_month_fe", "cohort_age_trend"]:
                    for outcome in ["retired", "eurod", "adl"]:
                        rf = reduced_form(placebo_df, outcome, control_spec)
                        rf.update({"placebo": placebo_name, "control_spec": control_spec, "outcome": outcome})
                        placebo_rows.append(rf)

    rf = pd.DataFrame(rf_rows)[["variant", "control_spec", "outcome", "n", "coef", "se", "t"]]
    es = pd.DataFrame(es_rows)[["variant", "control_spec", "outcome", "event_bin", "n", "coef", "se", "t"]]
    pre = pd.DataFrame(pre_rows)[["variant", "control_spec", "outcome", "n", "pretrend_wald", "pretrend_df", "pretrend_p"]]
    effects = pd.DataFrame(effect_rows)[["variant", "control_spec", "outcome", "coef", "sd_outcome", "coef_in_sd"]]
    placebo = pd.DataFrame(placebo_rows)[["placebo", "control_spec", "outcome", "n", "coef", "se", "t"]]
    local = pd.DataFrame(local_rows)[
        ["variant", "outcome", "bandwidth_months", "degree", "interacted_slopes", "n", "coef", "se", "t"]
    ]

    rf.to_csv(OUT / "spain_robustness_reduced_form.csv", index=False, encoding="utf-8")
    es.to_csv(OUT / "spain_robustness_event_study.csv", index=False, encoding="utf-8")
    pre.to_csv(OUT / "spain_pretrend_tests.csv", index=False, encoding="utf-8")
    effects.to_csv(OUT / "spain_effect_sizes.csv", index=False, encoding="utf-8")
    placebo.to_csv(OUT / "spain_placebo_thresholds.csv", index=False, encoding="utf-8")
    local.to_csv(OUT / "spain_local_polynomial_threshold.csv", index=False, encoding="utf-8")

    print("Wrote", OUT / "spain_robustness_reduced_form.csv")
    print("Wrote", OUT / "spain_robustness_event_study.csv")
    print("Wrote", OUT / "spain_pretrend_tests.csv")
    print("Wrote", OUT / "spain_effect_sizes.csv")
    print("Wrote", OUT / "spain_placebo_thresholds.csv")
    print("Wrote", OUT / "spain_local_polynomial_threshold.csv")
    print()
    focus = rf[(rf["outcome"].isin(["retired", "eurod", "adl"])) & (rf["control_spec"].eq("age_floor_fe"))]
    print(focus.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print()
    print(pre[(pre["outcome"].isin(["retired", "eurod", "adl"])) & (pre["control_spec"].eq("age_floor_fe"))].to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print()
    print(effects.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print()
    print(placebo.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print()
    print(local.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
