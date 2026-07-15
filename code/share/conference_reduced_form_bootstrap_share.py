from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
COUNTRIES = [(12, "Germany"), (15, "Spain"), (17, "France")]
OUTCOMES = ["retired", "sphus", "adl", "eurod", "casp"]
BOOT = 20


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


def fe_coef(df: pd.DataFrame, y: str, x: str = "eligible_legal") -> float:
    sub = df[[y, x, "mergeid", "wave"]].dropna().copy()
    if len(sub) < 20:
        return np.nan
    resid = pd.DataFrame(index=sub.index)
    resid[y] = iterative_demean(sub[y], sub["mergeid"], sub["wave"])
    resid[x] = iterative_demean(sub[x], sub["mergeid"], sub["wave"])
    denom = float(np.dot(resid[x], resid[x]))
    if denom <= 0:
        return np.nan
    return float(np.dot(resid[x], resid[y]) / denom)


def bootstrap_ci(df: pd.DataFrame, y: str, x: str = "eligible_legal", reps: int = BOOT, seed: int = 123) -> tuple[float, float, float, float, int]:
    persons = df["mergeid"].dropna().unique()
    base = fe_coef(df, y, x)
    rng = np.random.default_rng(seed)
    boot = []
    by_person = {pid: g for pid, g in df.groupby("mergeid")}
    for _ in range(reps):
        draws = rng.choice(persons, size=len(persons), replace=True)
        sample = pd.concat([by_person[pid] for pid in draws], ignore_index=True)
        est = fe_coef(sample, y, x)
        if np.isfinite(est):
            boot.append(est)
    if len(boot) < 10:
        return base, np.nan, np.nan, np.nan, len(boot)
    arr = np.array(boot)
    se = float(arr.std(ddof=1))
    lo, hi = np.quantile(arr, [0.025, 0.975]).tolist()
    return base, se, float(lo), float(hi), len(boot)


def main() -> None:
    panel = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    rows = []
    for code, name in COUNTRIES:
        sub = panel[panel["country"].eq(code)].copy()
        sub = sub[sub["age_int"].between(58, 67)].copy()
        for outcome in OUTCOMES:
            base, se, lo, hi, nboot = bootstrap_ci(sub, outcome)
            rows.append(
                {
                    "country": name,
                    "outcome": outcome,
                    "coef": base,
                    "boot_se": se,
                    "ci_low": lo,
                    "ci_high": hi,
                    "n_boot": nboot,
                    "n": int(sub[outcome].notna().sum()) if outcome in sub.columns else np.nan,
                }
            )
    results = pd.DataFrame(rows)
    out_path = OUT / "conference_reduced_form_bootstrap_results.csv"
    results.to_csv(out_path, index=False, encoding="utf-8")
    print("Wrote", out_path)
    print(results.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
