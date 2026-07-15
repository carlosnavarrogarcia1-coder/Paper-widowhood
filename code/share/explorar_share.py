from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
EXPLORATION = OUT / "exploracion"
EXPLORATION.mkdir(exist_ok=True)

CHILD_WAVE_INDEX = {"w4": 0, "w6": 1, "w8": 2, "w9": 3}
MAIN_OUTCOME_WAVES = ["w6", "w8", "w9"]
COMPARABLE_INTERVALS = ["w6_to_w8", "w8_to_w9"]
PROXIMITY_LABELS = {
    1: "same_household",
    2: "same_building",
    3: "less_1km",
    4: "1_5km",
    5: "5_25km",
    6: "25_100km",
    7: "100_500km",
    8: "more_500km",
    9: "more_500km_abroad",
}


def write_csv(df: pd.DataFrame, name: str) -> None:
    path = EXPLORATION / name
    df.to_csv(path, index=False, encoding="utf-8")
    print(f"Wrote {path}")


def sample_by_wave(df: pd.DataFrame) -> pd.DataFrame:
    table = (
        df.groupby("wave", dropna=False)
        .agg(
            rows=("mergeid", "size"),
            persons=("mergeid", "nunique"),
            has_children_rate=("has_children", "mean"),
            close_child_rate=("has_child_close_25km", "mean"),
            formal_home_care_rate=("formal_home_care", "mean"),
            nursing_home_rate=("nursing_home_12m", "mean"),
            any_formal_care_rate=("any_formal_care", "mean"),
            adl_mean=("adl", "mean"),
            iadl_mean=("iadl", "mean"),
            eurod_mean=("eurod", "mean"),
        )
        .reset_index()
    )
    return table


def proximity_distribution(df: pd.DataFrame) -> pd.DataFrame:
    sub = df.loc[df["wave"].isin(CHILD_WAVE_INDEX), ["wave", "min_child_proximity"]].copy()
    sub["proximity_label"] = sub["min_child_proximity"].map(PROXIMITY_LABELS)
    counts = (
        sub.dropna(subset=["min_child_proximity"])
        .groupby(["wave", "min_child_proximity", "proximity_label"], dropna=False)
        .size()
        .rename("n")
        .reset_index()
    )
    totals = counts.groupby("wave")["n"].transform("sum")
    counts["share"] = counts["n"] / totals
    return counts


def event_counts(df: pd.DataFrame) -> pd.DataFrame:
    events = df.loc[df["loss_close_child_event"].eq(1)].copy()
    table = (
        events.groupby(["wave", "country", "welfare_regime"], dropna=False)
        .agg(events=("mergeid", "nunique"))
        .reset_index()
        .sort_values(["wave", "events"], ascending=[True, False])
    )
    return table


def interval_changes(df: pd.DataFrame) -> pd.DataFrame:
    child = df.loc[df["wave"].isin(CHILD_WAVE_INDEX)].copy()
    child["child_wave_index"] = child["wave"].map(CHILD_WAVE_INDEX)
    child = child.sort_values(["mergeid", "child_wave_index"])

    cols_to_lag = [
        "wave",
        "min_child_proximity",
        "has_child_close_25km",
        "formal_home_care",
        "any_formal_care",
        "adl",
        "iadl",
        "eurod",
        "hhsize",
        "partnerinhh",
    ]
    for col in cols_to_lag:
        child[f"prev_{col}"] = child.groupby("mergeid")[col].shift(1)

    child["interval"] = child["prev_wave"].astype(str) + "_to_" + child["wave"].astype(str)
    child["prev_has_child_same_household"] = child["prev_min_child_proximity"].eq(1)
    child["has_child_same_household"] = child["min_child_proximity"].eq(1)
    child["prev_has_child_close_5km"] = child["prev_min_child_proximity"].le(4)
    child["has_child_close_5km"] = child["min_child_proximity"].le(4)
    child["prev_nearest_child_100km_plus"] = child["prev_min_child_proximity"].ge(7)
    child["nearest_child_100km_plus"] = child["min_child_proximity"].ge(7)

    child["lost_same_household_child"] = (
        child["prev_has_child_same_household"].eq(True) & child["has_child_same_household"].eq(False)
    )
    child["lost_close_5km_child"] = (
        child["prev_has_child_close_5km"].eq(True) & child["has_child_close_5km"].eq(False)
    )
    child["lost_close_child"] = (
        child["prev_has_child_close_25km"].eq(1) & child["has_child_close_25km"].eq(0)
    )
    child["moved_to_100km_plus_nearest"] = (
        child["prev_nearest_child_100km_plus"].eq(False) & child["nearest_child_100km_plus"].eq(True)
    )
    child["kept_close_child"] = (
        child["prev_has_child_close_25km"].eq(1) & child["has_child_close_25km"].eq(1)
    )
    child["gained_close_child"] = (
        child["prev_has_child_close_25km"].eq(0) & child["has_child_close_25km"].eq(1)
    )
    child["no_close_child_both"] = (
        child["prev_has_child_close_25km"].eq(0) & child["has_child_close_25km"].eq(0)
    )

    for outcome in ["formal_home_care", "any_formal_care", "adl", "iadl", "eurod"]:
        child[f"d_{outcome}"] = child[outcome] - child[f"prev_{outcome}"]

    comparable = child.loc[child["interval"].isin(COMPARABLE_INTERVALS)].copy()
    comparable["transition_group"] = np.select(
        [
            comparable["lost_close_child"],
            comparable["kept_close_child"],
            comparable["gained_close_child"],
            comparable["no_close_child_both"],
        ],
        ["lost_close_child", "kept_close_child", "gained_close_child", "no_close_child_both"],
        default="missing_transition",
    )

    summary = (
        comparable.groupby(["interval", "transition_group"], dropna=False)
        .agg(
            rows=("mergeid", "size"),
            persons=("mergeid", "nunique"),
            d_formal_home_care=("d_formal_home_care", "mean"),
            d_any_formal_care=("d_any_formal_care", "mean"),
            d_adl=("d_adl", "mean"),
            d_iadl=("d_iadl", "mean"),
            d_eurod=("d_eurod", "mean"),
            prev_formal_home_care=("prev_formal_home_care", "mean"),
            formal_home_care=("formal_home_care", "mean"),
        )
        .reset_index()
    )
    return summary


def alternative_treatment_changes(df: pd.DataFrame) -> pd.DataFrame:
    child = df.loc[df["wave"].isin(CHILD_WAVE_INDEX)].copy()
    child["child_wave_index"] = child["wave"].map(CHILD_WAVE_INDEX)
    child = child.sort_values(["mergeid", "child_wave_index"])

    cols = [
        "wave",
        "min_child_proximity",
        "has_child_close_25km",
        "formal_home_care",
        "any_formal_care",
        "adl",
        "iadl",
        "eurod",
    ]
    for col in cols:
        child[f"prev_{col}"] = child.groupby("mergeid")[col].shift(1)

    child["interval"] = child["prev_wave"].astype(str) + "_to_" + child["wave"].astype(str)
    child = child.loc[child["interval"].isin(COMPARABLE_INTERVALS)].copy()

    child["prev_same_household"] = child["prev_min_child_proximity"].eq(1)
    child["same_household"] = child["min_child_proximity"].eq(1)
    child["prev_close_5km"] = child["prev_min_child_proximity"].le(4)
    child["close_5km"] = child["min_child_proximity"].le(4)
    child["prev_close_25km"] = child["prev_min_child_proximity"].le(5)
    child["close_25km"] = child["min_child_proximity"].le(5)
    child["prev_within_100km"] = child["prev_min_child_proximity"].le(6)
    child["within_100km"] = child["min_child_proximity"].le(6)
    child["nearest_100km_plus"] = child["min_child_proximity"].ge(7)

    definitions = {
        "lost_same_household": child["prev_same_household"].eq(True) & child["same_household"].eq(False),
        "lost_close_5km": child["prev_close_5km"].eq(True) & child["close_5km"].eq(False),
        "lost_close_25km": child["prev_close_25km"].eq(True) & child["close_25km"].eq(False),
        "nearest_moves_100km_plus": child["prev_within_100km"].eq(True) & child["nearest_100km_plus"].eq(True),
    }
    risk_sets = {
        "lost_same_household": child["prev_same_household"].eq(True),
        "lost_close_5km": child["prev_close_5km"].eq(True),
        "lost_close_25km": child["prev_close_25km"].eq(True),
        "nearest_moves_100km_plus": child["prev_within_100km"].eq(True),
    }

    for outcome in ["formal_home_care", "any_formal_care", "adl", "iadl", "eurod"]:
        child[f"d_{outcome}"] = child[outcome] - child[f"prev_{outcome}"]

    rows = []
    for treatment, indicator in definitions.items():
        sample = child.loc[
            risk_sets[treatment]
            & child["prev_formal_home_care"].notna()
            & child["formal_home_care"].notna()
        ].copy()
        sample["treated"] = indicator.loc[sample.index]
        for interval, interval_df in sample.groupby("interval"):
            for treated, group in interval_df.groupby("treated"):
                rows.append(
                    {
                        "treatment": treatment,
                        "interval": interval,
                        "group": "treated" if treated else "risk_control",
                        "rows": len(group),
                        "d_formal_home_care": group["d_formal_home_care"].mean(),
                        "d_any_formal_care": group["d_any_formal_care"].mean(),
                        "d_adl": group["d_adl"].mean(),
                        "d_iadl": group["d_iadl"].mean(),
                        "d_eurod": group["d_eurod"].mean(),
                        "prev_formal_home_care": group["prev_formal_home_care"].mean(),
                        "formal_home_care": group["formal_home_care"].mean(),
                    }
                )

    out = pd.DataFrame(rows)
    treated = out.loc[out["group"].eq("treated")].copy()
    control = out.loc[out["group"].eq("risk_control")].copy()
    diff = treated.merge(
        control,
        on=["treatment", "interval"],
        suffixes=("_treated", "_control"),
        how="left",
    )
    for column in ["d_formal_home_care", "d_any_formal_care", "d_adl", "d_iadl", "d_eurod"]:
        diff[f"diff_{column}"] = diff[f"{column}_treated"] - diff[f"{column}_control"]
    diff["group"] = "treated_minus_risk_control"
    compact_cols = [
        "treatment",
        "interval",
        "group",
        "rows_treated",
        "rows_control",
        "diff_d_formal_home_care",
        "diff_d_any_formal_care",
        "diff_d_adl",
        "diff_d_iadl",
        "diff_d_eurod",
    ]
    return pd.concat([out, diff[compact_cols]], ignore_index=True, sort=False)


def same_household_by_regime(df: pd.DataFrame) -> pd.DataFrame:
    child = df.loc[df["wave"].isin(CHILD_WAVE_INDEX)].copy()
    child["child_wave_index"] = child["wave"].map(CHILD_WAVE_INDEX)
    child = child.sort_values(["mergeid", "child_wave_index"])

    cols = [
        "wave",
        "min_child_proximity",
        "formal_home_care",
        "any_formal_care",
        "adl",
        "iadl",
        "eurod",
    ]
    for col in cols:
        child[f"prev_{col}"] = child.groupby("mergeid")[col].shift(1)

    child["interval"] = child["prev_wave"].astype(str) + "_to_" + child["wave"].astype(str)
    child = child.loc[
        child["interval"].isin(COMPARABLE_INTERVALS)
        & child["prev_min_child_proximity"].eq(1)
        & child["min_child_proximity"].notna()
        & child["prev_formal_home_care"].notna()
        & child["formal_home_care"].notna()
    ].copy()
    child["lost_same_household"] = child["min_child_proximity"].ne(1)
    for outcome in ["formal_home_care", "any_formal_care", "adl", "iadl", "eurod"]:
        child[f"d_{outcome}"] = child[outcome] - child[f"prev_{outcome}"]

    summary = (
        child.groupby(["welfare_regime", "interval", "lost_same_household"], dropna=False)
        .agg(
            rows=("mergeid", "size"),
            d_formal_home_care=("d_formal_home_care", "mean"),
            d_any_formal_care=("d_any_formal_care", "mean"),
            d_adl=("d_adl", "mean"),
            d_iadl=("d_iadl", "mean"),
            d_eurod=("d_eurod", "mean"),
            prev_formal_home_care=("prev_formal_home_care", "mean"),
        )
        .reset_index()
    )
    summary["group"] = np.where(summary["lost_same_household"], "lost_same_household", "kept_same_household")

    treated = summary.loc[summary["lost_same_household"]].copy()
    control = summary.loc[~summary["lost_same_household"]].copy()
    diff = treated.merge(
        control,
        on=["welfare_regime", "interval"],
        suffixes=("_treated", "_control"),
        how="inner",
    )
    for column in ["d_formal_home_care", "d_any_formal_care", "d_adl", "d_iadl", "d_eurod"]:
        diff[f"diff_{column}"] = diff[f"{column}_treated"] - diff[f"{column}_control"]
    diff["group"] = "treated_minus_control"
    compact = diff[
        [
            "welfare_regime",
            "interval",
            "group",
            "rows_treated",
            "rows_control",
            "diff_d_formal_home_care",
            "diff_d_any_formal_care",
            "diff_d_adl",
            "diff_d_iadl",
            "diff_d_eurod",
        ]
    ]
    return pd.concat([summary, compact], ignore_index=True, sort=False)


def interval_balance(df: pd.DataFrame) -> pd.DataFrame:
    child = df.loc[df["wave"].isin(CHILD_WAVE_INDEX)].copy()
    child["child_wave_index"] = child["wave"].map(CHILD_WAVE_INDEX)
    child = child.sort_values(["mergeid", "child_wave_index"])

    baseline_cols = [
        "wave",
        "has_child_close_25km",
        "formal_home_care",
        "any_formal_care",
        "adl",
        "iadl",
        "eurod",
        "age_int",
        "hhsize",
        "partnerinhh",
        "n_children",
    ]
    for col in baseline_cols:
        child[f"prev_{col}"] = child.groupby("mergeid")[col].shift(1)

    child["interval"] = child["prev_wave"].astype(str) + "_to_" + child["wave"].astype(str)
    child = child.loc[
        child["interval"].isin(["w6_to_w8", "w8_to_w9"])
        & child["prev_has_child_close_25km"].eq(1)
        & child["has_child_close_25km"].notna()
    ].copy()
    child["transition_group"] = np.where(child["has_child_close_25km"].eq(0), "lost_close_child", "kept_close_child")

    table = (
        child.groupby(["interval", "transition_group"], dropna=False)
        .agg(
            rows=("mergeid", "size"),
            prev_formal_home_care=("prev_formal_home_care", "mean"),
            prev_any_formal_care=("prev_any_formal_care", "mean"),
            prev_adl=("prev_adl", "mean"),
            prev_iadl=("prev_iadl", "mean"),
            prev_eurod=("prev_eurod", "mean"),
            prev_age=("prev_age_int", "mean"),
            prev_hhsize=("prev_hhsize", "mean"),
            prev_partnerinhh=("prev_partnerinhh", "mean"),
            prev_n_children=("prev_n_children", "mean"),
        )
        .reset_index()
    )
    return table


def residualize_two_way(values: pd.DataFrame, person: pd.Series, wave: pd.Series, max_iter: int = 100) -> pd.DataFrame:
    resid = values.astype(float).copy()
    resid = resid - resid.mean(axis=0)
    for _ in range(max_iter):
        old = resid.to_numpy().copy()
        resid = resid - resid.groupby(person).transform("mean")
        resid = resid - resid.groupby(wave).transform("mean")
        if np.nanmax(np.abs(resid.to_numpy() - old)) < 1e-10:
            break
    return resid


def robust_se(x: np.ndarray, residuals: np.ndarray) -> np.ndarray:
    xtx_inv = np.linalg.inv(x.T @ x)
    n, k = x.shape
    meat = x.T @ ((residuals[:, None] ** 2) * x)
    correction = n / (n - k) if n > k else 1.0
    return np.sqrt(np.diag(correction * xtx_inv @ meat @ xtx_inv))


def twfe_loss_close_child(df: pd.DataFrame, outcome: str, require_pre_outcome: bool = True) -> pd.DataFrame:
    sub = df.loc[
        df["wave"].isin(MAIN_OUTCOME_WAVES)
        & df["has_children"].eq(1)
        & df[outcome].notna()
        & df["has_child_close_25km"].notna()
    ].copy()
    if require_pre_outcome:
        sub = sub.loc[
            sub["first_loss_close_child_wave_order"].isna()
            | sub["first_loss_close_child_wave_order"].isin([8, 9])
        ].copy()
    sub["post_first_loss_close_child"] = (
        sub["ever_loss_close_child"].eq(1)
        & (sub["wave_order"] >= sub["first_loss_close_child_wave_order"])
    ).astype(float)

    controls = ["age_int", "hhsize", "partnerinhh", "adl", "iadl"]
    keep_controls = [c for c in controls if c in sub.columns and sub[c].notna().mean() > 0.5]
    reg_cols = ["post_first_loss_close_child"] + keep_controls
    reg = sub[["mergeid", "wave", outcome] + reg_cols].dropna().copy()

    y = residualize_two_way(reg[[outcome]], reg["mergeid"], reg["wave"])[outcome].to_numpy()
    x_resid = residualize_two_way(reg[reg_cols], reg["mergeid"], reg["wave"])
    x = x_resid.to_numpy()
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    residuals = y - x @ beta
    se = robust_se(x, residuals)

    return pd.DataFrame(
        {
            "outcome": outcome,
            "sample": "events_w8_w9_or_never" if require_pre_outcome else "all_events_or_never",
            "term": reg_cols,
            "coef": beta,
            "robust_se": se,
            "n_obs": len(reg),
            "n_persons": reg["mergeid"].nunique(),
        }
    )


def main() -> None:
    df = pd.read_parquet(OUT / "share_panel_analitico.parquet")

    write_csv(sample_by_wave(df), "sample_by_wave.csv")
    write_csv(proximity_distribution(df), "proximity_distribution.csv")
    write_csv(event_counts(df), "event_counts_by_country_regime.csv")
    write_csv(interval_changes(df), "interval_change_summary.csv")
    write_csv(alternative_treatment_changes(df), "alternative_treatment_change_summary.csv")
    write_csv(same_household_by_regime(df), "lost_same_household_by_regime.csv")
    write_csv(interval_balance(df), "interval_balance_prev_close_child.csv")

    twfe = pd.concat(
        [
            twfe_loss_close_child(df, "formal_home_care", require_pre_outcome=True),
            twfe_loss_close_child(df, "any_formal_care", require_pre_outcome=True),
            twfe_loss_close_child(df, "formal_home_care", require_pre_outcome=False),
            twfe_loss_close_child(df, "any_formal_care", require_pre_outcome=False),
        ],
        ignore_index=True,
    )
    write_csv(twfe, "twfe_loss_close_child.csv")
    print()
    print(twfe.to_string(index=False))


if __name__ == "__main__":
    main()
