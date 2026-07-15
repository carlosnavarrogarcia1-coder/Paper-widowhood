from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
COUNTRIES = [(12, "Germany"), (15, "Spain"), (17, "France")]
OUTCOMES = ["sphus", "adl", "iadl", "eurod", "casp", "loneliness"]


def iterative_demean(series: pd.Series, group_a: pd.Series, group_b: pd.Series, max_iter: int = 50, tol: float = 1e-10) -> pd.Series:
    resid = series.astype(float).to_numpy(copy=True)
    da = pd.Series(group_a.values, index=series.index)
    db = pd.Series(group_b.values, index=series.index)
    for _ in range(max_iter):
        prev = resid.copy()
        s = pd.Series(resid, index=series.index)
        resid = resid - s.groupby(da).transform("mean").to_numpy()
        s = pd.Series(resid, index=series.index)
        resid = resid - s.groupby(db).transform("mean").to_numpy()
        resid = resid + resid.mean()
        if np.max(np.abs(resid - prev)) < tol:
            break
    return pd.Series(resid, index=series.index)


def residualize_frame(df: pd.DataFrame, cols: list[str], person_col: str = "mergeid", wave_col: str = "wave") -> pd.DataFrame:
    out = pd.DataFrame(index=df.index)
    for col in cols:
        out[col] = iterative_demean(df[col], df[person_col], df[wave_col])
    return out


def cluster_2sls(y: np.ndarray, d: np.ndarray, z: np.ndarray, x: np.ndarray, clusters: np.ndarray) -> dict[str, float]:
    # 2SLS with one endogenous regressor and arbitrary exogenous controls after FE residualization.
    x_full = np.column_stack([d, x])
    z_full = np.column_stack([z, x])
    ztz_inv = np.linalg.pinv(z_full.T @ z_full)
    a = x_full.T @ z_full @ ztz_inv @ z_full.T @ x_full
    a_inv = np.linalg.pinv(a)
    beta = a_inv @ (x_full.T @ z_full @ ztz_inv @ z_full.T @ y)
    resid = y - x_full @ beta

    meat = np.zeros((x_full.shape[1], x_full.shape[1]))
    for g in pd.unique(clusters):
        idx = np.where(clusters == g)[0]
        xg = x_full[idx, :]
        zg = z_full[idx, :]
        ug = resid[idx]
        score = xg.T @ zg @ ztz_inv @ (zg.T @ ug)
        meat += np.outer(score, score)
    vcov = a_inv @ meat @ a_inv
    return {
        "coef_retired": float(beta[0]),
        "se_retired": float(np.sqrt(max(vcov[0, 0], 0.0))),
        "n": int(len(y)),
    }


def cluster_first_stage(d: np.ndarray, z: np.ndarray, x: np.ndarray, clusters: np.ndarray) -> dict[str, float]:
    x_full = np.column_stack([z, x])
    beta = np.linalg.lstsq(x_full, d, rcond=None)[0]
    resid = d - x_full @ beta
    xtx_inv = np.linalg.pinv(x_full.T @ x_full)
    meat = np.zeros((x_full.shape[1], x_full.shape[1]))
    for g in pd.unique(clusters):
        idx = np.where(clusters == g)[0]
        xg = x_full[idx, :]
        ug = resid[idx]
        score = xg.T @ ug
        meat += np.outer(score, score)
    vcov = xtx_inv @ meat @ xtx_inv
    se = float(np.sqrt(max(vcov[0, 0], 0.0)))
    t = float(beta[0] / se) if se > 0 else np.nan
    return {"first_stage_coef": float(beta[0]), "first_stage_se": se, "first_stage_t": t, "first_stage_F": t * t if np.isfinite(t) else np.nan}


def run_country(country_code: int, country_name: str) -> pd.DataFrame:
    panel = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    panel = panel[panel["country"].eq(country_code)].copy()
    panel = panel[panel["age_int"].between(58, 67)].copy()
    panel["age_floor"] = np.floor(panel["age_int"]).astype("Int64")

    controls = [c for c in ["hhsize", "partnerinhh"] if c in panel.columns]
    panel = panel.dropna(subset=["eligible_legal", "retired"])

    rows = []
    for outcome in OUTCOMES:
        sub = panel.dropna(subset=[outcome] + controls).copy() if controls else panel.dropna(subset=[outcome]).copy()
        if len(sub) < 100:
            continue
        # Residualize by person and wave FE.
        vars_to_resid = [outcome, "retired", "eligible_legal"] + controls
        resid = residualize_frame(sub, vars_to_resid)
        y = resid[outcome].to_numpy()
        d = resid["retired"].to_numpy()
        z = resid["eligible_legal"].to_numpy()
        x = resid[controls].to_numpy() if controls else np.empty((len(sub), 0))
        fs = cluster_first_stage(d, z, x, sub["mergeid"].to_numpy())
        iv = cluster_2sls(y, d, z, x, sub["mergeid"].to_numpy())
        rows.append(
            {
                "country": country_name,
                "outcome": outcome,
                "n": int(len(sub)),
                "first_stage_coef": fs["first_stage_coef"],
                "first_stage_se": fs["first_stage_se"],
                "first_stage_t": fs["first_stage_t"],
                "first_stage_F": fs["first_stage_F"],
                "coef_retired": iv["coef_retired"],
                "se_retired": iv["se_retired"],
                "t_stat": iv["coef_retired"] / iv["se_retired"] if iv["se_retired"] > 0 else np.nan,
            }
        )
    # explicit first-stage row
    sub = panel.dropna(subset=["retired"] + controls).copy() if controls else panel.dropna(subset=["retired"]).copy()
    vars_to_resid = ["retired", "eligible_legal"] + controls
    resid = residualize_frame(sub, vars_to_resid)
    fs = cluster_first_stage(resid["retired"].to_numpy(), resid["eligible_legal"].to_numpy(), resid[controls].to_numpy() if controls else np.empty((len(sub), 0)), sub["mergeid"].to_numpy())
    rows.append(
        {
            "country": country_name,
            "outcome": "retired_first_stage",
            "n": int(len(sub)),
            "first_stage_coef": fs["first_stage_coef"],
            "first_stage_se": fs["first_stage_se"],
            "first_stage_t": fs["first_stage_t"],
            "first_stage_F": fs["first_stage_F"],
            "coef_retired": fs["first_stage_coef"],
            "se_retired": fs["first_stage_se"],
            "t_stat": fs["first_stage_t"],
        }
    )
    return pd.DataFrame(rows)


def main() -> None:
    results = pd.concat([run_country(code, name) for code, name in COUNTRIES], ignore_index=True)
    out_path = OUT / "retirement_2sls_within_person_health_de_es_fr_results.csv"
    results.to_csv(out_path, index=False, encoding="utf-8")
    print("Wrote", out_path)
    print(results.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
