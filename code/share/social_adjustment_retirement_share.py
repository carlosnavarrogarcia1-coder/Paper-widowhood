from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from retirement_first_stage_share import add_eligibility


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"

CONTROL_SPECS = ["age_floor_fe", "age_month_fe", "cohort_age_trend"]
OUTCOMES = [
    "formal_home_care",
    "any_formal_care",
    "has_weekly_child_contact",
    "best_child_contact",
    "loneliness",
    "n_children_close_25km",
]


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
        trend = cohort.multiply(age, axis=0)
        trend = trend.rename(columns={c: f"{c}_x_age" for c in trend.columns})
        pieces = [
            pd.get_dummies(sub["age_floor"].astype("Int64").astype(str), prefix="age", drop_first=True, dtype=float),
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            cohort,
            trend,
        ]
    else:
        raise ValueError(spec)
    return pd.concat(pieces, axis=1)


def cluster_ols(y: np.ndarray, x: np.ndarray, clusters: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    resid = y - x @ beta
    bread = np.linalg.pinv(x.T @ x)
    meat = np.zeros((x.shape[1], x.shape[1]))
    pos = np.arange(len(clusters))
    for g in pd.unique(clusters):
        idx = pos[clusters == g]
        score = x[idx, :].T @ resid[idx]
        meat += np.outer(score, score)
    cov = bread @ meat @ bread
    return beta, cov


def residualize(sub: pd.DataFrame, cols: list[str], controls: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=sub.index)
    X = pd.concat([pd.Series(1.0, index=sub.index, name="const"), controls], axis=1)
    x = X.to_numpy(dtype=float)
    for col in cols:
        y = sub[col].to_numpy(dtype=float)
        beta = np.linalg.lstsq(x, y, rcond=None)[0]
        out[col] = y - x @ beta
    return out


def iv_just_identified(y: np.ndarray, d: np.ndarray, z: np.ndarray, clusters: np.ndarray) -> tuple[float, float]:
    beta = float((z @ y) / (z @ d))
    resid = y - beta * d
    s = 0.0
    for g in pd.unique(clusters):
        idx = clusters == g
        s += float((z[idx] @ resid[idx]) ** 2)
    se = float(np.sqrt(s / ((z @ d) ** 2)))
    return beta, se


def main() -> None:
    social = pd.read_csv(OUT / "share_panel_analitico.csv")
    elig = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    social = social[social["country"].eq(15)].copy()
    elig = elig[elig["country"].eq(15)].copy()
    panel = social.merge(
        elig[
            [
                "mergeid",
                "wave",
                "eligible_legal",
                "retired",
                "age_months",
                "age_floor",
                "cohort",
                "spain_long_career_proxy",
                "long_career_pre",
                "manual_pre_jobepisodes",
                "physical_industry_pre",
                "unstable_career_pre",
            ]
        ],
        on=["mergeid", "wave"],
        how="inner",
        validate="1:1",
    )
    panel["age_floor"] = np.floor(panel["age_int"]).astype("Int64")
    panel["cohort"] = panel["yrbirth"].astype("Int64")

    rf_rows = []
    iv_rows = []
    het_rows = []

    for spec in CONTROL_SPECS:
        for outcome in OUTCOMES:
            sub = panel[[outcome, "eligible_legal", "retired", "mergeid", "wave", "age_floor", "age_months", "cohort"]].dropna().copy()
            if len(sub) < 100:
                continue
            controls = design_controls(sub, spec)
            x_rf = pd.concat([pd.Series(1.0, index=sub.index, name="const"), sub["eligible_legal"], controls], axis=1)
            beta_rf, cov_rf = cluster_ols(sub[outcome].to_numpy(dtype=float), x_rf.to_numpy(dtype=float), sub["mergeid"].to_numpy())
            se_rf = float(np.sqrt(max(cov_rf[1, 1], 0.0)))
            rf_rows.append(
                {
                    "control_spec": spec,
                    "outcome": outcome,
                    "n": int(len(sub)),
                    "coef": float(beta_rf[1]),
                    "se": se_rf,
                    "t": float(beta_rf[1] / se_rf) if se_rf > 0 else np.nan,
                }
            )

            resid = residualize(sub, [outcome, "retired", "eligible_legal"], controls)
            beta_iv, se_iv = iv_just_identified(
                resid[outcome].to_numpy(dtype=float),
                resid["retired"].to_numpy(dtype=float),
                resid["eligible_legal"].to_numpy(dtype=float),
                sub["mergeid"].to_numpy(),
            )
            iv_rows.append(
                {
                    "control_spec": spec,
                    "outcome": outcome,
                    "n": int(len(sub)),
                    "coef_retired": beta_iv,
                    "se_retired": se_iv,
                    "t_stat": beta_iv / se_iv if se_iv > 0 else np.nan,
                }
            )

    # Heterogeneity for the most promising candidate: formal home care.
    target = "formal_home_care"
    sub = panel[[target, "eligible_legal", "mergeid", "wave", "age_floor", "age_months", "cohort", "spain_long_career_proxy", "manual_pre_jobepisodes", "physical_industry_pre", "unstable_career_pre"]].dropna().copy()
    sub["age_floor"] = np.floor(sub["age_months"] / 12.0).astype("Int64")
    for subgroup in ["spain_long_career_proxy", "manual_pre_jobepisodes", "physical_industry_pre", "unstable_career_pre"]:
        if subgroup not in sub or sub[subgroup].nunique() < 2:
            continue
        sub2 = sub[[target, "eligible_legal", subgroup, "mergeid", "wave", "age_floor", "age_months", "cohort"]].dropna().copy()
        controls = design_controls(sub2, "age_floor_fe")
        sub2["eligible_x_group"] = sub2["eligible_legal"] * sub2[subgroup]
        x = pd.concat(
            [
                pd.Series(1.0, index=sub2.index, name="const"),
                sub2["eligible_legal"],
                sub2["eligible_x_group"],
                sub2[subgroup],
                controls,
            ],
            axis=1,
        )
        beta, cov = cluster_ols(sub2[target].to_numpy(dtype=float), x.to_numpy(dtype=float), sub2["mergeid"].to_numpy())
        idx = list(x.columns).index("eligible_x_group")
        se = float(np.sqrt(max(cov[idx, idx], 0.0)))
        het_rows.append(
            {
                "outcome": target,
                "subgroup": subgroup,
                "n": int(len(sub2)),
                "coef_main": float(beta[1]),
                "coef_interaction": float(beta[idx]),
                "se_interaction": se,
                "t_interaction": float(beta[idx] / se) if se > 0 else np.nan,
            }
        )

    rf = pd.DataFrame(rf_rows)
    iv = pd.DataFrame(iv_rows)
    het = pd.DataFrame(het_rows)

    rf.to_csv(OUT / "social_adjustment_reduced_form.csv", index=False, encoding="utf-8")
    iv.to_csv(OUT / "social_adjustment_iv.csv", index=False, encoding="utf-8")
    het.to_csv(OUT / "social_adjustment_heterogeneity.csv", index=False, encoding="utf-8")

    print("Wrote", OUT / "social_adjustment_reduced_form.csv")
    print("Wrote", OUT / "social_adjustment_iv.csv")
    print("Wrote", OUT / "social_adjustment_heterogeneity.csv")
    print()
    print(rf.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print()
    print(iv.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print()
    print(het.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
