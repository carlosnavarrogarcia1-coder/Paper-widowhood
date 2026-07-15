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

# Exposure bins in years of statutory delay relative to the pre-reform baseline.
# 0 is the reference category.
BIN_ORDER = [
    "0",
    "(0,0.25]",
    "(0.25,0.5]",
    "(0.5,0.75]",
    "(0.75,1.0]",
    "(1.0,1.5]",
    "(1.5,2.5]",
]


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
    out["reform_delay_years"] = (out["legal_age_months"] - base) / 12.0
    out["reform_delay_years"] = out["reform_delay_years"].clip(lower=0)
    bins = [-1e-9, 1e-9, 0.25, 0.5, 0.75, 1.0, 1.5, 2.5]
    out["delay_bin"] = pd.cut(
        out["reform_delay_years"],
        bins=bins,
        labels=BIN_ORDER,
        include_lowest=True,
        right=True,
    )
    return out


def design_controls(sub: pd.DataFrame, spec: str) -> pd.DataFrame:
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
    pieces.append(pd.get_dummies(sub["country"].astype(str), prefix="country", drop_first=True, dtype=float))
    return pd.concat(pieces, axis=1)


def fit_bins(sub: pd.DataFrame, outcome: str, spec: str) -> list[dict[str, float]]:
    sub = sub[[outcome, "delay_bin", "mergeid", "wave", "age_floor", "age_months", "cohort", "country"]].dropna().copy()
    if len(sub) < 100:
        return []
    dummies = pd.get_dummies(sub["delay_bin"].astype(str), prefix="bin", dtype=float)
    ref = "bin_0"
    keep_cols = [c for c in dummies.columns if c != ref and c.replace("bin_", "") in BIN_ORDER]
    x = pd.concat(
        [
            pd.Series(1.0, index=sub.index, name="const"),
            dummies[keep_cols],
            design_controls(sub, spec),
        ],
        axis=1,
    )
    beta, cov = cluster_ols(sub[outcome].to_numpy(dtype=float), x.to_numpy(dtype=float), sub["mergeid"].to_numpy())
    x_cols = list(x.columns)
    rows = []
    for col in keep_cols:
        idx = x_cols.index(col)
        se = float(np.sqrt(max(cov[idx, idx], 0.0)))
        rows.append(
            {
                "outcome": outcome,
                "control_spec": spec,
                "delay_bin": col.removeprefix("bin_"),
                "reference_bin": "0",
                "n": int(len(sub)),
                "coef": float(beta[idx]),
                "se": se,
                "t": float(beta[idx] / se) if se > 0 else np.nan,
            }
        )
    return rows


def main() -> None:
    panel = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    panel = panel[panel["country"].isin([12, 15, 17])].copy()
    panel = add_reform_exposure(panel)

    rows = []
    for spec in CONTROL_SPECS:
        for outcome in OUTCOMES:
            rows.extend(fit_bins(panel, outcome, spec))

    out = pd.DataFrame(rows)
    out_path = OUT / "did_gradual_reform_exposure_bins.csv"
    out.to_csv(out_path, index=False, encoding="utf-8")
    print("Wrote", out_path)
    print(out.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
