from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
COUNTRIES = [(12, "Germany"), (15, "Spain"), (17, "France")]
OUTCOMES = ["retired", "sphus", "adl", "iadl", "eurod", "casp", "loneliness"]
WINDOW = [-3, -2, 0, 1, 2, 3]
REFERENCE = -1


def iterative_demean(series: pd.Series, person: pd.Series, wave: pd.Series, max_iter: int = 50, tol: float = 1e-10) -> pd.Series:
    resid = series.astype(float).to_numpy(copy=True)
    p = pd.Series(person.values, index=series.index)
    w = pd.Series(wave.values, index=series.index)
    for _ in range(max_iter):
        prev = resid.copy()
        s = pd.Series(resid, index=series.index)
        resid = resid - s.groupby(p).transform("mean").to_numpy()
        s = pd.Series(resid, index=series.index)
        resid = resid - s.groupby(w).transform("mean").to_numpy()
        resid = resid + resid.mean()
        if np.max(np.abs(resid - prev)) < tol:
            break
    return pd.Series(resid, index=series.index)


def residualize_frame(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    out = pd.DataFrame(index=df.index)
    for col in cols:
        out[col] = iterative_demean(df[col], df["mergeid"], df["wave"])
    return out


def cluster_ols(y: np.ndarray, x: np.ndarray, clusters: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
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
    return beta, vcov


def build_event_sample(panel: pd.DataFrame) -> pd.DataFrame:
    panel = panel.sort_values(["mergeid", "wave_order"]).copy()
    first_elig = (
        panel.loc[panel["eligible_legal"].eq(1)]
        .groupby("mergeid")["wave_order"]
        .min()
        .rename("first_eligible_wave_order")
    )
    panel = panel.merge(first_elig, on="mergeid", how="left")
    panel["event_time"] = panel["wave_order"] - panel["first_eligible_wave_order"]
    panel = panel[panel["event_time"].between(-3, 3) & panel["event_time"].ne(REFERENCE)].copy()
    # keep people with at least one pre and one post observation in the window
    counts = panel.groupby("mergeid")["event_time"].agg(
        pre=lambda s: (s < 0).sum(),
        post=lambda s: (s > 0).sum(),
    )
    keep_ids = counts[(counts["pre"] > 0) & (counts["post"] > 0)].index
    panel = panel[panel["mergeid"].isin(keep_ids)].copy()
    return panel


def design_matrix(df: pd.DataFrame, outcome: str) -> tuple[np.ndarray, np.ndarray, list[str]]:
    resid_cols = [outcome] + [f"et_{k}" for k in WINDOW]
    df = df.copy()
    for k in WINDOW:
        df[f"et_{k}"] = (df["event_time"] == k).astype(float)
    resid = residualize_frame(df, resid_cols)
    y = resid[outcome].to_numpy(dtype=float)
    x_cols = [f"et_{k}" for k in WINDOW]
    x = resid[x_cols].to_numpy(dtype=float)
    return y, x, x_cols


def estimate_country(panel: pd.DataFrame, country_name: str) -> pd.DataFrame:
    rows = []
    for outcome in OUTCOMES:
        sub = panel.dropna(subset=[outcome]).copy()
        if len(sub) < 100:
            continue
        y, x, x_cols = design_matrix(sub, outcome)
        beta, vcov = cluster_ols(y, x, sub["mergeid"].to_numpy())
        for i, col in enumerate(x_cols):
            se = float(np.sqrt(max(vcov[i, i], 0.0)))
            rows.append(
                {
                    "country": country_name,
                    "outcome": outcome,
                    "event_time": int(col.split("_")[1]),
                    "coef": float(beta[i]),
                    "se": se,
                    "t_stat": float(beta[i] / se) if se > 0 else np.nan,
                    "n": int(len(sub)),
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    panel = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    panel = panel[panel["country"].isin([12, 15, 17])].copy()
    panel = build_event_sample(panel)
    all_rows = []
    for code, name in COUNTRIES:
        all_rows.append(estimate_country(panel[panel["country"].eq(code)].copy(), name))
    results = pd.concat(all_rows, ignore_index=True)
    out_path = OUT / "conference_event_study_eligibility_results.csv"
    results.to_csv(out_path, index=False, encoding="utf-8")
    print("Wrote", out_path)
    print(results.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
