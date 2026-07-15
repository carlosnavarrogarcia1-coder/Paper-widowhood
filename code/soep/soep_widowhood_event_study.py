from __future__ import annotations

from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "SOEP"
TABLES = OUT / "tables"
FIGURES = OUT / "figures"
DOCS = OUT / "docs"

SOURCE = Path(r"C:\Users\carlo\Desktop\older workers paper\SOEP V41\extracted\CSV\soepdata")
PGEN = SOURCE / "pgen.csv"
PPATHL = SOURCE / "ppathl.csv"
PEQUIV = SOURCE / "pequiv.csv"
HEALTH = SOURCE / "health.csv"
PL = SOURCE / "pl.csv"

WINDOW = (-5, 5)
REFERENCE = -1
EVENT_TIMES = list(range(WINDOW[0], WINDOW[1] + 1))
ESTIMATED_TIMES = [k for k in EVENT_TIMES if k != REFERENCE]

OUTCOMES = {
    "mental_health_mcs": "Mental health (SF-12 MCS)",
    "mental_health_nbs": "Mental health subscale",
    "physical_health_pcs": "Physical health (SF-12 PCS)",
    "physical_functioning_nbs": "Physical functioning",
    "self_rated_health_good": "Good self-rated health",
    "health_satisfaction": "Health satisfaction",
    "life_satisfaction": "Life satisfaction",
    "worried_last4w": "Worried/anxious last 4 weeks",
    "happy_last4w": "Happy last 4 weeks",
    "sad_last4w": "Sad last 4 weeks",
    "log_hh_postgov_income": "Log household income",
    "widow_pension_any": "Widow/orphan pension",
}

VARIABLE_AUDIT = [
    {
        "constructed_outcome": "mental_health_mcs",
        "source_table": "health",
        "source_variable": "mcs",
        "label": "MCS: Summary Scale Mental (NBS)",
        "coding_decision": "Higher values indicate better mental health.",
    },
    {
        "constructed_outcome": "mental_health_nbs",
        "source_table": "health",
        "source_variable": "mh_nbs",
        "label": "Mental Health (NBS)",
        "coding_decision": "Higher values indicate better mental health.",
    },
    {
        "constructed_outcome": "physical_health_pcs",
        "source_table": "health",
        "source_variable": "pcs",
        "label": "PCS: Summary Scale Physical (NBS)",
        "coding_decision": "Higher values indicate better physical health.",
    },
    {
        "constructed_outcome": "physical_functioning_nbs",
        "source_table": "health",
        "source_variable": "pf_nbs",
        "label": "Physical Functioning (NBS)",
        "coding_decision": "Higher values indicate better physical functioning.",
    },
    {
        "constructed_outcome": "self_rated_health_good",
        "source_table": "pl",
        "source_variable": "ple0008",
        "label": "Current Health",
        "coding_decision": "1 very good, 2 good, 3 satisfactory, 4 poor, 5 bad; coded 1 for values 1-2.",
    },
    {
        "constructed_outcome": "health_satisfaction",
        "source_table": "pl",
        "source_variable": "plh0171",
        "label": "Satisfaction With Health",
        "coding_decision": "0 completely dissatisfied to 10 completely satisfied; negative SOEP codes set to missing.",
    },
    {
        "constructed_outcome": "life_satisfaction",
        "source_table": "pl",
        "source_variable": "plh0182",
        "label": "Current Life Satisfaction",
        "coding_decision": "0 completely dissatisfied to 10 completely satisfied; negative SOEP codes set to missing.",
    },
    {
        "constructed_outcome": "worried_last4w",
        "source_table": "pl",
        "source_variable": "plh0185",
        "label": "Frequency of being worried in the last 4 weeks",
        "coding_decision": "1 very rarely to 5 very often; higher values indicate more worry/anxiety.",
    },
    {
        "constructed_outcome": "happy_last4w",
        "source_table": "pl",
        "source_variable": "plh0186",
        "label": "Frequency of being happy in the last 4 weeks",
        "coding_decision": "1 very rarely to 5 very often; higher values indicate more happiness.",
    },
    {
        "constructed_outcome": "sad_last4w",
        "source_table": "pl",
        "source_variable": "plh0187",
        "label": "Frequency of being sad in the last 4 weeks",
        "coding_decision": "1 very rarely to 5 very often; higher values indicate more sadness.",
    },
    {
        "constructed_outcome": "log_hh_postgov_income",
        "source_table": "pequiv",
        "source_variable": "i11102",
        "label": "HH Post-Government Income",
        "coding_decision": "Log of positive values; negative SOEP codes set to missing.",
    },
    {
        "constructed_outcome": "widow_pension_any",
        "source_table": "pequiv",
        "source_variable": "iwidy",
        "label": "Widows and/or orphans pension",
        "coding_decision": "Indicator for positive widow/orphan pension; negative SOEP codes set to missing.",
    },
]


def ensure_dirs() -> None:
    for path in [TABLES, FIGURES, DOCS]:
        path.mkdir(parents=True, exist_ok=True)


def build_panel() -> pd.DataFrame:
    con = duckdb.connect()
    query = f"""
    with pgen_small as (
        select pid, hid, cast(syear as int) as syear, pgfamstd, pgpartnr
        from read_csv_auto('{PGEN}', all_varchar=true)
        where try_cast(syear as int) between 1984 and 2024
          and pgpartnr not in ('-1','-2','-3','0','')
    ),
    pgen_all as (
        select pid, hid, cast(syear as int) as syear, pgfamstd
        from read_csv_auto('{PGEN}', all_varchar=true)
        where try_cast(syear as int) between 1984 and 2024
    ),
    death as (
        select pid as partner_pid, min(cast(todjahr as int)) as partner_death_year
        from read_csv_auto('{PPATHL}', all_varchar=true)
        where try_cast(todjahr as int) between 1984 and 2024
        group by pid
    ),
    candidate as (
        select p.pid, p.pgpartnr as partner_pid, d.partner_death_year,
               min(p.syear) first_seen_partner,
               max(p.syear) last_seen_partner
        from pgen_small p
        join death d on p.pgpartnr=d.partner_pid
        where p.syear <= d.partner_death_year
        group by p.pid, p.pgpartnr, d.partner_death_year
    ),
    assigned as (
        select *,
               row_number() over(partition by pid order by last_seen_partner desc, partner_death_year) as rn
        from candidate
    ),
    person_years as (
        select pg.pid, pg.hid, pg.syear, pg.pgfamstd, ass.partner_pid, ass.partner_death_year,
               pg.syear - ass.partner_death_year as event_time
        from pgen_all pg
        join assigned ass on pg.pid=ass.pid and ass.rn=1
    ),
    ppath as (
        select pid, cast(syear as int) as syear,
               try_cast(gebjahr as int) as birth_year,
               sex
        from read_csv_auto('{PPATHL}', all_varchar=true)
    ),
    pequiv as (
        select pid, cast(syear as int) as syear,
               try_cast(i11102 as double) as hh_postgov_income,
               try_cast(iwidy as double) as widows_or_orphans_pension
        from read_csv_auto('{PEQUIV}', all_varchar=true)
    ),
    health as (
        select pid, cast(syear as int) as syear,
               try_cast(mcs as double) as mental_health_mcs,
               try_cast(pcs as double) as physical_health_pcs,
               try_cast(pf_nbs as double) as physical_functioning_nbs,
               try_cast(mh_nbs as double) as mental_health_nbs
        from read_csv_auto('{HEALTH}', all_varchar=true)
    ),
    pl_health as (
        select pid, cast(syear as int) as syear,
               try_cast(ple0008 as int) as self_rated_health,
               try_cast(plh0171 as int) as health_satisfaction,
               try_cast(plh0182 as int) as life_satisfaction,
               try_cast(plh0185 as int) as worried_last4w,
               try_cast(plh0186 as int) as happy_last4w,
               try_cast(plh0187 as int) as sad_last4w
        from read_csv_auto('{PL}', all_varchar=true)
    )
    select py.*, pp.sex, pp.birth_year, py.syear - pp.birth_year as age,
           pe.hh_postgov_income, pe.widows_or_orphans_pension,
           h.mental_health_mcs, h.physical_health_pcs, h.physical_functioning_nbs, h.mental_health_nbs,
           ph.self_rated_health, ph.health_satisfaction, ph.life_satisfaction,
           ph.worried_last4w, ph.happy_last4w, ph.sad_last4w
    from person_years py
    left join ppath pp on py.pid=pp.pid and py.syear=pp.syear
    left join pequiv pe on py.pid=pe.pid and py.syear=pe.syear
    left join health h on py.pid=h.pid and py.syear=h.syear
    left join pl_health ph on py.pid=ph.pid and py.syear=ph.syear
    """
    df = con.execute(query).fetchdf()
    con.close()

    for col in [
        "hh_postgov_income",
        "widows_or_orphans_pension",
        "mental_health_mcs",
        "physical_health_pcs",
        "physical_functioning_nbs",
        "mental_health_nbs",
        "self_rated_health",
        "health_satisfaction",
        "life_satisfaction",
        "worried_last4w",
        "happy_last4w",
        "sad_last4w",
    ]:
        df.loc[df[col] < 0, col] = np.nan

    df["age_sq_centered"] = (df["age"] - df["age"].mean()) ** 2
    df["log_hh_postgov_income"] = np.log(df["hh_postgov_income"].where(df["hh_postgov_income"] > 0))
    df["widow_pension_any"] = np.where(
        df["widows_or_orphans_pension"].notna(), (df["widows_or_orphans_pension"] > 0).astype(float), np.nan
    )
    df["self_rated_health_good"] = np.where(df["self_rated_health"].between(1, 5), (df["self_rated_health"] <= 2).astype(float), np.nan)
    df = df[df["age"].between(50, 95)].copy()
    return df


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


def estimate_event_study(df: pd.DataFrame, outcome: str) -> pd.DataFrame:
    sample = df[df["event_time"].between(*WINDOW)].copy()
    sample = sample.dropna(subset=[outcome, "age_sq_centered", "pid", "syear"])
    for k in ESTIMATED_TIMES:
        sample[f"event_{k}"] = sample["event_time"].eq(k).astype(float)
    x_cols = [f"event_{k}" for k in ESTIMATED_TIMES] + ["age_sq_centered"]
    model = sample[["pid", "syear", outcome] + x_cols].dropna().copy()
    demeaned = alternating_demean(model, [outcome] + x_cols, "pid", "syear")
    y = demeaned[outcome].to_numpy(float)
    X = demeaned[x_cols].to_numpy(float)
    keep = np.nanstd(X, axis=0) > 1e-12
    x_names = [x for x, flag in zip(x_cols, keep) if flag]
    X = X[:, keep]
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    xtx_inv = np.linalg.pinv(X.T @ X)
    cov = cluster_covariance(X, resid, model["pid"], xtx_inv)
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    beta_by_name = dict(zip(x_names, beta))
    se_by_name = dict(zip(x_names, se))
    rows = []
    for k in ESTIMATED_TIMES:
        name = f"event_{k}"
        if name not in beta_by_name:
            continue
        b = float(beta_by_name[name])
        s = float(se_by_name[name])
        rows.append(
            {
                "outcome": outcome,
                "label": OUTCOMES[outcome],
                "event_time": k,
                "reference": REFERENCE,
                "coef": b,
                "se": s,
                "t_stat": b / s if s > 0 else np.nan,
                "n_obs": len(model),
                "n_persons": model["pid"].nunique(),
            }
        )
    return pd.DataFrame(rows)


def pairwise_changes(df: pd.DataFrame, outcome: str) -> pd.DataFrame:
    rows = []
    sub = df[df["event_time"].between(*WINDOW)].copy()
    wide = sub.pivot_table(index="pid", columns="event_time", values=outcome, aggfunc="first")
    if REFERENCE not in wide.columns:
        return pd.DataFrame()
    for k in [0, 1, 2, 3, 4, 5]:
        if k not in wide.columns:
            continue
        change = (wide[k] - wide[REFERENCE]).dropna()
        if change.empty:
            continue
        rows.append(
            {
                "outcome": outcome,
                "label": OUTCOMES[outcome],
                "event_time": k,
                "n_persons": int(change.shape[0]),
                "mean_change": float(change.mean()),
                "se_change": float(change.std(ddof=1) / np.sqrt(change.shape[0])) if change.shape[0] > 1 else np.nan,
            }
        )
    return pd.DataFrame(rows)


def write_support(df: pd.DataFrame) -> None:
    support = (
        df[df["event_time"].between(*WINDOW)]
        .groupby("event_time")
        .agg(
            rows=("pid", "size"),
            persons=("pid", "nunique"),
            mean_age=("age", "mean"),
            mental_health_mcs_obs=("mental_health_mcs", "count"),
            physical_health_pcs_obs=("physical_health_pcs", "count"),
            physical_functioning_obs=("physical_functioning_nbs", "count"),
            self_rated_health_obs=("self_rated_health", "count"),
            health_satisfaction_obs=("health_satisfaction", "count"),
            life_satisfaction_obs=("life_satisfaction", "count"),
            worried_last4w_obs=("worried_last4w", "count"),
            happy_last4w_obs=("happy_last4w", "count"),
            sad_last4w_obs=("sad_last4w", "count"),
            income_obs=("hh_postgov_income", "count"),
            widow_pension_obs=("widows_or_orphans_pension", "count"),
        )
        .reset_index()
    )
    support.to_csv(TABLES / "soep_widowhood_event_time_support.csv", index=False)


def write_variable_audit() -> None:
    pd.DataFrame(VARIABLE_AUDIT).to_csv(TABLES / "soep_widowhood_variable_audit.csv", index=False)


def plot_results(results: pd.DataFrame) -> None:
    plot_outcomes = ["mental_health_mcs", "physical_health_pcs", "physical_functioning_nbs", "log_hh_postgov_income"]
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.0), sharex=True)
    axes = axes.ravel()
    for ax, outcome in zip(axes, plot_outcomes):
        sub = results[results["outcome"].eq(outcome)].sort_values("event_time")
        ax.axhline(0, color="#333333", lw=0.8)
        ax.axvline(0, color="#777777", lw=0.8, ls="--")
        ax.errorbar(sub["event_time"], sub["coef"], yerr=1.96 * sub["se"], marker="o", capsize=3)
        ax.set_title(OUTCOMES[outcome])
        ax.grid(axis="y", alpha=0.25)
    fig.supxlabel("Years relative to spouse death")
    fig.supylabel("Coefficient relative to t=-1")
    fig.tight_layout()
    fig.savefig(FIGURES / "soep_widowhood_event_study_main.png", dpi=180)
    plt.close(fig)


def write_memo(results: pd.DataFrame, pairwise: pd.DataFrame, support: pd.DataFrame) -> None:
    focus = results[results["event_time"].isin([0, 1, 2])].copy()
    focus_table = focus[["outcome", "event_time", "coef", "se", "n_persons"]].to_string(index=False)
    pair_table = pairwise[pairwise["event_time"].isin([0, 1, 2])][
        ["outcome", "event_time", "n_persons", "mean_change", "se_change"]
    ].to_string(index=False)
    lines = [
        "# SOEP widowhood event-study first audit",
        "",
        "Construction: survivor is linked to the partner observed before death using `pgen.pgpartnr`; partner death year comes from `ppathl.todjahr`; the survivor is then followed in all available SOEP person-years.",
        "",
        "Main outputs:",
        "",
        "- `tables/soep_widowhood_event_time_support.csv`",
        "- `tables/soep_widowhood_event_study_results.csv`",
        "- `tables/soep_widowhood_pairwise_changes.csv`",
        "- `tables/soep_widowhood_variable_audit.csv`",
        "- `figures/soep_widowhood_event_study_main.png`",
        "",
        "Variable audit correction dated 2026-07-05: the initial exploratory run incorrectly read `d11101` as household income, but SOEP labels it as age; the corrected household income variable is `i11102`. The initial run also used `plh0173` as self-rated health, but SOEP labels it as satisfaction with work; the corrected self-rated health variable is `ple0008`.",
        "",
        "Event-study coefficients at t=0, t=+1 and t=+2:",
        "",
        "```",
        focus_table,
        "```",
        "",
        "Pairwise changes from t=-1:",
        "",
        "```",
        pair_table,
        "```",
        "",
    ]
    (DOCS / "soep_widowhood_first_audit.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    write_variable_audit()
    panel = build_panel()
    panel.to_parquet(TABLES / "soep_widowhood_panel.parquet", index=False)
    panel.to_csv(TABLES / "soep_widowhood_panel_sample.csv", index=False)
    write_support(panel)
    support = pd.read_csv(TABLES / "soep_widowhood_event_time_support.csv")

    results = pd.concat([estimate_event_study(panel, outcome) for outcome in OUTCOMES], ignore_index=True)
    results.to_csv(TABLES / "soep_widowhood_event_study_results.csv", index=False)

    pairwise = pd.concat([pairwise_changes(panel, outcome) for outcome in OUTCOMES], ignore_index=True)
    pairwise.to_csv(TABLES / "soep_widowhood_pairwise_changes.csv", index=False)

    plot_results(results)
    write_memo(results, pairwise, support)
    print(f"Wrote SOEP widowhood outputs to {OUT}")


if __name__ == "__main__":
    main()
