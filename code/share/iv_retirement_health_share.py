from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"

COUNTRIES = [(12, "Germany"), (15, "Spain"), (17, "France")]
OUTCOMES = ["sphus", "adl", "iadl", "eurod", "casp", "loneliness"]


def add_fe_dummies(df: pd.DataFrame) -> pd.DataFrame:
    parts = [pd.Series(1.0, index=df.index, name="const")]
    parts.append(df["retired"].rename("retired"))
    parts.append(pd.get_dummies(df["age_floor"].astype("Int64").astype(str), prefix="age", drop_first=True, dtype=float))
    parts.append(pd.get_dummies(df["wave"].astype(str), prefix="wave", drop_first=True, dtype=float))
    parts.append(pd.get_dummies(df["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float))
    return pd.concat(parts, axis=1)


def cluster_2sls(y: np.ndarray, x_endog: np.ndarray, x_exog: np.ndarray, z_instr: np.ndarray, clusters: np.ndarray) -> dict[str, float]:
    x = np.column_stack([x_endog, x_exog])
    z = np.column_stack([z_instr, x_exog])

    ztz_inv = np.linalg.pinv(z.T @ z)
    x_pz = x.T @ z @ ztz_inv @ z.T
    a = x_pz @ x
    a_inv = np.linalg.pinv(a)
    beta = a_inv @ (x_pz @ y)
    resid = y - x @ beta

    meat = np.zeros((x.shape[1], x.shape[1]))
    unique_clusters = pd.unique(clusters)
    for g in unique_clusters:
        idx = np.where(clusters == g)[0]
        xg = x[idx, :]
        zg = z[idx, :]
        ug = resid[idx]
        sg = zg.T @ ug
        meat += (xg.T @ zg @ ztz_inv @ np.outer(sg, sg) @ ztz_inv @ zg.T @ xg)

    vcov = a_inv @ meat @ a_inv
    return {
        "coef_retired": float(beta[0]),
        "se_retired": float(np.sqrt(max(vcov[0, 0], 0.0))),
        "n": int(len(y)),
    }


def cluster_first_stage(y: np.ndarray, z_instr: np.ndarray, x_exog: np.ndarray, clusters: np.ndarray) -> dict[str, float]:
    x = np.column_stack([z_instr, x_exog])
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    resid = y - x @ beta
    xtx_inv = np.linalg.pinv(x.T @ x)
    meat = np.zeros((x.shape[1], x.shape[1]))
    for g in pd.unique(clusters):
        idx = np.where(clusters == g)[0]
        xg = x[idx, :]
        ug = resid[idx]
        score = xg.T @ ug
        meat += np.outer(score, score)
    vcov = xtx_inv @ meat @ xtx_inv
    se = float(np.sqrt(max(vcov[0, 0], 0.0)))
    t = float(beta[0] / se) if se > 0 else np.nan
    return {"first_stage_coef": float(beta[0]), "first_stage_se": se, "first_stage_t": t, "first_stage_F": t * t if np.isfinite(t) else np.nan}


def run_country(country_code: int, country_name: str) -> pd.DataFrame:
    panel_path = OUT / "retirement_first_stage_de_es_fr_panel.csv"
    panel = pd.read_csv(panel_path)
    panel = panel[panel["country"].eq(country_code)].copy()
    panel = panel[panel["age_int"].between(58, 67)].copy()
    panel["age_floor"] = np.floor(panel["age_int"]).astype("Int64")
    panel["cohort"] = panel["yrbirth"].astype("Int64")

    # Keep only rows with the main variables present.
    panel = panel.dropna(subset=["eligible_legal", "retired"])
    rows = []
    for outcome in OUTCOMES:
        sub = panel.dropna(subset=[outcome]).copy()
        if len(sub) < 100:
            continue
        X = add_fe_dummies(sub)
        y = sub[outcome].to_numpy(dtype=float)
        x_endog = sub["retired"].to_numpy(dtype=float)
        x_exog = X.drop(columns=["const", "retired"]).to_numpy(dtype=float)
        z_instr = sub["eligible_legal"].to_numpy(dtype=float)
        out = cluster_2sls(y, x_endog, x_exog, z_instr, sub["mergeid"].to_numpy())
        out.update({"country": country_name, "outcome": outcome})
        rows.append(out)
    # First-stage summary for retirement itself.
    fs_sub = panel.dropna(subset=["retired"]).copy()
    X = add_fe_dummies(fs_sub)
    fs = cluster_first_stage(
        fs_sub["retired"].to_numpy(dtype=float),
        fs_sub["eligible_legal"].to_numpy(dtype=float),
        X.drop(columns=["const", "retired"]).to_numpy(dtype=float),
        fs_sub["mergeid"].to_numpy(),
    )
    fs["country"] = country_name
    fs["outcome"] = "retired_first_stage"
    fs["coef_retired"] = fs["first_stage_coef"]
    fs["se_retired"] = fs["first_stage_se"]
    fs["n"] = int(len(fs_sub))
    rows.append(fs)
    return pd.DataFrame(rows)


def main() -> None:
    frames = [run_country(code, name) for code, name in COUNTRIES]
    results = pd.concat(frames, ignore_index=True)
    results["t_stat"] = results["coef_retired"] / results["se_retired"]
    if "first_stage_t" in results.columns:
        results["first_stage_F"] = results["first_stage_F"].where(results["first_stage_F"].notna(), results["first_stage_t"] ** 2)
    out_path = OUT / "retirement_2sls_health_de_es_fr_results.csv"
    results.to_csv(out_path, index=False, encoding="utf-8")
    print("Wrote", out_path)
    print(results.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
