from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "SOEP" / "tables"
DOCS = ROOT / "SOEP" / "docs"
PANEL = TABLES / "soep_widowhood_panel.parquet"
WINDOW = (-5, 5)
REFERENCE = -1
EVENT_TIMES = list(range(WINDOW[0], WINDOW[1] + 1))
ESTIMATED_TIMES = [k for k in EVENT_TIMES if k != REFERENCE]

OUTCOMES = ["life_satisfaction", "worried_last4w", "happy_last4w", "sad_last4w"]


def alternating_demean(df: pd.DataFrame, cols: list[str], id_col: str, time_col: str, max_iter: int = 200) -> pd.DataFrame:
    out = df[cols].astype(float).copy()
    for _ in range(max_iter):
        prev = out.to_numpy().copy()
        out -= out.groupby(df[id_col]).transform("mean")
        out -= out.groupby(df[time_col]).transform("mean")
        if np.nanmax(np.abs(out.to_numpy() - prev)) < 1e-10:
            break
    return out


def cluster_covariance(X: np.ndarray, residual: np.ndarray, cluster: pd.Series, xtx_inv: np.ndarray) -> np.ndarray:
    meat = np.zeros((X.shape[1], X.shape[1]))
    codes, _ = pd.factorize(cluster, sort=False)
    for code in np.unique(codes):
        pos = np.flatnonzero(codes == code)
        score = X[pos].T @ residual[pos]
        meat += np.outer(score, score)
    return xtx_inv @ meat @ xtx_inv


def estimate(df: pd.DataFrame, outcome: str, include_age_sq: bool) -> tuple[pd.DataFrame, dict[str, float]]:
    sample = df[df["event_time"].between(*WINDOW)].copy()
    sample = sample.dropna(subset=[outcome, "pid", "syear"])
    for k in ESTIMATED_TIMES:
        sample[f"event_{k}"] = sample["event_time"].eq(k).astype(float)
    x_cols = [f"event_{k}" for k in ESTIMATED_TIMES]
    if include_age_sq:
        sample = sample.dropna(subset=["age_sq_centered"])
        x_cols.append("age_sq_centered")
    model = sample[["pid", "syear", outcome] + x_cols].dropna().copy()
    demeaned = alternating_demean(model, [outcome] + x_cols, "pid", "syear")
    y = demeaned[outcome].to_numpy(float)
    X_full = demeaned[x_cols].to_numpy(float)
    keep = np.nanstd(X_full, axis=0) > 1e-12
    names = [x for x, flag in zip(x_cols, keep) if flag]
    X = X_full[:, keep]
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    xtx = X.T @ X
    xtx_inv = np.linalg.pinv(xtx)
    cov = cluster_covariance(X, resid, model["pid"], xtx_inv)
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    rows = []
    for name, b, s in zip(names, beta, se):
        if not name.startswith("event_"):
            continue
        rows.append(
            {
                "outcome": outcome,
                "include_age_sq": include_age_sq,
                "event_time": int(name.replace("event_", "")),
                "coef": float(b),
                "se": float(s),
                "t_stat": float(b / s) if s > 0 else np.nan,
                "n_obs": int(len(model)),
                "n_persons": int(model["pid"].nunique()),
            }
        )
    diagnostics = {
        "outcome": outcome,
        "include_age_sq": include_age_sq,
        "n_obs": int(len(model)),
        "n_persons": int(model["pid"].nunique()),
        "x_rank": int(np.linalg.matrix_rank(X)),
        "x_cols": int(X.shape[1]),
        "condition_number": float(np.linalg.cond(X)),
        "min_singular": float(np.linalg.svd(X, compute_uv=False).min()),
        "max_singular": float(np.linalg.svd(X, compute_uv=False).max()),
        "resid_sd": float(np.std(resid, ddof=X.shape[1])),
    }
    return pd.DataFrame(rows), diagnostics


def main() -> None:
    df = pd.read_parquet(PANEL)
    all_results = []
    diagnostics = []
    for outcome in OUTCOMES:
        for include_age_sq in [False, True]:
            res, diag = estimate(df, outcome, include_age_sq)
            all_results.append(res)
            diagnostics.append(diag)
    results = pd.concat(all_results, ignore_index=True)
    diag_df = pd.DataFrame(diagnostics)
    results.to_csv(TABLES / "soep_se_diagnostic_event_results.csv", index=False)
    diag_df.to_csv(TABLES / "soep_se_diagnostic_matrix.csv", index=False)

    focus = results[results["event_time"].isin([-2, 0, 1, 2])].copy()
    memo = [
        "# SOEP Standard Error Diagnostic",
        "",
        "This diagnostic compares the current two-way FE event-study with and without `age_sq_centered`.",
        "",
        "## Matrix Diagnostics",
        "",
        "```",
        diag_df.to_string(index=False),
        "```",
        "",
        "## Key Event Coefficients",
        "",
        "```",
        focus.to_string(index=False),
        "```",
        "",
    ]
    (DOCS / "soep_standard_error_diagnostic.md").write_text("\n".join(memo), encoding="utf-8")
    print("Wrote SOEP standard error diagnostics")


if __name__ == "__main__":
    main()
