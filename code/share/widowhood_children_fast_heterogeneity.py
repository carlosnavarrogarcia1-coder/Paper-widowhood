from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from widowhood_event_study_share import alternating_demean, chi2_sf, render_svg


ROOT = Path(__file__).resolve().parents[1]
WIDOW_DIR = ROOT / "viudedad DiD"
DOCS = ROOT / "docs"
FIGS = DOCS / "figures"

PANEL_PATH = WIDOW_DIR / "widowhood_panel_children_pre_event.csv"
RESULTS_PATH = WIDOW_DIR / "widowhood_children_fast_heterogeneity.csv"
SUMMARY_PATH = WIDOW_DIR / "widowhood_children_fast_heterogeneity_summary.csv"
HTML_PATH = DOCS / "widowhood_children_fast_heterogeneity_es.html"

OUTCOMES = ["eurod", "log_equiv_household_income", "adl", "casp"]
OUTCOME_LABELS = {
    "eurod": "EURO-D",
    "log_equiv_household_income": "Log renta equivalente",
    "adl": "Limitaciones ADL",
    "casp": "CASP-12",
}
GROUPS = {
    "pre_close_child": {
        "order": ["no_close_child_pre", "close_child_pre"],
        "labels": {
            "no_close_child_pre": "Sin hijo cercano antes del evento",
            "close_child_pre": "Con hijo cercano antes del evento",
        },
    },
    "pre_weekly_child_contact": {
        "order": ["no_weekly_child_contact_pre", "weekly_child_contact_pre"],
        "labels": {
            "no_weekly_child_contact_pre": "Sin contacto semanal con hijos",
            "weekly_child_contact_pre": "Con contacto semanal con hijos",
        },
    },
}
EVENT_TIMES = [-3, -2, -1, 0, 1, 2, 3]
REFERENCE = -1


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def fmt(value: object, digits: int = 3) -> str:
    if pd.isna(value):
        return ""
    try:
        return f"{float(value):.{digits}f}"
    except (TypeError, ValueError):
        return str(value)


def sig(t: object) -> str:
    if pd.isna(t):
        return ""
    a = abs(float(t))
    if a >= 2.58:
        return "***"
    if a >= 1.96:
        return "**"
    if a >= 1.65:
        return "*"
    return ""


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


def estimate_twfe(panel: pd.DataFrame, outcome: str, group_col: str, group_value: str) -> pd.DataFrame:
    is_group_treated = panel[group_col].eq(group_value) & panel["partner_deceased_year"].notna()
    is_never = panel["partner_deceased_year"].isna()
    sample = panel.loc[
        is_group_treated | is_never,
        ["mergeid", "survey_year", "partner_deceased_year", "event_time", "age_int_sq_centered", outcome],
    ].dropna(subset=[outcome, "survey_year"]).copy()
    sample = sample.loc[sample["partner_deceased_year"].isna() | sample["event_time"].between(-3, 3)].copy()

    event_cols = []
    for k in EVENT_TIMES:
        if k == REFERENCE:
            continue
        col = f"event_{k}".replace("-", "m")
        sample[col] = sample["event_time"].eq(k).astype(float)
        if sample[col].sum() > 0:
            event_cols.append(col)

    x_cols = event_cols + ["age_int_sq_centered"]
    model = sample[["mergeid", "survey_year", outcome] + x_cols].dropna().copy()
    if len(model) == 0 or not event_cols:
        return pd.DataFrame()

    demeaned = alternating_demean(model, [outcome] + x_cols, "mergeid", "survey_year", max_iter=12)
    y = demeaned[outcome].to_numpy(dtype=float)
    X = demeaned[x_cols].to_numpy(dtype=float)
    x_names = x_cols.copy()
    keep = np.nanstd(X, axis=0) > 1e-12
    X = X[:, keep]
    x_names = [name for name, flag in zip(x_names, keep) if flag]
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    residual = y - X @ beta
    xtx_inv = np.linalg.pinv(X.T @ X)
    cov = cluster_covariance(X, residual, model["mergeid"], xtx_inv)

    pos = {name: i for i, name in enumerate(x_names)}
    coef = dict(zip(x_names, beta))
    rows = []
    for k in EVENT_TIMES:
        if k == REFERENCE:
            rows.append(
                {
                    "outcome": outcome,
                    "group": group_col,
                    "group_value": group_value,
                    "event_time": k,
                    "coef": 0.0,
                    "se_cluster_person": 0.0,
                    "t_stat": np.nan,
                    "n_obs": int(len(model)),
                    "n_persons": int(model["mergeid"].nunique()),
                    "n_treated_group": int(sample.loc[sample["partner_deceased_year"].notna(), "mergeid"].nunique()),
                }
            )
            continue
        col = f"event_{k}".replace("-", "m")
        if col not in coef:
            continue
        se = float(np.sqrt(max(cov[pos[col], pos[col]], 0.0)))
        b = float(coef[col])
        rows.append(
            {
                "outcome": outcome,
                "group": group_col,
                "group_value": group_value,
                "event_time": k,
                "coef": b,
                "se_cluster_person": se,
                "t_stat": b / se if se > 0 else np.nan,
                "n_obs": int(len(model)),
                "n_persons": int(model["mergeid"].nunique()),
                "n_treated_group": int(sample.loc[sample["partner_deceased_year"].notna(), "mergeid"].nunique()),
            }
        )

    out = pd.DataFrame(rows)
    pre = out.loc[out["event_time"].lt(0) & out["se_cluster_person"].gt(0)]
    if not pre.empty:
        wald = float((pre["coef"] / pre["se_cluster_person"]).pow(2).sum())
        out["pretrend_wald"] = wald
        out["pretrend_df"] = len(pre)
        out["pretrend_p"] = chi2_sf(wald, len(pre))
    return out


def build_summary(results: pd.DataFrame) -> pd.DataFrame:
    focus = results.loc[results["event_time"].isin([0, 1])].copy()
    return focus[
        [
            "group",
            "group_value",
            "outcome",
            "event_time",
            "coef",
            "se_cluster_person",
            "t_stat",
            "pretrend_p",
            "n_treated_group",
            "n_persons",
        ]
    ].sort_values(["group", "group_value", "outcome", "event_time"])


def write_figures(results: pd.DataFrame) -> None:
    FIGS.mkdir(parents=True, exist_ok=True)
    plot = results.rename(columns={"event_time": "event_bin"}).copy()
    plot["event_bin"] = plot["event_bin"].astype(str)
    order = [str(k) for k in EVENT_TIMES]
    for group_col, spec in GROUPS.items():
        for value in spec["order"]:
            sub = plot.loc[plot["group"].eq(group_col) & plot["group_value"].eq(value)].copy()
            for outcome in ["eurod", "log_equiv_household_income", "adl", "casp"]:
                render_svg(
                    sub,
                    outcome,
                    f"{OUTCOME_LABELS[outcome]}: {spec['labels'][value]}",
                    "Exploratory TWFE event study with never-treated controls; window -3/+3; reference t=-1.",
                    FIGS / f"figure_widowhood_children_fast_{group_col}_{value}_{outcome}.svg",
                    order,
                )


def render_html(summary: pd.DataFrame) -> str:
    out = summary.copy()
    out["group_value"] = out.apply(lambda r: GROUPS[r["group"]]["labels"].get(r["group_value"], r["group_value"]), axis=1)
    out["outcome"] = out["outcome"].map(OUTCOME_LABELS)
    for col in ["coef", "se_cluster_person", "t_stat", "pretrend_p"]:
        out[col] = out[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
    table = out.to_html(index=False, escape=False)
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Viudedad: red filial previa</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;margin:38px;line-height:1.45;color:#1f1f1f}}
h1{{font-size:27px}} h2{{font-size:19px;margin-top:30px;border-bottom:1px solid #ddd;padding-bottom:4px}}
table{{border-collapse:collapse;font-size:12px;margin:12px 0 24px;max-width:1150px}} th,td{{border:1px solid #ddd;padding:5px 7px;text-align:right}} th{{background:#f2f2f2}} td:first-child,th:first-child,td:nth-child(2),th:nth-child(2),td:nth-child(3),th:nth-child(3){{text-align:left}}
.box{{background:#f7f7f7;border-left:4px solid #333;padding:12px 14px;max-width:1050px;margin:16px 0}}
</style></head><body>
<h1>Heterogeneidad exploratoria por red filial previa</h1>
<div class="box">Estimador TWFE dinamico con efectos fijos individuales y de ano, controles nunca tratados, ventana -3/+3 y referencia t=-1. Esta salida se usa para decidir si la red filial entra en resultados principales o apendice; no sustituye la especificacion principal Sun-Abraham.</div>
<h2>Resultados t=0 y t=+1</h2>{table}
</body></html>"""


def main() -> None:
    usecols = [
        "mergeid",
        "survey_year",
        "partner_deceased_year",
        "age_int_sq_centered",
        "pre_close_child",
        "pre_weekly_child_contact",
    ] + OUTCOMES
    panel = pd.read_csv(PANEL_PATH, usecols=lambda c: c in usecols)
    for col in ["survey_year", "partner_deceased_year", "age_int_sq_centered"] + OUTCOMES:
        panel[col] = pd.to_numeric(panel[col], errors="coerce")
    panel["event_time"] = panel["survey_year"] - panel["partner_deceased_year"]

    frames = []
    for group_col, spec in GROUPS.items():
        for value in spec["order"]:
            for outcome in OUTCOMES:
                print(f"Estimating {outcome}: {group_col}={value}")
                out = estimate_twfe(panel, outcome, group_col, value)
                if not out.empty:
                    out["estimator"] = "twfe_never_controls_children_fast"
                    frames.append(out)
    results = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    results.to_csv(RESULTS_PATH, index=False)
    summary = build_summary(results)
    summary.to_csv(SUMMARY_PATH, index=False)
    write_figures(results)
    HTML_PATH.write_text(render_html(summary), encoding="utf-8")
    print(f"Wrote {RESULTS_PATH}")
    print(f"Wrote {SUMMARY_PATH}")
    print(f"Wrote {HTML_PATH}")


if __name__ == "__main__":
    main()
