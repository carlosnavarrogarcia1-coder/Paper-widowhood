from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from widowhood_event_study_share import alternating_demean, render_svg


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WIDOW_DIR = PROJECT_ROOT / "viudedad DiD"
FIGS = PROJECT_ROOT / "docs" / "figures"

PANEL_PATH = WIDOW_DIR / "widowhood_panel_preliminar.csv"
WINDOW = (-3, 3)
REFERENCE = -1
EVENT_TIMES = [-3, -2, -1, 0, 1, 2, 3]
ESTIMATED_EVENT_TIMES = [k for k in EVENT_TIMES if k != REFERENCE]

OUTCOMES = [
    "eurod",
    "casp",
    "sphus",
    "log_equiv_household_income",
    "log_household_income",
    "adl",
    "iadl",
]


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
    cols = [
        "mergeid",
        "survey_year",
        "partner_deceased_year",
        "age_int_sq_centered",
        "gender",
    ] + OUTCOMES
    panel = pd.read_csv(PANEL_PATH, usecols=lambda c: c in cols)
    panel["partner_deceased_year"] = pd.to_numeric(panel["partner_deceased_year"], errors="coerce")
    panel["survey_year"] = pd.to_numeric(panel["survey_year"], errors="coerce")
    return panel


def eligible_cohorts(panel: pd.DataFrame) -> list[int]:
    cohorts = sorted(int(x) for x in panel["partner_deceased_year"].dropna().unique())
    min_year = int(panel["survey_year"].min())
    max_year = int(panel["survey_year"].max())
    return [g for g in cohorts if g + WINDOW[0] >= min_year and g + WINDOW[1] <= max_year]


def build_stack(panel: pd.DataFrame, outcome: str, cohorts: list[int]) -> pd.DataFrame:
    pieces = []
    keep_cols = ["mergeid", "survey_year", "partner_deceased_year", "age_int_sq_centered", outcome]
    base = panel[keep_cols].dropna(subset=[outcome, "survey_year"]).copy()
    for cohort in cohorts:
        lo = cohort + WINDOW[0]
        hi = cohort + WINDOW[1]
        in_window = base["survey_year"].between(lo, hi)
        treated = base["partner_deceased_year"].eq(cohort)
        clean_control = base["partner_deceased_year"].isna() | base["partner_deceased_year"].gt(hi)
        sub = base.loc[in_window & (treated | clean_control)].copy()
        if sub.empty or not treated.loc[sub.index].any():
            continue
        sub["stack"] = cohort
        sub["treated_stack"] = treated.loc[sub.index].astype("int8")
        sub["event_time_stack"] = (sub["survey_year"] - cohort).astype("int16")
        pieces.append(sub)
    if not pieces:
        return pd.DataFrame()
    return pd.concat(pieces, ignore_index=True)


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


def estimate_outcome(panel: pd.DataFrame, outcome: str, cohorts: list[int]) -> tuple[list[dict[str, object]], pd.DataFrame]:
    stack = build_stack(panel, outcome, cohorts)
    if stack.empty:
        return [], pd.DataFrame()

    for k in ESTIMATED_EVENT_TIMES:
        stack[f"event_{k}"] = (stack["treated_stack"].eq(1) & stack["event_time_stack"].eq(k)).astype(float)

    stack["person_stack"] = stack["mergeid"].astype(str) + "::" + stack["stack"].astype(str)
    stack["year_stack"] = stack["survey_year"].astype(str) + "::" + stack["stack"].astype(str)

    x_cols = [f"event_{k}" for k in ESTIMATED_EVENT_TIMES] + ["age_int_sq_centered"]
    model = stack[["mergeid", "person_stack", "year_stack", outcome] + x_cols].dropna().copy()
    demeaned = alternating_demean(model, [outcome] + x_cols, "person_stack", "year_stack", max_iter=12)
    y = demeaned[outcome].to_numpy(dtype=float)
    X = demeaned[x_cols].to_numpy(dtype=float)
    x_names = x_cols.copy()

    keep = np.nanstd(X, axis=0) > 1e-12
    X = X[:, keep]
    x_names = [name for name, flag in zip(x_names, keep) if flag]
    if X.size == 0:
        return [], pd.DataFrame()

    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    residual = y - X @ beta
    xtx_inv = np.linalg.pinv(X.T @ X)
    cov = cluster_covariance(X, residual, model["mergeid"], xtx_inv)

    pre_positions = [i for i, name in enumerate(x_names) if name.startswith("event_") and int(name.removeprefix("event_")) < 0]
    pretrend_wald = np.nan
    pretrend_p = np.nan
    if pre_positions:
        b_pre = beta[pre_positions]
        cov_pre = cov[np.ix_(pre_positions, pre_positions)]
        pretrend_wald = float(b_pre.T @ np.linalg.pinv(cov_pre) @ b_pre)
        pretrend_p = chi2_sf(pretrend_wald, len(pre_positions))

    rows = []
    for i, (name, b) in enumerate(zip(x_names, beta)):
        if not name.startswith("event_"):
            continue
        event_time = int(name.removeprefix("event_"))
        se = float(np.sqrt(max(cov[i, i], 0.0)))
        rows.append(
            {
                "estimator": "stacked_did",
                "outcome": outcome,
                "event_time": event_time,
                "reference": REFERENCE,
                "coef": float(b),
                "se_cluster_person": se,
                "t_stat": float(b / se) if se > 0 else np.nan,
                "n_obs_stacked": int(len(model)),
                "n_persons": int(model["mergeid"].nunique()),
                "n_stacks": int(model["year_stack"].str.split("::").str[-1].nunique()),
                "pretrend_wald": pretrend_wald,
                "pretrend_df": len(pre_positions),
                "pretrend_p": pretrend_p,
            }
        )

    diagnostics = (
        stack.groupby("stack")
        .agg(
            n_obs=("mergeid", "size"),
            n_treated_persons=("mergeid", lambda s: stack.loc[s.index, "treated_stack"].groupby(s).max().sum()),
            n_control_persons=("mergeid", lambda s: stack.loc[s.index & stack["treated_stack"].eq(0), "mergeid"].nunique() if False else np.nan),
        )
        .reset_index()
    )
    return rows, diagnostics


def make_diagnostics(panel: pd.DataFrame, cohorts: list[int]) -> pd.DataFrame:
    rows = []
    for cohort in cohorts:
        lo = cohort + WINDOW[0]
        hi = cohort + WINDOW[1]
        in_window = panel["survey_year"].between(lo, hi)
        treated = panel["partner_deceased_year"].eq(cohort)
        clean_control = panel["partner_deceased_year"].isna() | panel["partner_deceased_year"].gt(hi)
        sub = panel.loc[in_window & (treated | clean_control)]
        rows.append(
            {
                "cohort": cohort,
                "n_obs": int(len(sub)),
                "n_treated_persons": int(sub.loc[treated.loc[sub.index], "mergeid"].nunique()),
                "n_control_persons": int(sub.loc[clean_control.loc[sub.index], "mergeid"].nunique()),
                "min_year": int(lo),
                "max_year": int(hi),
            }
        )
    return pd.DataFrame(rows)


def write_figures(results: pd.DataFrame) -> None:
    plot = results.rename(columns={"event_time": "event_bin"}).copy()
    plot["event_bin"] = plot["event_bin"].astype(str)
    order = ["-3", "-2", "0", "1", "2", "3"]
    subtitle = "Stacked DiD, cohort-specific stacks; individual-by-stack FE, year-by-stack FE, age-squared control; reference: -1."
    for outcome, title in [
        ("eurod", "Stacked DiD: depressive symptoms"),
        ("casp", "Stacked DiD: quality of life"),
        ("sphus", "Stacked DiD: self-rated health"),
        ("log_equiv_household_income", "Stacked DiD: equivalized household income"),
        ("adl", "Stacked DiD: ADL limitations"),
        ("iadl", "Stacked DiD: IADL limitations"),
    ]:
        render_svg(plot, outcome, title, subtitle, FIGS / f"figure_widowhood_stacked_{outcome}.svg", order)


def estimate_by_sex(panel: pd.DataFrame, cohorts: list[int]) -> pd.DataFrame:
    frames = []
    for gender, label in [(1, "male"), (2, "female")]:
        sub = panel.loc[panel["gender"].eq(gender)].copy()
        rows = []
        for outcome in OUTCOMES:
            result_rows, _ = estimate_outcome(sub, outcome, cohorts)
            for row in result_rows:
                row["sex"] = label
                row["estimator"] = "stacked_did_by_sex"
            rows.extend(result_rows)
            print(f"Estimated {outcome} for {label}: {len(result_rows)} coefficients")
        frames.append(pd.DataFrame(rows))
    return pd.concat(frames, ignore_index=True)


def write_sex_figures(results: pd.DataFrame) -> None:
    plot = results.rename(columns={"event_time": "event_bin"}).copy()
    plot["event_bin"] = plot["event_bin"].astype(str)
    order = ["-3", "-2", "0", "1", "2", "3"]
    subtitle = "Stacked DiD by sex; individual-by-stack FE, year-by-stack FE, age-squared control; reference: -1."
    for sex in ["female", "male"]:
        sub = plot.loc[plot["sex"].eq(sex)].copy()
        for outcome, title in [
            ("eurod", "depressive symptoms"),
            ("casp", "quality of life"),
            ("log_equiv_household_income", "equivalized household income"),
            ("adl", "ADL limitations"),
            ("iadl", "IADL limitations"),
        ]:
            render_svg(sub, outcome, f"Stacked DiD: {title}, {sex}", subtitle, FIGS / f"figure_widowhood_stacked_{outcome}_{sex}.svg", order)


def render_sex_html(results: pd.DataFrame) -> str:
    focus = results.loc[results["event_time"].isin([0, 1])].copy()
    for col in ["coef", "se_cluster_person", "t_stat", "pretrend_p"]:
        focus[col] = focus[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
    table = focus[["sex", "outcome", "event_time", "coef", "se_cluster_person", "t_stat", "n_persons", "pretrend_p"]].to_html(index=False, escape=False)
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Stacked DiD por sexo</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;margin:38px;line-height:1.45;color:#1f1f1f}}
h1{{font-size:26px}} h2{{font-size:18px;margin-top:28px;border-bottom:1px solid #ddd;padding-bottom:4px}}
table{{border-collapse:collapse;font-size:12px;margin:12px 0 22px 0}} th,td{{border:1px solid #ddd;padding:5px 7px;text-align:right}} th{{background:#f2f2f2}} td:first-child,th:first-child,td:nth-child(2),th:nth-child(2){{text-align:left}}
.box{{background:#f7f7f7;border-left:4px solid #333;padding:12px 14px;max-width:1000px}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;max-width:1150px}} img{{width:100%;border:1px solid #ddd}} figure{{margin:0 0 18px 0}} figcaption{{font-size:12px;color:#555}}
</style></head><body>
<h1>Viudedad y resultados por sexo: stacked DiD</h1>
<div class="box"><strong>Lectura.</strong> Esta salida estima el stacked DiD por separado para hombres y mujeres. Permite comprobar si los efectos mentales, funcionales y materiales son simetricos o si se concentran en un grupo.</div>
<h2>Resultados evento 0 y +1</h2>
{table}
<h2>Figuras por sexo</h2>
<div class="grid">
<figure><img src="figures/figure_widowhood_stacked_eurod_female.svg"><figcaption>EURO-D, mujeres.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_eurod_male.svg"><figcaption>EURO-D, hombres.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_casp_female.svg"><figcaption>CASP, mujeres.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_casp_male.svg"><figcaption>CASP, hombres.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_log_equiv_household_income_female.svg"><figcaption>Ingreso equivalizado, mujeres.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_log_equiv_household_income_male.svg"><figcaption>Ingreso equivalizado, hombres.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_iadl_female.svg"><figcaption>IADL, mujeres.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_iadl_male.svg"><figcaption>IADL, hombres.</figcaption></figure>
</div>
</body></html>"""


def render_html(results: pd.DataFrame, diagnostics: pd.DataFrame) -> str:
    focus = results.loc[results["event_time"].isin([0, 1])].copy()
    for col in ["coef", "se_cluster_person", "t_stat", "pretrend_p"]:
        focus[col] = focus[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
    table = focus[["outcome", "event_time", "coef", "se_cluster_person", "t_stat", "n_obs_stacked", "n_persons", "n_stacks", "pretrend_p"]].to_html(index=False, escape=False)
    pre = results[["outcome", "pretrend_wald", "pretrend_df", "pretrend_p"]].drop_duplicates().copy()
    for col in ["pretrend_wald", "pretrend_p"]:
        pre[col] = pre[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
    pre_table = pre.to_html(index=False, escape=False)
    diag_table = diagnostics.describe().round(2).to_html()
    return f"""<!doctype html>
<html lang="es">
<head><meta charset="utf-8"><title>Stacked DiD viudedad</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;margin:38px;line-height:1.45;color:#1f1f1f}}
h1{{font-size:26px}} h2{{font-size:18px;margin-top:28px;border-bottom:1px solid #ddd;padding-bottom:4px}}
table{{border-collapse:collapse;font-size:12px;margin:12px 0 22px 0}} th,td{{border:1px solid #ddd;padding:5px 7px;text-align:right}} th{{background:#f2f2f2}} td:first-child,th:first-child{{text-align:left}}
.box{{background:#f7f7f7;border-left:4px solid #333;padding:12px 14px;max-width:1000px}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;max-width:1150px}} img{{width:100%;border:1px solid #ddd}} figure{{margin:0 0 18px 0}} figcaption{{font-size:12px;color:#555}}
</style></head>
<body>
<h1>Modelo Stacked DiD para viudedad</h1>
<div class="box"><strong>Elección del estimador.</strong> Uso stacked DiD porque crea comparaciones limpias por cohorte de fallecimiento: cada stack compara personas cuya pareja muere en el año g con controles que aún no han sido tratados dentro de la ventana o que nunca son tratados. Esto evita que cohortes ya viudas actúen como controles de cohortes tratadas más tarde, un problema típico del TWFE.</div>
<h2>Especificación</h2>
<p>Ventana [-3,+3], referencia -1. Cada stack tiene efectos fijos individuo-por-stack y año-por-stack, más control cuadrático de edad. Los errores estándar se agrupan por persona.</p>
<h2>Resultados principales</h2>
{table}
<h2>Diagnóstico de pre-eventos</h2>
{pre_table}
<h2>Figuras</h2>
<div class="grid">
<figure><img src="figures/figure_widowhood_stacked_eurod.svg"><figcaption>EURO-D.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_casp.svg"><figcaption>CASP.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_sphus.svg"><figcaption>Salud autopercibida.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_log_equiv_household_income.svg"><figcaption>Ingreso equivalizado.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_adl.svg"><figcaption>ADL.</figcaption></figure>
<figure><img src="figures/figure_widowhood_stacked_iadl.svg"><figcaption>IADL.</figcaption></figure>
</div>
<h2>Diagnóstico de stacks</h2>
{diag_table}
<h2>Comentario</h2>
<p>Si los resultados principales sobreviven en este estimador, la evidencia es más defendible para un paper Q1 que con TWFE simple. La interpretación final debe priorizar los outcomes con efecto estable y pre-eventos razonables.</p>
</body></html>"""


def main() -> None:
    panel = load_panel()
    cohorts = eligible_cohorts(panel)
    all_rows = []
    for outcome in OUTCOMES:
        rows, _ = estimate_outcome(panel, outcome, cohorts)
        all_rows.extend(rows)
        print(f"Estimated {outcome}: {len(rows)} coefficients")
    results = pd.DataFrame(all_rows)
    diagnostics = make_diagnostics(panel, cohorts)
    results.to_csv(WIDOW_DIR / "widowhood_stacked_did_results.csv", index=False)
    diagnostics.to_csv(WIDOW_DIR / "widowhood_stacked_did_stack_diagnostics.csv", index=False)
    write_figures(results)
    (PROJECT_ROOT / "docs" / "widowhood_stacked_did_summary_es.html").write_text(render_html(results, diagnostics), encoding="utf-8")
    sex_results = estimate_by_sex(panel, cohorts)
    sex_results.to_csv(WIDOW_DIR / "widowhood_stacked_did_by_sex_results.csv", index=False)
    write_sex_figures(sex_results)
    (PROJECT_ROOT / "docs" / "widowhood_stacked_did_by_sex_es.html").write_text(render_sex_html(sex_results), encoding="utf-8")
    print(f"Wrote {WIDOW_DIR / 'widowhood_stacked_did_results.csv'}")
    print(f"Wrote {PROJECT_ROOT / 'docs' / 'widowhood_stacked_did_summary_es.html'}")
    print(f"Wrote {WIDOW_DIR / 'widowhood_stacked_did_by_sex_results.csv'}")
    print(f"Wrote {PROJECT_ROOT / 'docs' / 'widowhood_stacked_did_by_sex_es.html'}")


if __name__ == "__main__":
    main()
