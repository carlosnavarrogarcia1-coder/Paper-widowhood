from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from widowhood_event_study_share import alternating_demean, render_svg


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WIDOW_DIR = PROJECT_ROOT / "viudedad DiD"
DOCS = PROJECT_ROOT / "docs"
FIGS = DOCS / "figures"
PANEL_PATH = WIDOW_DIR / "widowhood_panel_preliminar.csv"

WINDOW = (-3, 3)
REFERENCE = -1
EVENT_TIMES = [-3, -2, -1, 0, 1, 2, 3]
ESTIMATED_EVENT_TIMES = [k for k in EVENT_TIMES if k != REFERENCE]
OUTCOMES = ["eurod", "casp", "log_equiv_household_income", "log_household_income", "adl", "iadl"]


def chi2_sf(value: float, df: int) -> float:
    if not np.isfinite(value) or df <= 0:
        return np.nan
    z = value / 2.0
    if df % 2 == 0:
        m = df // 2
        return float(math.exp(-z) * sum((z**j) / math.factorial(j) for j in range(m)))
    q = math.erfc(math.sqrt(z))
    a = 0.5
    while a < df / 2.0:
        q += (z**a) * math.exp(-z) / math.gamma(a + 1.0)
        a += 1.0
    return float(min(max(q, 0.0), 1.0))


def load_panel() -> pd.DataFrame:
    cols = ["mergeid", "survey_year", "partner_deceased_year", "age_int_sq_centered"] + OUTCOMES
    panel = pd.read_csv(PANEL_PATH, usecols=lambda c: c in cols)
    panel["survey_year"] = pd.to_numeric(panel["survey_year"], errors="coerce")
    panel["partner_deceased_year"] = pd.to_numeric(panel["partner_deceased_year"], errors="coerce")
    panel["cohort"] = panel["partner_deceased_year"]
    panel["never_treated"] = panel["cohort"].isna()
    panel["event_time"] = panel["survey_year"] - panel["cohort"]
    return panel


def eligible_cohorts(panel: pd.DataFrame) -> list[int]:
    min_year = int(panel["survey_year"].min())
    max_year = int(panel["survey_year"].max())
    cohorts = sorted(int(c) for c in panel["cohort"].dropna().unique())
    return [c for c in cohorts if c + WINDOW[0] >= min_year and c + WINDOW[1] <= max_year]


def cluster_covariance(X: np.ndarray, residual: np.ndarray, cluster: pd.Series, xtx_inv: np.ndarray) -> np.ndarray:
    meat = np.zeros((X.shape[1], X.shape[1]))
    codes, _ = pd.factorize(cluster, sort=False)
    order = np.argsort(codes, kind="stable")
    sorted_codes = codes[order]
    boundaries = np.flatnonzero(np.r_[True, sorted_codes[1:] != sorted_codes[:-1], True])
    for start, end in zip(boundaries[:-1], boundaries[1:]):
        pos = order[start:end]
        score = X[pos, :].T @ residual[pos]
        meat += np.outer(score, score)
    return xtx_inv @ meat @ xtx_inv


def estimate_sun_abraham(panel: pd.DataFrame, outcome: str, cohorts: list[int]) -> pd.DataFrame:
    sample = panel.loc[
        panel["never_treated"] | panel["cohort"].isin(cohorts),
        ["mergeid", "survey_year", "cohort", "never_treated", "event_time", "age_int_sq_centered", outcome],
    ].dropna(subset=[outcome, "survey_year"]).copy()

    interaction_cols = []
    for cohort in cohorts:
        for k in ESTIMATED_EVENT_TIMES:
            name = f"g{cohort}_k{k}"
            sample[name] = (sample["cohort"].eq(cohort) & sample["event_time"].eq(k)).astype(float)
            if sample[name].sum() > 0:
                interaction_cols.append(name)

    x_cols = interaction_cols + ["age_int_sq_centered"]
    model = sample[["mergeid", "survey_year", outcome] + x_cols].dropna().copy()
    demeaned = alternating_demean(model, [outcome] + x_cols, "mergeid", "survey_year", max_iter=12)
    y = demeaned[outcome].to_numpy(dtype=float)
    X = demeaned[x_cols].to_numpy(dtype=float)
    x_names = x_cols.copy()
    keep = np.nanstd(X, axis=0) > 1e-12
    X = X[:, keep]
    x_names = [x for x, flag in zip(x_names, keep) if flag]
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    xtx_inv = np.linalg.pinv(X.T @ X)
    cov = cluster_covariance(X, resid, model["mergeid"], xtx_inv)

    coef_by_name = dict(zip(x_names, beta))
    pos_by_name = {name: i for i, name in enumerate(x_names)}

    rows = []
    for k in ESTIMATED_EVENT_TIMES:
        names = [f"g{cohort}_k{k}" for cohort in cohorts if f"g{cohort}_k{k}" in coef_by_name]
        if not names:
            continue
        weights = []
        for name in names:
            cohort = int(name.split("_k")[0].removeprefix("g"))
            n = sample.loc[sample["cohort"].eq(cohort) & sample["event_time"].eq(k), "mergeid"].nunique()
            weights.append(n)
        w = np.array(weights, dtype=float)
        w = w / w.sum()
        b = np.array([coef_by_name[name] for name in names])
        positions = [pos_by_name[name] for name in names]
        cov_sub = cov[np.ix_(positions, positions)]
        coef = float(w @ b)
        se = float(np.sqrt(max(w @ cov_sub @ w, 0.0)))
        rows.append(
            {
                "estimator": "sun_abraham_iw_never_controls",
                "outcome": outcome,
                "event_time": k,
                "reference": REFERENCE,
                "coef": coef,
                "se_cluster_person": se,
                "t_stat": coef / se if se > 0 else np.nan,
                "n_obs": int(len(model)),
                "n_persons": int(model["mergeid"].nunique()),
                "n_cohorts": len(names),
            }
        )

    out = pd.DataFrame(rows)
    pre = out.loc[out["event_time"].lt(0)]
    if not pre.empty:
        wald = float((pre["coef"] / pre["se_cluster_person"]).pow(2).sum())
        out["pretrend_wald"] = wald
        out["pretrend_df"] = len(pre)
        out["pretrend_p"] = chi2_sf(wald, len(pre))
    return out


def estimate_cs_dynamic(panel: pd.DataFrame, outcome: str, cohorts: list[int]) -> pd.DataFrame:
    rows = []
    base = panel[["mergeid", "survey_year", "cohort", "never_treated", outcome]].dropna(subset=[outcome, "survey_year"]).copy()
    for cohort in cohorts:
        ref_year = cohort + REFERENCE
        treated_ids = set(base.loc[base["cohort"].eq(cohort), "mergeid"].unique())
        if not treated_ids:
            continue
        for k in ESTIMATED_EVENT_TIMES:
            year = cohort + k
            controls = base["never_treated"] | base["cohort"].gt(year)
            treated_pair = base.loc[base["mergeid"].isin(treated_ids) & base["survey_year"].isin([ref_year, year])]
            control_pair = base.loc[controls & base["survey_year"].isin([ref_year, year])]
            treated_wide = treated_pair.pivot_table(index="mergeid", columns="survey_year", values=outcome, aggfunc="mean").dropna()
            control_wide = control_pair.pivot_table(index="mergeid", columns="survey_year", values=outcome, aggfunc="mean").dropna()
            if ref_year not in treated_wide or year not in treated_wide or ref_year not in control_wide or year not in control_wide:
                continue
            if len(treated_wide) < 25 or len(control_wide) < 25:
                continue
            dy_t = treated_wide[year] - treated_wide[ref_year]
            dy_c = control_wide[year] - control_wide[ref_year]
            att = float(dy_t.mean() - dy_c.mean())
            se = float(np.sqrt(dy_t.var(ddof=1) / len(dy_t) + dy_c.var(ddof=1) / len(dy_c)))
            rows.append(
                {
                    "cohort": cohort,
                    "outcome": outcome,
                    "event_time": k,
                    "att_gt": att,
                    "se_gt": se,
                    "n_treated": len(dy_t),
                    "n_controls": len(dy_c),
                }
            )

    gt = pd.DataFrame(rows)
    if gt.empty:
        return gt
    agg_rows = []
    for k, sub in gt.groupby("event_time"):
        w = sub["n_treated"].to_numpy(dtype=float)
        w = w / w.sum()
        b = sub["att_gt"].to_numpy(dtype=float)
        se = np.sqrt(np.sum((w * sub["se_gt"].to_numpy(dtype=float)) ** 2))
        coef = float(w @ b)
        agg_rows.append(
            {
                "estimator": "callaway_santanna_simple_notyet",
                "outcome": outcome,
                "event_time": int(k),
                "reference": REFERENCE,
                "coef": coef,
                "se_cluster_person": float(se),
                "t_stat": coef / se if se > 0 else np.nan,
                "n_cohorts": int(sub["cohort"].nunique()),
                "n_treated_total": int(sub["n_treated"].sum()),
                "n_controls_mean": float(sub["n_controls"].mean()),
            }
        )
    out = pd.DataFrame(agg_rows)
    pre = out.loc[out["event_time"].lt(0)]
    if not pre.empty:
        wald = float((pre["coef"] / pre["se_cluster_person"]).pow(2).sum())
        out["pretrend_wald"] = wald
        out["pretrend_df"] = len(pre)
        out["pretrend_p"] = chi2_sf(wald, len(pre))
    return out


def write_figures(results: pd.DataFrame) -> None:
    order = ["-3", "-2", "0", "1", "2", "3"]
    plot = results.rename(columns={"event_time": "event_bin"}).copy()
    plot["event_bin"] = plot["event_bin"].astype(str)
    for estimator in results["estimator"].dropna().unique():
        sub_est = plot.loc[plot["estimator"].eq(estimator)].copy()
        slug = estimator.replace("_", "-")
        for outcome in OUTCOMES:
            render_svg(
                sub_est,
                outcome,
                f"{estimator}: {outcome}",
                "Transition into widowhood event study; reference year -1.",
                FIGS / f"figure_widowhood_{slug}_{outcome}.svg",
                order,
            )


def render_html(sa: pd.DataFrame, cs: pd.DataFrame) -> str:
    focus = pd.concat([sa, cs], ignore_index=True)
    focus = focus.loc[focus["event_time"].isin([0, 1])].copy()
    for col in ["coef", "se_cluster_person", "t_stat", "pretrend_p"]:
        if col in focus:
            focus[col] = focus[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
    table = focus[["estimator", "outcome", "event_time", "coef", "se_cluster_person", "t_stat", "pretrend_p"]].to_html(index=False, escape=False)
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Sun-Abraham y Callaway-Sant'Anna: viudedad</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;margin:38px;line-height:1.45;color:#1f1f1f}}
h1{{font-size:27px}} h2{{font-size:19px;margin-top:30px;border-bottom:1px solid #ddd;padding-bottom:4px}}
table{{border-collapse:collapse;font-size:12px;margin:12px 0 24px 0}} th,td{{border:1px solid #ddd;padding:5px 7px;text-align:right}} th{{background:#f2f2f2}} td:first-child,th:first-child,td:nth-child(2),th:nth-child(2){{text-align:left}}
.box{{background:#f7f7f7;border-left:4px solid #333;padding:12px 14px;max-width:1050px}}
</style></head><body>
<h1>Transicion a la viudedad: Sun-Abraham y Callaway-Sant'Anna</h1>
<div class="box">El enfoque se redefine explicitamente como transicion a la viudedad. La especificacion principal es Sun-Abraham interaction-weighted con controles nunca tratados. Como robustez se calcula una version dinamica tipo Callaway-Sant'Anna usando controles nunca tratados o aun no tratados.</div>
<h2>Resultados evento 0 y +1</h2>{table}
<h2>Comentario</h2>
<p>Estos resultados deben compararse con el stacked DiD. Si CASP, EURO-D e ingresos se mantienen con signo y magnitud similares, la estrategia empirica queda mucho mas defendible para un paper Q1.</p>
</body></html>"""


def main() -> None:
    panel = load_panel()
    cohorts = eligible_cohorts(panel)
    sa_frames = []
    cs_frames = []
    for outcome in OUTCOMES:
        print(f"Estimating Sun-Abraham for {outcome}")
        sa_frames.append(estimate_sun_abraham(panel, outcome, cohorts))
        print(f"Estimating Callaway-Sant'Anna simple for {outcome}")
        cs_frames.append(estimate_cs_dynamic(panel, outcome, cohorts))
    sa = pd.concat(sa_frames, ignore_index=True)
    cs = pd.concat(cs_frames, ignore_index=True)
    sa.to_csv(WIDOW_DIR / "widowhood_sun_abraham_results.csv", index=False)
    cs.to_csv(WIDOW_DIR / "widowhood_callaway_santanna_simple_results.csv", index=False)
    write_figures(pd.concat([sa, cs], ignore_index=True))
    (DOCS / "widowhood_sa_cs_summary_es.html").write_text(render_html(sa, cs), encoding="utf-8")
    print(f"Wrote {WIDOW_DIR / 'widowhood_sun_abraham_results.csv'}")
    print(f"Wrote {WIDOW_DIR / 'widowhood_callaway_santanna_simple_results.csv'}")
    print(f"Wrote {DOCS / 'widowhood_sa_cs_summary_es.html'}")


if __name__ == "__main__":
    main()
