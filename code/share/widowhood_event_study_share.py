from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from construir_panel_analitico_share import WAVES, read_module

try:
    from scipy.stats import chi2
except ImportError:  # pragma: no cover
    chi2 = None


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
WIDOW_DIR = PROJECT_ROOT / "viudedad DiD"
FIGS = PROJECT_ROOT / "docs" / "figures"

ANALYTIC_PATH = OUT / "share_panel_analitico.csv"
CONSOLIDATED_PATH = OUT / "share_consolidada.csv"


EVENT_BINS = ["<=-6", "-5", "-4", "-3", "-2", "-1", "0", "1", "2+"]
REFERENCE_BIN = "-1"
CLEAN_EVENT_BINS = ["-5", "-4", "-3", "-2", "-1", "0", "1", "2", "3", "4", "5"]
CLEAN_WINDOW = (-5, 5)

OUTCOMES = [
    "eurod",
    "loneliness",
    "casp",
    "adl",
    "iadl",
    "sphus",
    "formal_home_care",
    "any_formal_care",
    "nursing_home_12m",
    "log_household_income",
    "log_equiv_household_income",
    "asinh_net_worth",
    "ends_meet_difficulty",
    "material_difficulty",
]

HEADLINE_OUTCOMES = ["eurod", "casp", "sphus", "log_household_income", "log_equiv_household_income", "adl", "iadl"]


def chi2_sf(value: float, df: int) -> float:
    if not np.isfinite(value) or df <= 0:
        return np.nan
    if chi2 is not None:
        return float(chi2.sf(value, df))
    z = value / 2.0
    if df % 2 == 0:
        m = df // 2
        return float(math.exp(-z) * sum((z**j) / math.factorial(j) for j in range(m)))
    target = df / 2.0
    q = math.erfc(math.sqrt(z))
    a = 0.5
    while a < target:
        q += (z**a) * math.exp(-z) / math.gamma(a + 1.0)
        a += 1.0
    return float(min(max(q, 0.0), 1.0))


def _as_valid_year(series: pd.Series) -> pd.Series:
    ser = pd.to_numeric(series, errors="coerce")
    ser = ser.where(ser >= 0)
    return ser


def build_partner_lookup(consolidated: pd.DataFrame) -> pd.DataFrame:
    partner = consolidated[["mergeid", "deceased_year", "deceased_month"]].copy()
    partner["deceased_year"] = _as_valid_year(partner["deceased_year"])
    partner["deceased_month"] = _as_valid_year(partner["deceased_month"])
    partner = partner.sort_values(["mergeid", "deceased_year", "deceased_month"])

    def first_valid(series: pd.Series):
        valid = series.dropna()
        if valid.empty:
            return np.nan
        return valid.iloc[0]

    partner = (
        partner.groupby("mergeid", as_index=False)
        .agg(partner_deceased_year=("deceased_year", first_valid), partner_deceased_month=("deceased_month", first_valid))
    )
    return partner


def build_respondent_partner_death_lookup(consolidated: pd.DataFrame) -> pd.DataFrame:
    pairs = consolidated[["mergeid", "wave", "mergeidp"]].dropna(subset=["mergeidp"]).copy()
    partner_lookup = build_partner_lookup(consolidated)
    pairs = pairs.merge(partner_lookup, left_on="mergeidp", right_on="mergeid", how="left", suffixes=("", "_partner"))
    pairs = pairs.rename(columns={"mergeid_partner": "partner_mergeid"})
    pairs = pairs.dropna(subset=["partner_deceased_year"]).copy()
    pairs["partner_deceased_month"] = pairs["partner_deceased_month"].fillna(6)
    pairs = pairs.sort_values(["mergeid", "partner_deceased_year", "partner_deceased_month", "wave"])
    pairs = pairs.drop_duplicates("mergeid", keep="first")
    return pairs[["mergeid", "partner_mergeid", "partner_deceased_year", "partner_deceased_month"]]


def build_material_panel() -> pd.DataFrame:
    frames = []
    for wave in WAVES:
        imp = read_module(wave, "gv_imputations", ["mergeid", "thinc", "hnetw", "aftrec", "aftgiv"])
        if imp.empty:
            continue
        out = imp[["mergeid", "wave"]].copy()
        if "thinc" in imp:
            out["household_income"] = pd.to_numeric(imp["thinc"], errors="coerce").where(lambda s: s >= 0)
        if "hnetw" in imp:
            out["net_worth"] = pd.to_numeric(imp["hnetw"], errors="coerce")
        if "aftrec" in imp:
            out["financial_transfer_received"] = pd.to_numeric(imp["aftrec"], errors="coerce").where(lambda s: s >= 0)
        if "aftgiv" in imp:
            out["financial_transfer_given"] = pd.to_numeric(imp["aftgiv"], errors="coerce").where(lambda s: s >= 0)
        frames.append(out)

    if not frames:
        material = pd.DataFrame(columns=["mergeid", "wave"])
    else:
        material = pd.concat(frames, ignore_index=True)
        material = material.drop_duplicates(["mergeid", "wave"])

    co_frames = []
    for wave in WAVES:
        co = read_module(wave, "co", ["mergeid", "co007_"])
        if co.empty or "co007_" not in co:
            continue
        out = co[["mergeid", "wave"]].copy()
        code = pd.to_numeric(co["co007_"], errors="coerce").where(lambda s: s > 0)
        out["ends_meet_difficulty"] = 5 - code
        out["material_difficulty"] = code.le(2).astype("float").where(code.notna())
        co_frames.append(out)

    if co_frames:
        material = material.merge(pd.concat(co_frames, ignore_index=True), on=["mergeid", "wave"], how="outer")

    return material


def build_panel() -> pd.DataFrame:
    panel = pd.read_csv(ANALYTIC_PATH)
    consolidated = pd.read_csv(CONSOLIDATED_PATH, usecols=["mergeid", "wave", "mergeidp", "deceased_year", "deceased_month"])
    consolidated = consolidated.drop_duplicates(["mergeid", "wave"]).copy()

    panel = panel.merge(consolidated[["mergeid", "wave", "mergeidp"]], on=["mergeid", "wave"], how="left")
    respondent_partner_lookup = build_respondent_partner_death_lookup(consolidated)
    panel = panel.merge(respondent_partner_lookup, on="mergeid", how="left")
    panel["event_time_years"] = panel["survey_year"] - panel["partner_deceased_year"]
    panel["ever_widowed"] = panel["partner_deceased_year"].notna().astype("int8")

    material = build_material_panel()
    panel = panel.merge(material, on=["mergeid", "wave"], how="left")
    panel["log_household_income"] = np.log1p(panel["household_income"])
    panel["equiv_household_income"] = panel["household_income"] / np.sqrt(panel["hhsize"].where(panel["hhsize"] > 0))
    panel["log_equiv_household_income"] = np.log1p(panel["equiv_household_income"])
    panel["asinh_net_worth"] = np.arcsinh(panel["net_worth"])
    panel["asinh_financial_transfer_received"] = np.arcsinh(panel["financial_transfer_received"])
    panel["asinh_financial_transfer_given"] = np.arcsinh(panel["financial_transfer_given"])

    # event bins for a TWFE-style event study
    et = panel["event_time_years"]
    event_bin = pd.Series(index=panel.index, dtype="object")
    event_bin.loc[et.le(-6)] = "<=-6"
    event_bin.loc[et.eq(-5)] = "-5"
    event_bin.loc[et.eq(-4)] = "-4"
    event_bin.loc[et.eq(-3)] = "-3"
    event_bin.loc[et.eq(-2)] = "-2"
    event_bin.loc[et.eq(-1)] = "-1"
    event_bin.loc[et.eq(0)] = "0"
    event_bin.loc[et.eq(1)] = "1"
    event_bin.loc[et.ge(2)] = "2+"

    # never-widowed / missing partner death info act as the control group
    event_bin = event_bin.fillna("never")
    panel["event_bin"] = pd.Categorical(
        event_bin,
        categories=["never"] + EVENT_BINS,
        ordered=True,
    )

    clean_bin = panel["event_time_years"].where(panel["event_time_years"].between(*CLEAN_WINDOW))
    panel["event_bin_clean"] = pd.Categorical(
        clean_bin.astype("Int64").astype(str).replace("<NA>", "never"),
        categories=["never"] + CLEAN_EVENT_BINS,
        ordered=True,
    )
    panel["age_int_sq_centered"] = (panel["age_int"] - panel["age_int"].mean()) ** 2
    return panel


def _subtract_group_means(arr: np.ndarray, codes: np.ndarray, n_groups: int) -> np.ndarray:
    out = arr.copy()
    counts = np.bincount(codes, minlength=n_groups).astype(float)
    counts[counts == 0] = 1.0
    if out.ndim == 1:
        sums = np.bincount(codes, weights=out, minlength=n_groups)
        out = out - (sums[codes] / counts[codes])
        return out
    for j in range(out.shape[1]):
        sums = np.bincount(codes, weights=out[:, j], minlength=n_groups)
        out[:, j] = out[:, j] - (sums[codes] / counts[codes])
    return out


def alternating_demean(df: pd.DataFrame, cols: list[str], person_col: str, time_col: str, max_iter: int = 12) -> pd.DataFrame:
    arr = df[cols].astype(float).to_numpy(copy=True)
    person_codes, _ = pd.factorize(df[person_col], sort=False)
    time_codes, _ = pd.factorize(df[time_col], sort=False)
    n_persons = int(person_codes.max()) + 1
    n_times = int(time_codes.max()) + 1
    for _ in range(max_iter):
        arr = _subtract_group_means(arr, person_codes, n_persons)
        arr = _subtract_group_means(arr, time_codes, n_times)
    return pd.DataFrame(arr, columns=cols, index=df.index)


def twfe_event_study(
    panel: pd.DataFrame,
    outcome: str,
    event_col: str = "event_bin",
    event_bins: list[str] | None = None,
    reference_bin: str = REFERENCE_BIN,
    control_cols: list[str] | None = None,
    sample_name: str = "baseline",
) -> dict[str, object]:
    event_bins = event_bins or EVENT_BINS
    control_cols = control_cols or []
    cols = ["mergeid", "survey_year", event_col, outcome] + control_cols
    sub = panel[cols].dropna(subset=[outcome]).copy()
    if sub.empty:
        return {"outcome": outcome, "n_obs": 0, "n_persons": 0, "rows": []}

    sub[event_col] = sub[event_col].astype(str)
    # keep only rows with the categories we need
    kept = ["never"] + [b for b in event_bins if b != reference_bin]
    sub = sub[sub[event_col].isin(kept)].copy()
    if sub.empty:
        return {"outcome": outcome, "n_obs": 0, "n_persons": 0, "rows": []}

    dummies = pd.get_dummies(sub[event_col], prefix="bin", dtype=float)
    event_cols = [f"bin_{b}" for b in event_bins if b != reference_bin]
    for c in event_cols:
        if c not in dummies.columns:
            dummies[c] = 0.0
    x = dummies[event_cols].copy()
    for control_col in control_cols:
        x[control_col] = pd.to_numeric(sub[control_col], errors="coerce")

    model_df = pd.concat([sub[["mergeid", "survey_year", outcome]], x], axis=1)
    yx_cols = [outcome] + list(x.columns)
    model_df = model_df.dropna(subset=yx_cols).copy()
    sub = sub.loc[model_df.index].copy()
    demeaned = alternating_demean(model_df, yx_cols, "mergeid", "survey_year")
    y = demeaned[outcome].to_numpy(dtype=float)
    X = demeaned[list(x.columns)].to_numpy(dtype=float)
    x_names = list(x.columns)
    keep_mask = np.nanstd(X, axis=0) > 1e-12
    X = X[:, keep_mask]
    x_names = [n for n, keep in zip(x_names, keep_mask) if keep]
    if X.size == 0:
        return {"outcome": outcome, "n_obs": len(sub), "n_persons": sub["mergeid"].nunique(), "rows": []}

    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    xtx_inv = np.linalg.pinv(X.T @ X)

    # cluster by person
    meat = np.zeros((X.shape[1], X.shape[1]))
    person_codes, _ = pd.factorize(sub["mergeid"], sort=False)
    order = np.argsort(person_codes, kind="stable")
    codes_sorted = person_codes[order]
    boundaries = np.flatnonzero(np.r_[True, codes_sorted[1:] != codes_sorted[:-1], True])
    for start, end in zip(boundaries[:-1], boundaries[1:]):
        pos = order[start:end]
        xg = X[pos, :]
        ug = resid[pos]
        score = xg.T @ ug
        meat += np.outer(score, score)

    cov = xtx_inv @ meat @ xtx_inv
    pre_positions = []
    for idx, name in enumerate(x_names):
        if name not in event_cols:
            continue
        event_label = name.removeprefix("bin_")
        try:
            is_pre = int(event_label) < 0 and event_label != reference_bin
        except ValueError:
            is_pre = event_label.startswith("<=")
        if is_pre:
            pre_positions.append(idx)
    pretrend_wald = np.nan
    pretrend_df = len(pre_positions)
    pretrend_p = np.nan
    if pre_positions:
        b_pre = beta[pre_positions]
        cov_pre = cov[np.ix_(pre_positions, pre_positions)]
        pretrend_wald = float(b_pre.T @ np.linalg.pinv(cov_pre) @ b_pre)
        pretrend_p = chi2_sf(pretrend_wald, pretrend_df)

    rows = []
    for name, b, i in zip(x_names, beta, range(len(beta))):
        if name not in event_cols:
            continue
        se = float(np.sqrt(max(cov[i, i], 0.0)))
        event_bin = name.removeprefix("bin_")
        rows.append(
            {
                "sample": sample_name,
                "outcome": outcome,
                "event_bin": event_bin,
                "reference_bin": reference_bin,
                "coef": float(b),
                "se_cluster_person": se,
                "t_stat": float(b / se) if se > 0 else np.nan,
                "n_obs": int(len(sub)),
                "n_persons": int(sub["mergeid"].nunique()),
                "pretrend_wald": pretrend_wald,
                "pretrend_df": pretrend_df,
                "pretrend_p": pretrend_p,
            }
        )

    return {
        "outcome": outcome,
        "n_obs": int(len(sub)),
        "n_persons": int(sub["mergeid"].nunique()),
        "rows": rows,
    }


def estimate_all(panel: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for outcome in OUTCOMES:
        if outcome not in panel.columns:
            continue
        result = twfe_event_study(panel, outcome)
        rows.extend(result["rows"])
    return pd.DataFrame(rows)


def event_bins_for_window(window: tuple[int, int]) -> list[str]:
    return [str(i) for i in range(window[0], window[1] + 1)]


def estimate_clean_window(
    panel: pd.DataFrame,
    window: tuple[int, int] = CLEAN_WINDOW,
    outcomes: list[str] | None = None,
    sample_name: str | None = None,
) -> pd.DataFrame:
    rows = []
    clean = panel.loc[panel["event_time_years"].between(*window)].copy()
    event_bins = event_bins_for_window(window)
    outcomes = outcomes or OUTCOMES
    sample_name = sample_name or f"widowed_only_window_{window[0]}_{window[1]}_age_sq"
    for outcome in outcomes:
        if outcome not in clean.columns:
            continue
        result = twfe_event_study(
            clean,
            outcome,
            event_col="event_bin_clean",
            event_bins=event_bins,
            reference_bin=REFERENCE_BIN,
            control_cols=["age_int_sq_centered"],
            sample_name=sample_name,
        )
        rows.extend(result["rows"])
    return pd.DataFrame(rows)


def estimate_window_robustness(panel: pd.DataFrame) -> pd.DataFrame:
    frames = []
    for window in [(-5, 5), (-4, 4), (-3, 3)]:
        frames.append(
            estimate_clean_window(
                panel,
                window=window,
                outcomes=HEADLINE_OUTCOMES,
                sample_name=f"window_{window[0]}_{window[1]}",
            )
        )
    return pd.concat(frames, ignore_index=True)


def estimate_sex_heterogeneity(panel: pd.DataFrame) -> pd.DataFrame:
    frames = []
    labels = {1: "male", 2: "female"}
    for gender, label in labels.items():
        sub = panel.loc[panel["gender"].eq(gender)].copy()
        frames.append(
            estimate_clean_window(
                sub,
                window=CLEAN_WINDOW,
                outcomes=HEADLINE_OUTCOMES,
                sample_name=f"{label}_window_-5_5",
            )
        )
    return pd.concat(frames, ignore_index=True)


def build_compact_table(results: pd.DataFrame) -> pd.DataFrame:
    focus_outcomes = [
        "eurod",
        "casp",
        "loneliness",
        "sphus",
        "adl",
        "iadl",
        "log_household_income",
        "log_equiv_household_income",
        "asinh_net_worth",
        "ends_meet_difficulty",
        "material_difficulty",
        "formal_home_care",
        "any_formal_care",
    ]
    focus_bins = ["-5", "-4", "-3", "-2", "0", "1", "2", "3", "4", "5"]
    cols = ["sample", "outcome", "event_bin", "coef", "se_cluster_person", "t_stat", "n_obs", "n_persons"]
    table = results.loc[results["outcome"].isin(focus_outcomes) & results["event_bin"].isin(focus_bins), cols].copy()
    table["event_bin"] = pd.Categorical(table["event_bin"], categories=focus_bins, ordered=True)
    table["outcome"] = pd.Categorical(table["outcome"], categories=focus_outcomes, ordered=True)
    return table.sort_values(["outcome", "event_bin"]).reset_index(drop=True)


def build_robustness_summary(window_results: pd.DataFrame, sex_results: pd.DataFrame) -> pd.DataFrame:
    focus_bins = ["0", "1"]
    cols = ["sample", "outcome", "event_bin", "coef", "se_cluster_person", "t_stat", "n_obs", "n_persons", "pretrend_wald", "pretrend_df", "pretrend_p"]
    combined = pd.concat([window_results, sex_results], ignore_index=True)
    table = combined.loc[combined["event_bin"].astype(str).isin(focus_bins), cols].copy()
    return table.sort_values(["outcome", "sample", "event_bin"]).reset_index(drop=True)


def render_robustness_memo(window_results: pd.DataFrame, sex_results: pd.DataFrame, summary: pd.DataFrame) -> str:
    pretrend = (
        window_results[["sample", "outcome", "pretrend_wald", "pretrend_df", "pretrend_p"]]
        .drop_duplicates()
        .sort_values(["outcome", "sample"])
    )
    income = summary.loc[summary["outcome"].isin(["log_household_income", "log_equiv_household_income"])]
    sex_post = summary.loc[summary["sample"].isin(["male_window_-5_5", "female_window_-5_5"])]
    lines = [
        "# Widowhood DiD: robustness checks",
        "",
        "Checks implemented: event windows -5/+5, -4/+4 and -3/+3; sex-specific estimates; raw and equivalized household income; and Wald diagnostics for pre-event coefficients.",
        "",
        "## Window robustness: event 0 and +1",
        "",
        summary.loc[summary["sample"].str.startswith("window_"), ["sample", "outcome", "event_bin", "coef", "se_cluster_person", "t_stat", "n_obs", "n_persons"]].to_string(index=False, float_format=lambda x: f"{x:.3f}"),
        "",
        "## Pre-event Wald diagnostics",
        "",
        pretrend.to_string(index=False, float_format=lambda x: f"{x:.3f}"),
        "",
        "## Raw versus equivalized income",
        "",
        income[["sample", "outcome", "event_bin", "coef", "se_cluster_person", "t_stat"]].to_string(index=False, float_format=lambda x: f"{x:.3f}"),
        "",
        "## Sex heterogeneity",
        "",
        sex_post[["sample", "outcome", "event_bin", "coef", "se_cluster_person", "t_stat", "n_obs", "n_persons"]].to_string(index=False, float_format=lambda x: f"{x:.3f}"),
    ]
    return "\n".join(lines)


def render_clean_memo(results: pd.DataFrame, table: pd.DataFrame) -> str:
    post = table.loc[table["event_bin"].astype(str).isin(["0", "1", "2"])]
    pre = table.loc[table["event_bin"].astype(str).isin(["-5", "-4", "-3", "-2"])]
    lines = [
        "# Widowhood DiD: clean window specification",
        "",
        "Specification: individuals ever linked to a partner death, event window -5 to +5, individual FE, survey-year FE, clustered SE by person, and a centered age-squared control. Reference period is event year -1.",
        "",
        "## Estimation sample",
        "",
        f"- Outcomes estimated: {results['outcome'].nunique()}",
        f"- Event coefficients per outcome: {results['event_bin'].nunique()}",
        f"- Main sample label: {results['sample'].iloc[0] if not results.empty else 'n/a'}",
        "",
        "## Main post-event coefficients",
        "",
        post[["outcome", "event_bin", "coef", "se_cluster_person", "t_stat", "n_obs", "n_persons"]].to_string(index=False, float_format=lambda x: f"{x:.3f}"),
        "",
        "## Pre-event diagnostic",
        "",
        "Large or systematic pre-event coefficients indicate that the event-study path should still be interpreted cautiously.",
        "",
        pre[["outcome", "event_bin", "coef", "se_cluster_person", "t_stat"]].to_string(index=False, float_format=lambda x: f"{x:.3f}"),
    ]
    return "\n".join(lines)


def summarize_panel(panel: pd.DataFrame) -> str:
    linked = panel[panel["partner_deceased_year"].notna()].copy()
    ever = linked.groupby("mergeid")["event_time_years"].max().notna().sum()
    treated_people = linked.loc[linked["partner_deceased_year"].notna(), "mergeid"].nunique()
    lines = [
        "# Widowhood DiD: preliminary build",
        "",
        f"- Panel rows: {len(panel):,}",
        f"- Linked respondent-person waves with partner death info: {len(linked):,}",
        f"- Unique respondents with linked partner death info: {treated_people:,}",
        f"- Unique persons ever observed in the widowhood panel: {panel['mergeid'].nunique():,}",
        "",
        "## Event-time support",
        "",
        panel.loc[panel["partner_deceased_year"].notna(), "event_time_years"].value_counts(dropna=True).sort_index().to_string(),
        "",
        "## Sample composition",
        "",
        panel["gender"].value_counts(dropna=False).sort_index().to_string(),
    ]
    return "\n".join(lines)


def render_svg(results: pd.DataFrame, outcome: str, title: str, subtitle: str, out_path: Path, order: list[str] | None = None) -> None:
    sub = results[results["outcome"].eq(outcome)].copy()
    order = order or ["<=-6", "-5", "-4", "-3", "-2", "0", "1", "2+"]
    sub = sub[sub["event_bin"].isin(order)].copy()
    if sub.empty:
        return
    if "-1" in order and "-1" not in sub["event_bin"].astype(str).tolist():
        ref = {col: np.nan for col in sub.columns}
        ref.update(
            {
                "outcome": outcome,
                "event_bin": "-1",
                "coef": 0.0,
                "se_cluster_person": 0.0,
                "t_stat": np.nan,
            }
        )
        sub = pd.concat([sub, pd.DataFrame([ref])], ignore_index=True)
    sub["event_bin"] = pd.Categorical(sub["event_bin"], categories=order, ordered=True)
    sub = sub.sort_values("event_bin")

    left = 70
    width = 1100
    height = 280
    plot_left = left + 60
    plot_right = left + width - 40
    plot_top = 55
    plot_bottom = height - 55

    y_min = min((sub["coef"] - 1.96 * sub["se_cluster_person"]).min(), sub["coef"].min(), 0) - 0.05
    y_max = max((sub["coef"] + 1.96 * sub["se_cluster_person"]).max(), sub["coef"].max(), 0) + 0.05
    if not np.isfinite(y_min) or not np.isfinite(y_max) or y_min == y_max:
        y_min, y_max = -1.0, 1.0

    def sy(y: float) -> float:
        if y_max == y_min:
            return (plot_bottom + plot_top) / 2
        return plot_bottom - (y - y_min) * (plot_bottom - plot_top) / (y_max - y_min)

    rows = sub.set_index("event_bin").reindex(order).dropna(subset=["coef", "se_cluster_person"])
    xs = np.linspace(plot_left, plot_right, len(rows))
    x_by_label = {str(label): x for x, label in zip(xs, rows.index.astype(str))}

    lines = [
        f'<rect x="{left}" y="10" width="{width}" height="{height}" fill="white" stroke="#d9d9d9"/>',
        f'<text x="{left + 8}" y="28" font-size="16" font-family="Arial" font-weight="700">{title}</text>',
        f'<text x="{left + 8}" y="44" font-size="11" font-family="Arial" fill="#555">{subtitle}</text>',
        f'<line x1="{plot_left}" y1="{sy(0):.1f}" x2="{plot_right}" y2="{sy(0):.1f}" stroke="#888" stroke-width="1"/>',
        f'<line x1="{plot_left}" y1="{plot_top}" x2="{plot_left}" y2="{plot_bottom}" stroke="#999" stroke-width="0.8"/>',
    ]
    if "0" in x_by_label:
        x0 = x_by_label["0"]
        lines.append(f'<line x1="{x0:.1f}" y1="{plot_top}" x2="{x0:.1f}" y2="{plot_bottom}" stroke="#9a6a00" stroke-width="1.2" stroke-dasharray="4 4"/>')

    for x, label in zip(xs, rows.index.astype(str)):
        lines.append(f'<line x1="{x:.1f}" y1="{plot_bottom}" x2="{x:.1f}" y2="{plot_bottom + 4}" stroke="#999" stroke-width="0.8"/>')
        lines.append(f'<text x="{x:.1f}" y="{plot_bottom + 17}" font-size="10" text-anchor="middle" font-family="Arial">{label}</text>')

    points = []
    for x, (_, row) in zip(xs, rows.iterrows()):
        coef = float(row["coef"])
        se = float(row["se_cluster_person"])
        y = sy(coef)
        lo = sy(coef - 1.96 * se)
        hi = sy(coef + 1.96 * se)
        points.append((x, y))
        if se > 0:
            lines.append(f'<line x1="{x:.1f}" y1="{lo:.1f}" x2="{x:.1f}" y2="{hi:.1f}" stroke="#1f5aa6" stroke-width="1.4"/>')
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.8" fill="#1f5aa6"/>')

    for (x1, y1), (x2, y2) in zip(points[:-1], points[1:]):
        lines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#1f5aa6" stroke-width="0.9" opacity="0.75"/>')

    lines.append(
        f'<text x="{left + width - 30}" y="{height - 16}" text-anchor="end" font-size="11" font-family="Arial" fill="#555">Reference bin: -1</text>'
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{left + width + 10}" height="{height + 20}" viewBox="0 0 {left + width + 10} {height + 20}">
<rect x="0" y="0" width="{left + width + 10}" height="{height + 20}" fill="white"/>
{chr(10).join(lines)}
</svg>"""
    out_path.write_text(svg, encoding="utf-8")


def main() -> None:
    panel = build_panel()
    out_panel = WIDOW_DIR / "widowhood_panel_preliminar.csv"
    panel.to_csv(out_panel, index=False, encoding="utf-8")

    results = estimate_all(panel)
    out_results = WIDOW_DIR / "widowhood_event_study_results_preliminar.csv"
    results.to_csv(out_results, index=False, encoding="utf-8")

    widowed_only = panel[panel["partner_deceased_year"].notna()].copy()
    widowed_results = estimate_all(widowed_only)
    out_widowed_results = WIDOW_DIR / "widowhood_event_study_results_widowed_only.csv"
    widowed_results.to_csv(out_widowed_results, index=False, encoding="utf-8")

    clean_results = estimate_clean_window(panel)
    out_clean_results = WIDOW_DIR / "widowhood_event_study_results_clean_window.csv"
    clean_results.to_csv(out_clean_results, index=False, encoding="utf-8")

    clean_table = build_compact_table(clean_results)
    out_clean_table = WIDOW_DIR / "widowhood_event_study_clean_window_compact.csv"
    clean_table.to_csv(out_clean_table, index=False, encoding="utf-8")

    window_robustness = estimate_window_robustness(panel)
    out_window_robustness = WIDOW_DIR / "widowhood_event_study_window_robustness.csv"
    window_robustness.to_csv(out_window_robustness, index=False, encoding="utf-8")

    sex_heterogeneity = estimate_sex_heterogeneity(panel)
    out_sex_heterogeneity = WIDOW_DIR / "widowhood_event_study_sex_heterogeneity.csv"
    sex_heterogeneity.to_csv(out_sex_heterogeneity, index=False, encoding="utf-8")

    robustness_summary = build_robustness_summary(window_robustness, sex_heterogeneity)
    out_robustness_summary = WIDOW_DIR / "widowhood_event_study_robustness_summary.csv"
    robustness_summary.to_csv(out_robustness_summary, index=False, encoding="utf-8")

    memo = summarize_panel(panel)
    out_memo = WIDOW_DIR / "widowhood_event_study_preliminar.md"
    out_memo.write_text(memo, encoding="utf-8")

    widowed_memo = summarize_panel(widowed_only)
    out_widowed_memo = WIDOW_DIR / "widowhood_event_study_preliminar_widowed_only.md"
    out_widowed_memo.write_text(widowed_memo, encoding="utf-8")

    clean_memo = render_clean_memo(clean_results, clean_table)
    out_clean_memo = WIDOW_DIR / "widowhood_event_study_clean_window.md"
    out_clean_memo.write_text(clean_memo, encoding="utf-8")

    robustness_memo = render_robustness_memo(window_robustness, sex_heterogeneity, robustness_summary)
    out_robustness_memo = WIDOW_DIR / "widowhood_event_study_robustness.md"
    out_robustness_memo.write_text(robustness_memo, encoding="utf-8")

    render_svg(
        results,
        "eurod",
        "Widowhood and later-life mental health",
        "Two-way FE event study around partner death. Annual event time; never-widowed observations are the control group.",
        FIGS / "figure_widowhood_eurod_event_study.svg",
    )
    render_svg(
        results,
        "loneliness",
        "Widowhood and loneliness",
        "Two-way FE event study around partner death. Annual event time; never-widowed observations are the control group.",
        FIGS / "figure_widowhood_loneliness_event_study.svg",
    )
    render_svg(
        results,
        "formal_home_care",
        "Widowhood and formal home care",
        "Two-way FE event study around partner death. Annual event time; never-widowed observations are the control group.",
        FIGS / "figure_widowhood_formal_home_care_event_study.svg",
    )

    render_svg(
        widowed_results,
        "eurod",
        "Widowhood and later-life mental health",
        "Event study on individuals who ever experience widowhood. Pre-event periods act as the within-person counterfactual.",
        FIGS / "figure_widowhood_eurod_event_study_widowed_only.svg",
    )
    render_svg(
        widowed_results,
        "loneliness",
        "Widowhood and loneliness",
        "Event study on individuals who ever experience widowhood. Pre-event periods act as the within-person counterfactual.",
        FIGS / "figure_widowhood_loneliness_event_study_widowed_only.svg",
    )
    clean_order = ["-5", "-4", "-3", "-2", "0", "1", "2", "3", "4", "5"]
    render_svg(
        clean_results,
        "eurod",
        "Widowhood and later-life mental health",
        "Clean window -5 to +5; individual FE, year FE, age-squared control; reference bin: -1.",
        FIGS / "figure_widowhood_eurod_event_study_clean_window.svg",
        clean_order,
    )
    render_svg(
        clean_results,
        "casp",
        "Widowhood and quality of life",
        "Clean window -5 to +5; individual FE, year FE, age-squared control; reference bin: -1.",
        FIGS / "figure_widowhood_casp_event_study_clean_window.svg",
        clean_order,
    )
    render_svg(
        clean_results,
        "loneliness",
        "Widowhood and loneliness",
        "Clean window -5 to +5; individual FE, year FE, age-squared control; reference bin: -1.",
        FIGS / "figure_widowhood_loneliness_event_study_clean_window.svg",
        clean_order,
    )
    render_svg(
        clean_results,
        "sphus",
        "Widowhood and self-rated health",
        "Clean window -5 to +5; individual FE, year FE, age-squared control; reference bin: -1.",
        FIGS / "figure_widowhood_sphus_event_study_clean_window.svg",
        clean_order,
    )
    render_svg(
        clean_results,
        "log_equiv_household_income",
        "Widowhood and household income",
        "Clean window -5 to +5; individual FE, year FE, age-squared control; reference bin: -1.",
        FIGS / "figure_widowhood_income_event_study_clean_window.svg",
        clean_order,
    )
    render_svg(
        clean_results,
        "material_difficulty",
        "Widowhood and material difficulty",
        "Clean window -5 to +5; individual FE, year FE, age-squared control; reference bin: -1.",
        FIGS / "figure_widowhood_material_difficulty_event_study_clean_window.svg",
        clean_order,
    )

    print(f"Wrote {out_panel}")
    print(f"Wrote {out_results}")
    print(f"Wrote {out_widowed_results}")
    print(f"Wrote {out_clean_results}")
    print(f"Wrote {out_clean_table}")
    print(f"Wrote {out_window_robustness}")
    print(f"Wrote {out_sex_heterogeneity}")
    print(f"Wrote {out_robustness_summary}")
    print(f"Wrote {out_memo}")
    print(f"Wrote {out_widowed_memo}")
    print(f"Wrote {out_clean_memo}")
    print(f"Wrote {out_robustness_memo}")
    print(results.head(40).to_string(index=False, float_format=lambda x: f'{x:.4f}'))


if __name__ == "__main__":
    main()
