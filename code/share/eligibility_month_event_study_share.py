from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
COUNTRIES = [(12, "Germany"), (15, "Spain"), (17, "France")]
OUTCOMES = ["retired", "employed", "paid_work_last4w", "sphus", "adl", "iadl", "eurod", "casp", "loneliness"]
BIN_LABELS = ["[-48,-37]", "[-36,-25]", "[-24,-13]", "[-12,-7]", "[-6,-1]", "0", "[1,6]", "[7,12]", "[13,24]", "[25,36]"]
REFERENCE_BIN = "[-12,-7]"


def cluster_fe_regression(df: pd.DataFrame, outcome: str) -> list[dict[str, float | int | str]]:
    sub = df[[outcome, "months_bin", "mergeid", "wave", "age_floor", "cohort"]].dropna().copy()
    if len(sub) < 100 or sub["months_bin"].nunique() < 3:
        return []

    bin_dummies = pd.get_dummies(sub["months_bin"].astype(str), prefix="event", dtype=float)
    event_cols = [f"event_{label}" for label in BIN_LABELS if label != REFERENCE_BIN and f"event_{label}" in bin_dummies]
    x = pd.concat(
        [
            pd.Series(1.0, index=sub.index, name="const"),
            bin_dummies[event_cols],
            pd.get_dummies(sub["age_floor"].astype("Int64").astype(str), prefix="age", drop_first=True, dtype=float),
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float),
        ],
        axis=1,
    )
    x_mat = x.to_numpy(dtype=float)
    y_vec = sub[outcome].to_numpy(dtype=float)
    beta = np.linalg.lstsq(x_mat, y_vec, rcond=None)[0]
    resid = y_vec - x_mat @ beta
    bread = np.linalg.pinv(x_mat.T @ x_mat)
    meat = np.zeros((x_mat.shape[1], x_mat.shape[1]))
    positions = pd.Series(np.arange(len(sub)), index=sub.index)
    for _, idx in sub.groupby("mergeid").groups.items():
        pos = positions.loc[idx].to_numpy()
        score = x_mat[pos, :].T @ resid[pos]
        meat += np.outer(score, score)
    cov = bread @ meat @ bread

    rows = []
    x_cols = list(x.columns)
    for event_col in event_cols:
        i = x_cols.index(event_col)
        se = float(np.sqrt(max(cov[i, i], 0.0)))
        event_bin = event_col.removeprefix("event_")
        rows.append(
            {
                "outcome": outcome,
                "event_bin": event_bin,
                "reference_bin": REFERENCE_BIN,
                "coef": float(beta[i]),
                "se_cluster_person": se,
                "t_stat": float(beta[i] / se) if se > 0 else np.nan,
                "n": int(len(sub)),
            }
        )
    return rows


def main() -> None:
    panel = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    panel = panel[panel["months_to_eligibility"].between(-36, 48)].copy()
    panel["months_from_eligibility"] = -panel["months_to_eligibility"]
    panel["months_bin"] = pd.cut(
        panel["months_from_eligibility"],
        bins=[-49, -37, -25, -13, -7, -1, 0, 6, 12, 24, 36],
        labels=BIN_LABELS,
    )

    rows = []
    for country_code, country_name in COUNTRIES:
        cdf = panel[panel["country"].eq(country_code)].copy()
        for outcome in OUTCOMES:
            if outcome not in cdf.columns:
                continue
            for row in cluster_fe_regression(cdf, outcome):
                row["country"] = country_name
                rows.append(row)

    results = pd.DataFrame(rows)[
        ["country", "outcome", "event_bin", "reference_bin", "n", "coef", "se_cluster_person", "t_stat"]
    ]
    out_path = OUT / "eligibility_month_event_study_results.csv"
    results.to_csv(out_path, index=False, encoding="utf-8")
    print("Wrote", out_path)
    print(results.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
