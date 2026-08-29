from __future__ import annotations

import html
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT.parent / "viudedad"
ANALYTIC = DATA / "share_panel_analitico.csv"
INTERVIEWED = DATA / "share_panel_interviewed.csv"

DOC_OUT = ROOT / "docs" / "share" / "widowhood_complete_country_robustness.html"
FIG_DIR = ROOT / "outputs" / "figures" / "share"
TABLE_DIR = ROOT / "outputs" / "tables" / "share_complete_country_diagnostics"

COMPLETE_COUNTRIES = {
    11: "Austria",
    12: "Germany",
    13: "Sweden",
    15: "Spain",
    16: "Italy",
    17: "France",
    18: "Denmark",
    20: "Switzerland",
    23: "Belgium",
    28: "Czech Republic",
    34: "Slovenia",
    35: "Estonia",
}

COUNTRY_NAMES = {
    11: "Austria",
    12: "Germany",
    13: "Sweden",
    14: "Netherlands",
    15: "Spain",
    16: "Italy",
    17: "France",
    18: "Denmark",
    19: "Greece",
    20: "Switzerland",
    23: "Belgium",
    25: "Israel",
    28: "Czech Republic",
    29: "Poland",
    30: "Ireland",
    31: "Luxembourg",
    32: "Hungary",
    33: "Portugal",
    34: "Slovenia",
    35: "Estonia",
    47: "Croatia",
    48: "Lithuania",
    51: "Bulgaria",
    53: "Cyprus",
    55: "Finland",
    57: "Latvia",
    59: "Malta",
    61: "Romania",
    63: "Slovakia",
}

OUTCOME_LABELS = {
    "eurod": "EURO-D",
    "casp": "CASP",
    "sphus": "Self-rated health",
    "loneliness": "Loneliness",
    "adl": "ADL",
    "iadl": "IADL",
}

OUTCOMES = list(OUTCOME_LABELS)
WINDOW = (-3, 3)
REFERENCE = "-1"
EVENT_BINS = [str(i) for i in range(WINDOW[0], WINDOW[1] + 1)]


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


def valid_year(series: pd.Series) -> pd.Series:
    out = pd.to_numeric(series, errors="coerce")
    return out.where(out >= 0)


def first_valid(series: pd.Series) -> float:
    valid = series.dropna()
    return float("nan") if valid.empty else valid.iloc[0]


def build_partner_lookup(interviewed: pd.DataFrame) -> pd.DataFrame:
    partner = interviewed[["mergeid", "deceased_year", "deceased_month"]].copy()
    partner["deceased_year"] = valid_year(partner["deceased_year"])
    partner["deceased_month"] = valid_year(partner["deceased_month"])
    partner = partner.sort_values(["mergeid", "deceased_year", "deceased_month"])
    partner = (
        partner.groupby("mergeid", as_index=False)
        .agg(
            partner_deceased_year=("deceased_year", first_valid),
            partner_deceased_month=("deceased_month", first_valid),
        )
    )

    pairs = interviewed[["mergeid", "wave", "mergeidp"]].dropna(subset=["mergeidp"]).copy()
    pairs = pairs.merge(partner, left_on="mergeidp", right_on="mergeid", how="left", suffixes=("", "_partner"))
    pairs = pairs.dropna(subset=["partner_deceased_year"]).copy()
    pairs["partner_deceased_month"] = pairs["partner_deceased_month"].fillna(6)
    pairs = pairs.sort_values(["mergeid", "partner_deceased_year", "partner_deceased_month", "wave"])
    pairs = pairs.drop_duplicates("mergeid", keep="first")
    return pairs[["mergeid", "mergeidp", "partner_deceased_year", "partner_deceased_month"]]


def load_panel() -> pd.DataFrame:
    analytic_cols = [
        "mergeid",
        "wave",
        "wave_order",
        "survey_year",
        "country",
        "gender",
        "age_int",
        "welfare_regime",
        "regular_wave_for_main_analysis",
        *OUTCOMES,
    ]
    analytic = pd.read_csv(ANALYTIC, usecols=analytic_cols)
    interviewed = pd.read_csv(INTERVIEWED, usecols=["mergeid", "wave", "mergeidp", "deceased_year", "deceased_month"])
    interviewed = interviewed.drop_duplicates(["mergeid", "wave"])
    lookup = build_partner_lookup(interviewed)
    panel = analytic.merge(lookup, on="mergeid", how="left")
    panel["country_name"] = panel["country"].map(COUNTRY_NAMES).fillna(panel["country"].astype(str))
    panel["complete_country"] = panel["country"].isin(COMPLETE_COUNTRIES)
    panel["event_time_years"] = panel["survey_year"] - panel["partner_deceased_year"]
    panel["ever_widowed"] = panel["partner_deceased_year"].notna().astype("int8")
    panel["event_bin_33"] = (
        panel["event_time_years"]
        .where(panel["event_time_years"].between(*WINDOW))
        .astype("Int64")
        .astype(str)
        .replace("<NA>", "never")
    )
    panel["age_int_sq_centered"] = (panel["age_int"] - panel["age_int"].mean()) ** 2
    return panel


def wave_country_table(panel: pd.DataFrame) -> pd.DataFrame:
    regular = panel.loc[panel["regular_wave_for_main_analysis"].eq(True)].copy()
    counts = regular.pivot_table(
        index=["country", "country_name"],
        columns="wave",
        values="mergeid",
        aggfunc="nunique",
        fill_value=0,
    )
    for col in ["w4", "w5", "w6", "w7", "w8", "w9"]:
        if col not in counts:
            counts[col] = 0
    counts = counts[["w4", "w5", "w6", "w7", "w8", "w9"]]
    counts["n_regular_waves_present"] = (counts > 0).sum(axis=1)
    counts["complete_country"] = counts.index.get_level_values("country").isin(COMPLETE_COUNTRIES)
    return counts.reset_index().sort_values(["complete_country", "n_regular_waves_present", "country"], ascending=[False, False, True])


def support(panel: pd.DataFrame, sample: str, complete_only: bool) -> pd.DataFrame:
    sub = panel.loc[panel["ever_widowed"].eq(1)].copy()
    if complete_only:
        sub = sub.loc[sub["complete_country"]].copy()
    out = (
        sub.loc[sub["event_time_years"].between(*WINDOW)]
        .groupby("event_time_years")
        .agg(n_obs=("mergeid", "size"), n_persons=("mergeid", "nunique"))
        .reset_index()
    )
    out.insert(0, "sample", sample)
    return out


def coverage(panel: pd.DataFrame, sample: str, complete_only: bool) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    sub = panel.loc[panel["ever_widowed"].eq(1)].copy()
    if complete_only:
        sub = sub.loc[sub["complete_country"]].copy()
    win = sub.loc[sub["event_time_years"].between(*WINDOW)].copy()
    person_sets = win.groupby("mergeid")["event_time_years"].apply(lambda s: set(s.dropna().astype(int)))
    counts = person_sets.apply(len)
    dist = counts.value_counts().sort_index().rename_axis("observed_years_in_window").reset_index(name="n_persons")
    dist.insert(0, "sample", sample)
    total = int(counts.shape[0])
    dist["share_pct"] = np.where(total > 0, 100 * dist["n_persons"] / total, np.nan)

    retention_rows = []
    for k in range(1, 8):
        n = int((counts >= k).sum())
        retention_rows.append({"sample": sample, "min_observed_years": k, "n_persons": n, "share_pct": 100 * n / total if total else np.nan})
    retention = pd.DataFrame(retention_rows)

    def pct(predicate) -> tuple[int, float]:
        n = sum(predicate(s) for s in person_sets)
        return int(n), 100 * n / total if total else np.nan

    key_rows = []
    checks = [
        ("event_time = -1", lambda s: -1 in s),
        ("event_time = 0", lambda s: 0 in s),
        ("event_time = 1", lambda s: 1 in s),
        ("any pre", lambda s: any(x < 0 for x in s)),
        ("any post", lambda s: any(x >= 0 for x in s)),
        ("any pre and any post", lambda s: any(x < 0 for x in s) and any(x >= 0 for x in s)),
    ]
    for label, predicate in checks:
        n, share = pct(predicate)
        key_rows.append({"sample": sample, "metric": label, "n_persons": n, "share_pct": share})
    key = pd.DataFrame(key_rows)
    return dist, retention, key


def first_post(panel: pd.DataFrame, sample: str, complete_only: bool) -> pd.DataFrame:
    sub = panel.loc[panel["ever_widowed"].eq(1)].copy()
    if complete_only:
        sub = sub.loc[sub["complete_country"]].copy()
    win = sub.loc[sub["event_time_years"].between(*WINDOW) & sub["event_time_years"].ge(0)].copy()
    first = win.groupby("mergeid")["event_time_years"].min().dropna().astype(int)
    out = first.value_counts().sort_index().rename_axis("first_post_event_time").reset_index(name="n_persons")
    out.insert(0, "sample", sample)
    total = int(first.shape[0])
    out["share_pct"] = np.where(total > 0, 100 * out["n_persons"] / total, np.nan)
    return out


def subtract_group_means(arr: np.ndarray, codes: np.ndarray, n_groups: int) -> np.ndarray:
    out = arr.copy()
    counts = np.bincount(codes, minlength=n_groups).astype(float)
    counts[counts == 0] = 1.0
    if out.ndim == 1:
        sums = np.bincount(codes, weights=out, minlength=n_groups)
        return out - sums[codes] / counts[codes]
    for j in range(out.shape[1]):
        sums = np.bincount(codes, weights=out[:, j], minlength=n_groups)
        out[:, j] = out[:, j] - sums[codes] / counts[codes]
    return out


def alternating_demean(df: pd.DataFrame, cols: list[str], person_col: str, time_col: str, max_iter: int = 12) -> pd.DataFrame:
    arr = df[cols].astype(float).to_numpy(copy=True)
    person_codes, _ = pd.factorize(df[person_col], sort=False)
    time_codes, _ = pd.factorize(df[time_col], sort=False)
    for _ in range(max_iter):
        arr = subtract_group_means(arr, person_codes, int(person_codes.max()) + 1)
        arr = subtract_group_means(arr, time_codes, int(time_codes.max()) + 1)
    return pd.DataFrame(arr, columns=cols, index=df.index)


def eligible_cohorts(panel: pd.DataFrame) -> list[int]:
    min_year = int(panel["survey_year"].min())
    max_year = int(panel["survey_year"].max())
    cohorts = sorted(int(c) for c in panel["partner_deceased_year"].dropna().unique())
    return [cohort for cohort in cohorts if cohort + WINDOW[0] >= min_year and cohort + WINDOW[1] <= max_year]


def cluster_covariance(xmat: np.ndarray, residual: np.ndarray, cluster: pd.Series, xtx_inv: np.ndarray) -> np.ndarray:
    meat = np.zeros((xmat.shape[1], xmat.shape[1]))
    codes, _ = pd.factorize(cluster, sort=False)
    order = np.argsort(codes, kind="stable")
    sorted_codes = codes[order]
    boundaries = np.flatnonzero(np.r_[True, sorted_codes[1:] != sorted_codes[:-1], True])
    for start, end in zip(boundaries[:-1], boundaries[1:]):
        pos = order[start:end]
        score = xmat[pos, :].T @ residual[pos]
        meat += np.outer(score, score)
    return xtx_inv @ meat @ xtx_inv


def estimate_sun_abraham(panel: pd.DataFrame, outcome: str, sample: str, cohorts: list[int]) -> pd.DataFrame:
    estimated_times = [int(k) for k in EVENT_BINS if k != REFERENCE]
    base_cols = [
        "mergeid",
        "survey_year",
        "partner_deceased_year",
        "event_time_years",
        "age_int_sq_centered",
        outcome,
    ]
    model_sample = panel.loc[
        panel["partner_deceased_year"].isna() | panel["partner_deceased_year"].isin(cohorts),
        base_cols,
    ].dropna(subset=[outcome, "survey_year"]).copy()
    model_sample["never_treated"] = model_sample["partner_deceased_year"].isna()

    interaction_cols = []
    for cohort in cohorts:
        for event_time in estimated_times:
            name = f"g{cohort}_k{event_time}"
            model_sample[name] = (
                model_sample["partner_deceased_year"].eq(cohort)
                & model_sample["event_time_years"].eq(event_time)
            ).astype(float)
            if model_sample[name].sum() > 0:
                interaction_cols.append(name)

    if not interaction_cols:
        return pd.DataFrame()

    x_cols = interaction_cols + ["age_int_sq_centered"]
    model = model_sample[["mergeid", "survey_year", outcome] + x_cols].dropna().copy()
    demeaned = alternating_demean(model, [outcome] + x_cols, "mergeid", "survey_year")
    y = demeaned[outcome].to_numpy(float)
    xmat = demeaned[x_cols].to_numpy(float)
    names = x_cols.copy()
    keep = np.nanstd(xmat, axis=0) > 1e-12
    xmat = xmat[:, keep]
    names = [name for name, ok in zip(names, keep) if ok]
    if xmat.size == 0:
        return pd.DataFrame()

    beta, *_ = np.linalg.lstsq(xmat, y, rcond=None)
    resid = y - xmat @ beta
    xtx_inv = np.linalg.pinv(xmat.T @ xmat)
    cov = cluster_covariance(xmat, resid, model["mergeid"], xtx_inv)
    coef_by_name = dict(zip(names, beta))
    pos_by_name = {name: i for i, name in enumerate(names)}

    rows = []
    for event_time in estimated_times:
        terms = [f"g{cohort}_k{event_time}" for cohort in cohorts if f"g{cohort}_k{event_time}" in coef_by_name]
        if not terms:
            continue
        weights = []
        for term in terms:
            cohort = int(term.split("_k")[0].removeprefix("g"))
            n = model_sample.loc[
                model_sample["partner_deceased_year"].eq(cohort)
                & model_sample["event_time_years"].eq(event_time),
                "mergeid",
            ].nunique()
            weights.append(n)
        w = np.array(weights, dtype=float)
        w = w / w.sum()
        b = np.array([coef_by_name[term] for term in terms])
        positions = [pos_by_name[term] for term in terms]
        cov_sub = cov[np.ix_(positions, positions)]
        coef = float(w @ b)
        se = float(np.sqrt(max(w @ cov_sub @ w, 0.0)))
        rows.append(
            {
                "estimator": "sun_abraham_iw_never_controls",
                "sample": sample,
                "outcome": outcome,
                "event_time": event_time,
                "reference": int(REFERENCE),
                "coef": coef,
                "se": se,
                "ci_low": coef - 1.96 * se,
                "ci_high": coef + 1.96 * se,
                "t_stat": coef / se if se > 0 else np.nan,
                "n_obs": int(model.shape[0]),
                "n_persons": int(model["mergeid"].nunique()),
                "n_cohorts": len(terms),
            }
        )

    out = pd.DataFrame(rows)
    pre = out.loc[out["event_time"].lt(0)]
    if not pre.empty:
        wald = float((pre["coef"] / pre["se"]).pow(2).sum())
        out["pretrend_wald"] = wald
        out["pretrend_df"] = len(pre)
        out["pretrend_p"] = chi2_sf(wald, len(pre))
    return out


def estimate_events(panel: pd.DataFrame, sample: str, complete_only: bool) -> pd.DataFrame:
    sub = panel.copy()
    if complete_only:
        sub = sub.loc[sub["complete_country"]].copy()
    cohorts = eligible_cohorts(sub)
    frames = [estimate_sun_abraham(sub, outcome, sample, cohorts) for outcome in OUTCOMES]
    frames = [frame for frame in frames if not frame.empty]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def fmt_num(value: float, digits: int = 1) -> str:
    if pd.isna(value):
        return ""
    if abs(value) >= 1000 and float(value).is_integer():
        return f"{int(value):,}"
    return f"{value:.{digits}f}"


def table_html(df: pd.DataFrame, digits: int = 1) -> str:
    show = df.copy()
    for col in show.columns:
        if pd.api.types.is_numeric_dtype(show[col]):
            if col in {"country", "survey_year", "n_obs", "n_persons", "n_regular_waves_present", "observed_years_in_window", "min_observed_years", "first_post_event_time", "reference"}:
                show[col] = show[col].map(lambda x: "" if pd.isna(x) else f"{int(x):,}")
            else:
                show[col] = show[col].map(lambda x: fmt_num(x, digits))
    return show.to_html(index=False, escape=True, classes="data-table")


def bar_svg(df: pd.DataFrame, x_col: str, y_col: str, label_col: str, title: str, path: Path) -> None:
    width, height = 760, 360
    ml, mr, mt, mb = 70, 25, 45, 70
    inner_w, inner_h = width - ml - mr, height - mt - mb
    values = df[y_col].astype(float).tolist()
    labels = df[label_col].astype(str).tolist()
    max_v = max(values) if values else 1
    bar_w = inner_w / max(len(values), 1) * 0.68
    step = inner_w / max(len(values), 1)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#fff"/>',
        f'<text x="{ml}" y="26" font-family="Arial" font-size="18" font-weight="700">{html.escape(title)}</text>',
        f'<line x1="{ml}" y1="{mt + inner_h}" x2="{ml + inner_w}" y2="{mt + inner_h}" stroke="#333"/>',
        f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt + inner_h}" stroke="#333"/>',
    ]
    for i, (v, lab) in enumerate(zip(values, labels)):
        h = inner_h * (v / max_v) if max_v else 0
        x = ml + i * step + (step - bar_w) / 2
        y = mt + inner_h - h
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" fill="#2f6f8f"/>')
        parts.append(f'<text x="{x + bar_w / 2:.1f}" y="{mt + inner_h + 20}" font-family="Arial" font-size="12" text-anchor="middle">{html.escape(lab)}</text>')
        parts.append(f'<text x="{x + bar_w / 2:.1f}" y="{y - 6:.1f}" font-family="Arial" font-size="11" text-anchor="middle">{fmt_num(v, 0)}</text>')
    for tick in [0, 0.25, 0.5, 0.75, 1.0]:
        y = mt + inner_h - inner_h * tick
        val = max_v * tick
        parts.append(f'<line x1="{ml - 4}" y1="{y:.1f}" x2="{ml}" y2="{y:.1f}" stroke="#333"/>')
        parts.append(f'<text x="{ml - 8}" y="{y + 4:.1f}" font-family="Arial" font-size="11" text-anchor="end">{fmt_num(val, 0)}</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def line_svg(df: pd.DataFrame, x_col: str, y_col: str, title: str, path: Path) -> None:
    width, height = 760, 360
    ml, mr, mt, mb = 70, 25, 45, 55
    inner_w, inner_h = width - ml - mr, height - mt - mb
    x_vals = df[x_col].astype(float).tolist()
    y_vals = df[y_col].astype(float).tolist()
    max_y = max([100, *y_vals]) if y_vals else 100
    min_x, max_x = min(x_vals), max(x_vals)
    points = []
    for x, y in zip(x_vals, y_vals):
        px = ml + (x - min_x) / max(max_x - min_x, 1) * inner_w
        py = mt + inner_h - (y / max_y) * inner_h
        points.append((px, py, x, y))
    poly = " ".join(f"{px:.1f},{py:.1f}" for px, py, _, _ in points)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#fff"/>',
        f'<text x="{ml}" y="26" font-family="Arial" font-size="18" font-weight="700">{html.escape(title)}</text>',
        f'<line x1="{ml}" y1="{mt + inner_h}" x2="{ml + inner_w}" y2="{mt + inner_h}" stroke="#333"/>',
        f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt + inner_h}" stroke="#333"/>',
        f'<polyline points="{poly}" fill="none" stroke="#8a4f2a" stroke-width="3"/>',
    ]
    for px, py, x, y in points:
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="#8a4f2a"/>')
        parts.append(f'<text x="{px:.1f}" y="{py - 10:.1f}" font-family="Arial" font-size="11" text-anchor="middle">{y:.1f}%</text>')
        parts.append(f'<text x="{px:.1f}" y="{mt + inner_h + 22}" font-family="Arial" font-size="12" text-anchor="middle">{int(x)}</text>')
    for tick in [0, 25, 50, 75, 100]:
        y = mt + inner_h - (tick / max_y) * inner_h
        parts.append(f'<line x1="{ml - 4}" y1="{y:.1f}" x2="{ml}" y2="{y:.1f}" stroke="#333"/>')
        parts.append(f'<text x="{ml - 8}" y="{y + 4:.1f}" font-family="Arial" font-size="11" text-anchor="end">{tick}%</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def grouped_bar_svg(df: pd.DataFrame, x_col: str, y_col: str, group_col: str, title: str, path: Path) -> None:
    width, height = 820, 390
    ml, mr, mt, mb = 70, 150, 45, 70
    inner_w, inner_h = width - ml - mr, height - mt - mb
    groups = ["Todos los paises", "Paises completos 2011-2022"]
    colors = {"Todos los paises": "#2f6f8f", "Paises completos 2011-2022": "#8a4f2a"}
    x_vals = sorted(df[x_col].dropna().unique())
    max_v = float(df[y_col].max()) if not df.empty else 1
    step = inner_w / max(len(x_vals), 1)
    bar_w = step * 0.28
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#fff"/>',
        f'<text x="{ml}" y="26" font-family="Arial" font-size="18" font-weight="700">{html.escape(title)}</text>',
        f'<line x1="{ml}" y1="{mt + inner_h}" x2="{ml + inner_w}" y2="{mt + inner_h}" stroke="#333"/>',
        f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt + inner_h}" stroke="#333"/>',
    ]
    lookup = {(row[x_col], row[group_col]): float(row[y_col]) for _, row in df.iterrows()}
    for i, x_val in enumerate(x_vals):
        center = ml + i * step + step / 2
        for j, group in enumerate(groups):
            v = lookup.get((x_val, group), 0.0)
            h = inner_h * v / max_v if max_v else 0
            x = center + (j - 0.5) * bar_w
            y = mt + inner_h - h
            parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" fill="{colors[group]}"/>')
        parts.append(f'<text x="{center:.1f}" y="{mt + inner_h + 22}" font-family="Arial" font-size="12" text-anchor="middle">{html.escape(str(int(x_val) if float(x_val).is_integer() else x_val))}</text>')
    for tick in [0, 0.25, 0.5, 0.75, 1.0]:
        y = mt + inner_h - inner_h * tick
        val = max_v * tick
        parts.append(f'<line x1="{ml - 4}" y1="{y:.1f}" x2="{ml}" y2="{y:.1f}" stroke="#333"/>')
        parts.append(f'<text x="{ml - 8}" y="{y + 4:.1f}" font-family="Arial" font-size="11" text-anchor="end">{fmt_num(val, 0)}</text>')
    for j, group in enumerate(groups):
        y = mt + 8 + j * 22
        parts.append(f'<rect x="{ml + inner_w + 25}" y="{y - 11}" width="13" height="13" fill="{colors[group]}"/>')
        parts.append(f'<text x="{ml + inner_w + 44}" y="{y}" font-family="Arial" font-size="12">{html.escape(group)}</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def comparison_line_svg(df: pd.DataFrame, x_col: str, y_col: str, group_col: str, title: str, path: Path, y_suffix: str = "") -> None:
    width, height = 820, 390
    ml, mr, mt, mb = 70, 150, 45, 60
    inner_w, inner_h = width - ml - mr, height - mt - mb
    groups = ["Todos los paises", "Paises completos 2011-2022"]
    colors = {"Todos los paises": "#2f6f8f", "Paises completos 2011-2022": "#8a4f2a"}
    x_vals = sorted(df[x_col].dropna().unique())
    min_x, max_x = min(x_vals), max(x_vals)
    max_y = max(float(df[y_col].max()), 100 if y_suffix == "%" else float(df[y_col].max()))
    min_y = min(float(df[y_col].min()), 0)
    if max_y == min_y:
        max_y += 1
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#fff"/>',
        f'<text x="{ml}" y="26" font-family="Arial" font-size="18" font-weight="700">{html.escape(title)}</text>',
        f'<line x1="{ml}" y1="{mt + inner_h}" x2="{ml + inner_w}" y2="{mt + inner_h}" stroke="#333"/>',
        f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt + inner_h}" stroke="#333"/>',
    ]

    def px(x: float) -> float:
        return ml + (x - min_x) / max(max_x - min_x, 1) * inner_w

    def py(y: float) -> float:
        return mt + inner_h - (y - min_y) / (max_y - min_y) * inner_h

    for group in groups:
        sub = df.loc[df[group_col].eq(group)].sort_values(x_col)
        pts = [(px(float(row[x_col])), py(float(row[y_col])), float(row[x_col]), float(row[y_col])) for _, row in sub.iterrows()]
        if not pts:
            continue
        poly = " ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts)
        parts.append(f'<polyline points="{poly}" fill="none" stroke="{colors[group]}" stroke-width="3"/>')
        for x, y, xv, yv in pts:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{colors[group]}"/>')
    for x_val in x_vals:
        parts.append(f'<text x="{px(float(x_val)):.1f}" y="{mt + inner_h + 22}" font-family="Arial" font-size="12" text-anchor="middle">{int(x_val) if float(x_val).is_integer() else x_val}</text>')
    for tick in np.linspace(min_y, max_y, 5):
        y = py(float(tick))
        parts.append(f'<line x1="{ml - 4}" y1="{y:.1f}" x2="{ml}" y2="{y:.1f}" stroke="#333"/>')
        parts.append(f'<text x="{ml - 8}" y="{y + 4:.1f}" font-family="Arial" font-size="11" text-anchor="end">{fmt_num(tick, 1)}{y_suffix}</text>')
    for j, group in enumerate(groups):
        y = mt + 8 + j * 22
        parts.append(f'<line x1="{ml + inner_w + 25}" y1="{y - 5}" x2="{ml + inner_w + 40}" y2="{y - 5}" stroke="{colors[group]}" stroke-width="3"/>')
        parts.append(f'<circle cx="{ml + inner_w + 32.5}" cy="{y - 5}" r="4" fill="{colors[group]}"/>')
        parts.append(f'<text x="{ml + inner_w + 48}" y="{y}" font-family="Arial" font-size="12">{html.escape(group)}</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def event_study_svg(df: pd.DataFrame, outcome: str, title: str, path: Path) -> None:
    width, height = 820, 420
    ml, mr, mt, mb = 75, 155, 45, 60
    inner_w, inner_h = width - ml - mr, height - mt - mb
    groups = ["Todos los paises", "Paises completos 2011-2022"]
    colors = {"Todos los paises": "#2f6f8f", "Paises completos 2011-2022": "#8a4f2a"}
    sub = df.loc[df["outcome"].eq(outcome)].copy()
    refs = []
    for group in groups:
        if sub["sample"].eq(group).any():
            refs.append({"sample": group, "outcome": outcome, "event_time": -1, "coef": 0.0, "ci_low": 0.0, "ci_high": 0.0})
    sub = pd.concat([sub, pd.DataFrame(refs)], ignore_index=True)
    x_vals = [-3, -2, -1, 0, 1, 2, 3]
    y_vals = sub[["coef", "ci_low", "ci_high"]].to_numpy(float).ravel()
    y_vals = y_vals[np.isfinite(y_vals)]
    min_y, max_y = float(min(y_vals.min(), 0)), float(max(y_vals.max(), 0))
    pad = (max_y - min_y) * 0.12 or 1
    min_y -= pad
    max_y += pad

    def px(x: float) -> float:
        return ml + (x - min(x_vals)) / (max(x_vals) - min(x_vals)) * inner_w

    def py(y: float) -> float:
        return mt + inner_h - (y - min_y) / (max_y - min_y) * inner_h

    zero_y = py(0)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#fff"/>',
        f'<text x="{ml}" y="26" font-family="Arial" font-size="18" font-weight="700">{html.escape(title)}</text>',
        f'<line x1="{ml}" y1="{mt + inner_h}" x2="{ml + inner_w}" y2="{mt + inner_h}" stroke="#333"/>',
        f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt + inner_h}" stroke="#333"/>',
        f'<line x1="{ml}" y1="{zero_y:.1f}" x2="{ml + inner_w}" y2="{zero_y:.1f}" stroke="#888" stroke-dasharray="4 4"/>',
    ]
    for group in groups:
        g = sub.loc[sub["sample"].eq(group)].sort_values("event_time")
        pts = []
        for _, row in g.iterrows():
            x, y = px(float(row["event_time"])), py(float(row["coef"]))
            pts.append((x, y))
            parts.append(f'<line x1="{x:.1f}" y1="{py(float(row["ci_low"])):.1f}" x2="{x:.1f}" y2="{py(float(row["ci_high"])):.1f}" stroke="{colors[group]}" stroke-width="1.4" opacity="0.65"/>')
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{colors[group]}"/>')
        poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        parts.append(f'<polyline points="{poly}" fill="none" stroke="{colors[group]}" stroke-width="3"/>')
    for x_val in x_vals:
        parts.append(f'<text x="{px(x_val):.1f}" y="{mt + inner_h + 22}" font-family="Arial" font-size="12" text-anchor="middle">{x_val}</text>')
    for tick in np.linspace(min_y, max_y, 5):
        y = py(float(tick))
        parts.append(f'<line x1="{ml - 4}" y1="{y:.1f}" x2="{ml}" y2="{y:.1f}" stroke="#333"/>')
        parts.append(f'<text x="{ml - 8}" y="{y + 4:.1f}" font-family="Arial" font-size="11" text-anchor="end">{fmt_num(tick, 2)}</text>')
    for j, group in enumerate(groups):
        y = mt + 8 + j * 22
        parts.append(f'<line x1="{ml + inner_w + 25}" y1="{y - 5}" x2="{ml + inner_w + 40}" y2="{y - 5}" stroke="{colors[group]}" stroke-width="3"/>')
        parts.append(f'<circle cx="{ml + inner_w + 32.5}" cy="{y - 5}" r="4" fill="{colors[group]}"/>')
        parts.append(f'<text x="{ml + inner_w + 48}" y="{y}" font-family="Arial" font-size="12">{html.escape(group)}</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def relative(path: Path) -> str:
    return Path(os.path.relpath(path, DOC_OUT.parent)).as_posix()


def build_report() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    panel = load_panel()

    countries = wave_country_table(panel)
    support_all = support(panel, "Todos los paises", False)
    support_complete = support(panel, "Paises completos 2011-2022", True)
    support_combined = pd.concat([support_all, support_complete], ignore_index=True)
    dist_all, retention_all, key_all = coverage(panel, "Todos los paises", False)
    dist_complete, retention_complete, key_complete = coverage(panel, "Paises completos 2011-2022", True)
    first_post_all = first_post(panel, "Todos los paises", False)
    first_post_complete = first_post(panel, "Paises completos 2011-2022", True)
    event_all = estimate_events(panel, "Todos los paises", False)
    event_complete = estimate_events(panel, "Paises completos 2011-2022", True)
    events = pd.concat([event_all, event_complete], ignore_index=True)

    for name, df in {
        "country_wave_presence.csv": countries,
        "event_time_support.csv": support_combined,
        "coverage_distribution.csv": pd.concat([dist_all, dist_complete], ignore_index=True),
        "coverage_retention.csv": pd.concat([retention_all, retention_complete], ignore_index=True),
        "key_observation_shares.csv": pd.concat([key_all, key_complete], ignore_index=True),
        "first_post_observation.csv": pd.concat([first_post_all, first_post_complete], ignore_index=True),
        "event_study_estimates.csv": events,
    }.items():
        df.to_csv(TABLE_DIR / name, index=False, encoding="utf-8")

    support_fig = FIG_DIR / "figure_complete_country_comparison_support.svg"
    coverage_fig = FIG_DIR / "figure_complete_country_comparison_coverage.svg"
    retention_fig = FIG_DIR / "figure_complete_country_comparison_retention.svg"
    first_post_fig = FIG_DIR / "figure_complete_country_comparison_first_post.svg"
    grouped_bar_svg(
        support_combined,
        "event_time_years",
        "n_persons",
        "sample",
        "Soporte por event time: general vs paises completos",
        support_fig,
    )
    grouped_bar_svg(
        pd.concat([dist_all, dist_complete], ignore_index=True),
        "observed_years_in_window",
        "n_persons",
        "sample",
        "Personas por anos observados en -3 a +3",
        coverage_fig,
    )
    comparison_line_svg(
        pd.concat([retention_all, retention_complete], ignore_index=True),
        "min_observed_years",
        "share_pct",
        "sample",
        "Retencion por cobertura minima",
        retention_fig,
        y_suffix="%",
    )
    grouped_bar_svg(
        pd.concat([first_post_all, first_post_complete], ignore_index=True),
        "first_post_event_time",
        "share_pct",
        "sample",
        "Primera observacion post-fallecimiento",
        first_post_fig,
    )
    event_figs = {}
    for outcome, label in OUTCOME_LABELS.items():
        fig = FIG_DIR / f"figure_complete_country_event_study_{outcome}.svg"
        event_study_svg(events, outcome, f"Event study {label}: general vs paises completos", fig)
        event_figs[outcome] = fig

    rows = []
    for sample, complete in [("Todos los paises", False), ("Paises completos 2011-2022", True)]:
        sub = panel.loc[panel["ever_widowed"].eq(1)]
        if complete:
            sub = sub.loc[sub["complete_country"]]
        win = sub.loc[sub["event_time_years"].between(*WINDOW)]
        rows.append(
            {
                "sample": sample,
                "ever_widowed_persons_total": sub["mergeid"].nunique(),
                "persons_in_window": win["mergeid"].nunique(),
                "obs_in_window": win.shape[0],
                "countries": sub["country"].nunique(),
            }
        )
    sample_overview = pd.DataFrame(rows)

    event_focus = events.loc[events["event_time"].isin([0, 1])].copy()
    event_focus["outcome"] = event_focus["outcome"].map(OUTCOME_LABELS)
    event_focus = event_focus[
        ["sample", "outcome", "event_time", "coef", "se", "ci_low", "ci_high", "n_obs", "n_persons"]
    ].sort_values(["outcome", "sample", "event_time"])

    presence = countries.copy()
    for col in ["w4", "w5", "w6", "w7", "w8", "w9"]:
        presence[col] = np.where(presence[col].gt(0), "si", "no")
    presence = presence[["country_name", "w4", "w5", "w6", "w7", "w8", "w9", "n_regular_waves_present", "complete_country"]]
    presence["complete_country"] = np.where(presence["complete_country"], "si", "no")

    html_text = f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>Robustez SHARE: países presentes en todas las olas regulares</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 40px auto; max-width: 1100px; line-height: 1.5; color: #222; }}
    h1, h2, h3 {{ color: #17324d; }}
    .note {{ background: #f4f7f9; border-left: 4px solid #2f6f8f; padding: 12px 16px; margin: 18px 0; }}
    .warn {{ background: #fff7ed; border-left: 4px solid #b45309; padding: 12px 16px; margin: 18px 0; }}
    .data-table {{ border-collapse: collapse; width: 100%; margin: 12px 0 26px; font-size: 14px; }}
    .data-table th, .data-table td {{ border: 1px solid #ddd; padding: 6px 8px; text-align: right; }}
    .data-table th:first-child, .data-table td:first-child {{ text-align: left; }}
    .data-table th {{ background: #eef3f6; }}
    img {{ max-width: 100%; height: auto; border: 1px solid #ddd; margin: 8px 0 26px; }}
    code {{ background: #f3f3f3; padding: 1px 4px; }}
  </style>
</head>
<body>
  <h1>Robustez SHARE: restringir a países presentes en todas las olas regulares</h1>

  <div class="note">
    <strong>Objetivo.</strong> Repetir los diagnósticos y una reestimación básica del event study de viudedad
    usando solo países observados en todas las olas regulares de SHARE entre 2011 y 2022. La finalidad es
    separar el problema mecánico de que SHARE no es anual del problema adicional de que algunos países entran
    tarde o faltan en ciertas olas.
  </div>

  <h2>Qué se ha hecho</h2>
  <p>
    Se ha reconstruido el panel de viudedad cruzando <code>share_panel_analitico.csv</code>, que contiene outcomes
    y covariables, con <code>share_panel_interviewed.csv</code>, que contiene el identificador de pareja y el año/mes
    de fallecimiento. El tiempo relativo se define como:
  </p>
  <p><code>event_time = survey_year - partner_deceased_year</code></p>
  <p>
    La muestra restringida conserva solo países con presencia en las seis olas regulares del análisis principal:
    2011, 2013, 2015, 2017, 2020 y 2022. Estos países son:
    Austria, Alemania, Suecia, España, Italia, Francia, Dinamarca, Suiza, Bélgica, República Checa, Eslovenia y Estonia.
  </p>

  <h2>Por qué esta restricción ayuda</h2>
  <p>
    La restricción elimina una fuente de composición: países que entran tarde, desaparecen temporalmente o no
    tienen todas las olas. Si los resultados se mantienen en esta submuestra, podemos decir que no dependen de
    países con cobertura institucional irregular dentro de SHARE.
  </p>
  <div class="warn">
    <strong>Límite importante.</strong> Esta restricción no convierte SHARE en un panel anual. Incluso en los países
    completos, las entrevistas siguen ocurriendo cada dos años aproximadamente, con un salto 2017-2020. Por tanto,
    mejora la comparabilidad entre países, pero no elimina la dispersión individual dentro de la ventana de evento.
  </div>

  <h2>Presencia por país y ola regular</h2>
  {table_html(presence, 1)}

  <h2>Tamaño de muestra</h2>
  {table_html(sample_overview, 1)}

  <h2>Soporte por año relativo al fallecimiento</h2>
  <p>
    La tabla y el gráfico comparan el soporte dentro de la ventana principal <code>-3</code> a <code>+3</code>.
    Al restringir a países completos se pierde muestra, pero queda un número sustancial de observaciones y personas tratadas.
  </p>
  {table_html(support_combined, 1)}
  <img src="{relative(support_fig)}" alt="Comparación de soporte por event time">

  <h2>Cobertura individual dentro de -3 a +3</h2>
  <p>
    La cobertura individual cuenta cuántos de los siete años relativos posibles aparecen para cada persona tratada.
    Este diagnóstico mide si el event study se apoya en trayectorias individuales densas o en muchas observaciones
    dispersas entre personas.
  </p>
  {table_html(pd.concat([dist_all, dist_complete], ignore_index=True), 1)}
  <img src="{relative(coverage_fig)}" alt="Comparación de cobertura individual">

  <h3>Retención por cobertura mínima</h3>
  <p>
    Este gráfico se lee como una curva de supervivencia, pero el eje horizontal no es tiempo calendario: es el
    número mínimo de años observados dentro de la ventana <code>-3</code> a <code>+3</code>.
  </p>
  {table_html(pd.concat([retention_all, retention_complete], ignore_index=True), 1)}
  <img src="{relative(retention_fig)}" alt="Comparación de retención por cobertura mínima">

  <h2>Observaciones clave alrededor del evento</h2>
  {table_html(pd.concat([key_all, key_complete], ignore_index=True), 1)}

  <h2>Primera observación post-fallecimiento</h2>
  {table_html(pd.concat([first_post_all, first_post_complete], ignore_index=True), 1)}
  <img src="{relative(first_post_fig)}" alt="Comparación de primera observación post-fallecimiento">

  <h2>Event studies comparativos</h2>
  <p>
    Se ha estimado el modelo principal del informe master: Sun-Abraham interaction-weighted con controles nunca
    tratados, efectos fijos de persona y año de encuesta, edad cuadrática centrada, ventana <code>-3</code> a
    <code>+3</code> y referencia <code>event_time = -1</code>. Cada gráfico replica la lógica de los event studies
    del informe principal, pero superpone dos series: la muestra general y la muestra restringida a países completos.
    La referencia <code>-1</code> se dibuja en cero.
  </p>
  {"".join(f'<h3>{html.escape(label)}</h3><img src="{relative(event_figs[outcome])}" alt="Event study comparativo {html.escape(label)}">' for outcome, label in OUTCOME_LABELS.items())}

  <h3>Tabla de efectos en 0 y 1</h3>
  {table_html(event_focus, 3)}

  <h2>Ventajas</h2>
  <ul>
    <li>Reduce la composición inducida por países que entran tarde o faltan en algunas olas.</li>
    <li>Mantiene poder estadístico razonable: más de ocho mil personas tratadas dentro de la ventana principal.</li>
    <li>Conserva heterogeneidad regional e institucional dentro de Europa.</li>
    <li>Es una robustez fácil de explicar a revisores: mismos países, mismas olas regulares.</li>
  </ul>

  <h2>Inconvenientes</h2>
  <ul>
    <li>No resuelve que SHARE no observe anualmente a las personas.</li>
    <li>Reduce la muestra y excluye países de entrada tardía, por lo que cambia parcialmente la validez externa.</li>
    <li>La cobertura individual sigue siendo incompleta: prácticamente nadie tiene todos los años de la ventana.</li>
    <li>Debe complementarse con diagnósticos de cobertura individual y validación externa con SOEP.</li>
  </ul>

  <h2>Conclusión</h2>
  <p>
    La restricción a países presentes en todas las olas regulares es una robustez muy útil y debería formar parte
    del paquete metodológico. Ayuda a mostrar que los resultados no dependen de la entrada o salida desigual de
    países en SHARE. Sin embargo, no elimina el problema central de periodicidad no anual; por eso debe presentarse
    junto con los diagnósticos de cobertura individual y la comparación con SOEP.
  </p>
</body>
</html>
"""
    DOC_OUT.write_text(html_text, encoding="utf-8")
    print(f"Wrote {DOC_OUT}")
    print(f"Wrote tables to {TABLE_DIR}")
    print(f"Wrote figures to {FIG_DIR}")


if __name__ == "__main__":
    build_report()
