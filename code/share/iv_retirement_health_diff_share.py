from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
COUNTRIES = [(12, "Germany"), (15, "Spain"), (17, "France")]
OUTCOMES = ["sphus", "adl", "iadl", "eurod", "casp", "loneliness"]


def build_differences(country_code: int) -> pd.DataFrame:
    panel = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    panel = panel[panel["country"].eq(country_code)].copy()
    panel = panel.sort_values(["mergeid", "wave_order"])
    keep = ["mergeid", "wave", "wave_order", "eligible_legal", "retired", "age_int", "hhsize", "partnerinhh"] + OUTCOMES
    keep = [c for c in keep if c in panel.columns]
    panel = panel[keep].copy()
    panel["prev_mergeid"] = panel["mergeid"].shift(1)
    panel["prev_wave_order"] = panel["wave_order"].shift(1)
    same_person = panel["mergeid"].eq(panel["prev_mergeid"])
    panel = panel[same_person].copy()
    panel["dw_retired"] = panel["retired"] - panel["retired"].shift(1)
    panel["dz_eligible"] = panel["eligible_legal"] - panel["eligible_legal"].shift(1)
    panel["d_age"] = panel["age_int"] - panel["age_int"].shift(1)
    if "hhsize" in panel.columns:
        panel["d_hhsize"] = panel["hhsize"] - panel["hhsize"].shift(1)
    if "partnerinhh" in panel.columns:
        panel["d_partnerinhh"] = panel["partnerinhh"] - panel["partnerinhh"].shift(1)
    for outcome in OUTCOMES:
        if outcome in panel.columns:
            panel[f"d_{outcome}"] = panel[outcome] - panel[outcome].shift(1)
    panel = panel.dropna(subset=["dw_retired", "dz_eligible"])
    return panel


def iv_1d(y: np.ndarray, d: np.ndarray, z: np.ndarray, x: np.ndarray) -> dict[str, float]:
    x_full = np.column_stack([d, x])
    z_full = np.column_stack([z, x])
    ztz_inv = np.linalg.pinv(z_full.T @ z_full)
    a = x_full.T @ z_full @ ztz_inv @ z_full.T @ x_full
    a_inv = np.linalg.pinv(a)
    beta = a_inv @ (x_full.T @ z_full @ ztz_inv @ z_full.T @ y)
    resid = y - x_full @ beta
    return {"coef_retired": float(beta[0]), "resid": resid}


def first_stage_F(d: np.ndarray, z: np.ndarray, x: np.ndarray) -> float:
    x_full = np.column_stack([z, x])
    beta = np.linalg.lstsq(x_full, d, rcond=None)[0]
    resid = d - x_full @ beta
    ssr = float(np.sum(resid**2))
    sst = float(np.sum((d - d.mean()) ** 2))
    if sst == 0:
        return np.nan
    r2 = 1 - ssr / sst
    k = x_full.shape[1] - 1
    n = len(d)
    return float((r2 / 1) / ((1 - r2) / max(n - k - 1, 1)))


def run_country(country_code: int, country_name: str) -> pd.DataFrame:
    diff = build_differences(country_code)
    controls = [c for c in ["d_age", "d_hhsize", "d_partnerinhh"] if c in diff.columns]
    rows = []

    fs_sub = diff.dropna(subset=["dw_retired", "dz_eligible"] + controls).copy()
    fs = first_stage_F(fs_sub["dw_retired"].to_numpy(dtype=float), fs_sub["dz_eligible"].to_numpy(dtype=float), fs_sub[controls].to_numpy(dtype=float) if controls else np.empty((len(fs_sub), 0)))

    for outcome in OUTCOMES:
        col = f"d_{outcome}"
        sub = diff.dropna(subset=[col, "dw_retired", "dz_eligible"] + controls).copy()
        if len(sub) < 100:
            continue
        y = sub[col].to_numpy(dtype=float)
        d = sub["dw_retired"].to_numpy(dtype=float)
        z = sub["dz_eligible"].to_numpy(dtype=float)
        x = sub[controls].to_numpy(dtype=float) if controls else np.empty((len(sub), 0))
        est = iv_1d(y, d, z, x)
        rows.append(
            {
                "country": country_name,
                "outcome": outcome,
                "n": int(len(sub)),
                "coef_retired": est["coef_retired"],
                "first_stage_F": fs,
            }
        )

    rows.append(
        {
            "country": country_name,
            "outcome": "retired_first_stage",
            "n": int(len(fs_sub)),
            "coef_retired": np.nan,
            "first_stage_F": fs,
        }
    )
    return pd.DataFrame(rows)


def main() -> None:
    results = pd.concat([run_country(code, name) for code, name in COUNTRIES], ignore_index=True)
    out_path = OUT / "retirement_1diff_iv_health_de_es_fr_results.csv"
    results.to_csv(out_path, index=False, encoding="utf-8")
    print("Wrote", out_path)
    print(results.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
