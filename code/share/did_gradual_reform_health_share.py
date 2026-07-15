from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"

BASELINE_AGE_MONTHS = {
    12: 65 * 12,  # Germany
    15: 65 * 12,  # Spain
    17: 60 * 12,  # France
}

CONTROL_SPECS = ["age_floor_fe", "age_month_fe", "cohort_age_trend"]
OUTCOMES = ["retired", "eurod", "adl", "iadl", "sphus", "casp", "loneliness"]


def cluster_ols(y: np.ndarray, x: np.ndarray, clusters: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    resid = y - x @ beta
    bread = np.linalg.pinv(x.T @ x)
    meat = np.zeros((x.shape[1], x.shape[1]))
    positions = np.arange(len(clusters))
    for g in pd.unique(clusters):
        idx = positions[clusters == g]
        score = x[idx, :].T @ resid[idx]
        meat += np.outer(score, score)
    cov = bread @ meat @ bread
    return beta, cov


def add_reform_exposure(panel: pd.DataFrame) -> pd.DataFrame:
    out = panel.copy()
    base = out["country"].map(BASELINE_AGE_MONTHS).astype(float)
    out["reform_delay_months"] = out["legal_age_months"] - base
    out["reform_delay_years"] = out["reform_delay_months"] / 12.0
    return out


def design_controls(sub: pd.DataFrame, spec: str, pooled: bool = True) -> pd.DataFrame:
    if spec == "age_floor_fe":
        pieces = [
            pd.get_dummies(sub["age_floor"].astype("Int64").astype(str), prefix="age", drop_first=True, dtype=float),
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float),
        ]
    elif spec == "age_month_fe":
        pieces = [
            pd.get_dummies(
                sub["age_months"].round().astype("Int64").astype(str),
                prefix="age_month",
                drop_first=True,
                dtype=float,
            ),
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float),
        ]
    elif spec == "cohort_age_trend":
        age = (sub["age_months"] - sub["age_months"].mean()) / 12.0
        cohort = pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float)
        trend = cohort.multiply(age, axis=0).rename(columns=lambda c: f"{c}_x_age")
        pieces = [
            pd.get_dummies(sub["age_floor"].astype("Int64").astype(str), prefix="age", drop_first=True, dtype=float),
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            cohort,
            trend,
        ]
    else:
        raise ValueError(spec)

    if pooled:
        pieces.append(pd.get_dummies(sub["country"].astype(str), prefix="country", drop_first=True, dtype=float))
    return pd.concat(pieces, axis=1)


def fit_model(sub: pd.DataFrame, outcome: str, spec: str, pooled: bool = True) -> dict[str, float]:
    cols = [outcome, "reform_delay_years", "mergeid", "wave", "age_floor", "age_months", "cohort", "country"]
    sub = sub[cols].dropna().copy()
    if len(sub) < 100:
        return {"n": len(sub), "coef": np.nan, "se": np.nan, "t": np.nan}
    controls = design_controls(sub, spec, pooled=pooled)
    x = pd.concat(
        [
            pd.Series(1.0, index=sub.index, name="const"),
            sub["reform_delay_years"].rename("reform_delay_years"),
            controls,
        ],
        axis=1,
    )
    beta, cov = cluster_ols(sub[outcome].to_numpy(dtype=float), x.to_numpy(dtype=float), sub["mergeid"].to_numpy())
    se = float(np.sqrt(max(cov[1, 1], 0.0)))
    return {
        "n": int(len(sub)),
        "coef": float(beta[1]),
        "se": se,
        "t": float(beta[1] / se) if se > 0 else np.nan,
    }


def main() -> None:
    panel = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    panel = panel[panel["country"].isin([12, 15, 17])].copy()
    panel = add_reform_exposure(panel)

    pooled_rows = []

    for spec in CONTROL_SPECS:
        for outcome in OUTCOMES:
            pooled = fit_model(panel, outcome, spec, pooled=True)
            pooled_rows.append(
                {
                    "spec": spec,
                    "outcome": outcome,
                    "scope": "pooled",
                    **pooled,
                }
            )

    pooled_df = pd.DataFrame(pooled_rows)

    pooled_path = OUT / "did_gradual_reform_health_pooled.csv"
    pooled_df.to_csv(pooled_path, index=False, encoding="utf-8")

    print("Wrote", pooled_path)
    print()
    print(pooled_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
