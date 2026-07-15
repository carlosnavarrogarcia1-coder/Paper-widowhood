from __future__ import annotations

from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyhdfe


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "SOEP"
TABLES = OUT / "tables"
FIGURES = OUT / "figures"
DOCS = OUT / "docs"

SOURCE = Path(r"C:\Users\carlo\Desktop\older workers paper\SOEP V41\extracted\CSV\soepdata")
PGEN = SOURCE / "pgen.csv"
PPATHL = SOURCE / "ppathl.csv"
PEQUIV = SOURCE / "pequiv.csv"
PL = SOURCE / "pl.csv"

WINDOW = (-5, 5)
REFERENCE = -1
EVENT_TIMES = [k for k in range(WINDOW[0], WINDOW[1] + 1) if k != REFERENCE]
MIN_CELL = 20
COHORT_BIN_WIDTH = 10

OUTCOMES = {
    "life_satisfaction": "Life satisfaction",
    "worried_last4w": "Worried/anxious last 4 weeks",
    "happy_last4w": "Happy last 4 weeks",
    "sad_last4w": "Sad last 4 weeks",
    "log_hh_postgov_income": "Log household post-government income",
    "widow_pension_any": "Widow/orphan pension",
}


def ensure_dirs() -> None:
    for path in [TABLES, FIGURES, DOCS]:
        path.mkdir(parents=True, exist_ok=True)


def build_sa_panel() -> pd.DataFrame:
    query = f"""
    with pgen_all as (
        select pid, hid, cast(syear as int) as syear, pgfamstd, pgpartnr
        from read_csv_auto('{PGEN}', all_varchar=true)
        where try_cast(syear as int) between 1984 and 2024
    ),
    partnered as (
        select *
        from pgen_all
        where pgpartnr not in ('-1','-2','-3','0','')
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
        from partnered p
        join death d on p.pgpartnr=d.partner_pid
        where p.syear <= d.partner_death_year
        group by p.pid, p.pgpartnr, d.partner_death_year
    ),
    assigned as (
        select *,
               row_number() over(partition by pid order by last_seen_partner desc, partner_death_year) as rn
        from candidate
    ),
    ever_partnered as (
        select distinct pid
        from partnered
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
    pl as (
        select pid, cast(syear as int) as syear,
               try_cast(plh0182 as double) as life_satisfaction,
               try_cast(plh0185 as double) as worried_last4w,
               try_cast(plh0186 as double) as happy_last4w,
               try_cast(plh0187 as double) as sad_last4w
        from read_csv_auto('{PL}', all_varchar=true)
    )
    select pg.pid, pg.hid, pg.syear, pg.pgfamstd, pg.pgpartnr,
           ass.partner_pid, ass.partner_death_year as cohort,
           case when ass.partner_death_year is null then 0 else 1 end as ever_treated,
           case when ass.partner_death_year is null then null else pg.syear - ass.partner_death_year end as event_time,
           pp.sex, pp.birth_year, pg.syear - pp.birth_year as age,
           pe.hh_postgov_income, pe.widows_or_orphans_pension,
           pl.life_satisfaction, pl.worried_last4w, pl.happy_last4w, pl.sad_last4w
    from pgen_all pg
    join ever_partnered ep on pg.pid=ep.pid
    left join assigned ass on pg.pid=ass.pid and ass.rn=1
    left join ppath pp on pg.pid=pp.pid and pg.syear=pp.syear
    left join pequiv pe on pg.pid=pe.pid and pg.syear=pe.syear
    left join pl on pg.pid=pl.pid and pg.syear=pl.syear
    """
    con = duckdb.connect()
    df = con.execute(query).fetchdf()
    con.close()

    for col in [
        "hh_postgov_income",
        "widows_or_orphans_pension",
        "life_satisfaction",
        "worried_last4w",
        "happy_last4w",
        "sad_last4w",
    ]:
        df.loc[df[col] < 0, col] = np.nan

    df = df[df["age"].between(50, 95)].copy()
    df["cohort"] = df["cohort"].astype("Int64")
    df["event_time"] = df["event_time"].astype("Int64")
    df["age_sq_centered"] = (df["age"] - df["age"].mean()) ** 2
    df["log_hh_postgov_income"] = np.log(df["hh_postgov_income"].where(df["hh_postgov_income"] > 0))
    df["widow_pension_any"] = np.where(
        df["widows_or_orphans_pension"].notna(), (df["widows_or_orphans_pension"] > 0).astype(float), np.nan
    )

    treated_window = df["ever_treated"].eq(1) & df["event_time"].between(*WINDOW)
    never = df["ever_treated"].eq(0)
    return df[treated_window | never].copy()


def absorb_fixed_effects(df: pd.DataFrame, cols: list[str], id_col: str, time_col: str) -> pd.DataFrame:
    ids = df[[id_col, time_col]].to_numpy()
    algorithm = pyhdfe.create(ids, drop_singletons=False)
    residualized = algorithm.residualize(df[cols].astype(float).to_numpy())
    return pd.DataFrame(residualized, columns=cols, index=df.index)


def cluster_covariance(X: np.ndarray, residual: np.ndarray, cluster: pd.Series, xtx_inv: np.ndarray) -> np.ndarray:
    meat = np.zeros((X.shape[1], X.shape[1]))
    codes, _ = pd.factorize(cluster, sort=False)
    for code in np.unique(codes):
        pos = np.flatnonzero(codes == code)
        score = X[pos].T @ residual[pos]
        meat += np.outer(score, score)
    return xtx_inv @ meat @ xtx_inv


def make_interactions(sample: pd.DataFrame) -> tuple[pd.DataFrame, list[str], pd.DataFrame]:
    treated = sample[sample["ever_treated"].eq(1)].copy()
    treated["cohort_bin"] = (treated["cohort"].astype(int) // COHORT_BIN_WIDTH) * COHORT_BIN_WIDTH
    support = (
        treated[treated["event_time"].isin(EVENT_TIMES)]
        .groupby(["cohort_bin", "event_time"], dropna=True)
        .agg(n_obs=("pid", "size"), n_persons=("pid", "nunique"))
        .reset_index()
    )
    support = support[support["n_persons"] >= MIN_CELL].copy()
    support["col"] = support.apply(lambda r: f"c{int(r['cohort_bin'])}_e{int(r['event_time'])}", axis=1)
    sample["cohort_bin"] = np.nan
    cohort_mask = sample["cohort"].notna()
    sample.loc[cohort_mask, "cohort_bin"] = (
        sample.loc[cohort_mask, "cohort"].astype(int) // COHORT_BIN_WIDTH
    ) * COHORT_BIN_WIDTH

    interaction_cols = []
    for row in support.itertuples(index=False):
        col = row.col
        sample[col] = (
            sample["ever_treated"].eq(1)
            & sample["cohort_bin"].eq(row.cohort_bin)
            & sample["event_time"].eq(row.event_time)
        ).astype(float)
        interaction_cols.append(col)
    return sample, interaction_cols, support


def estimate_sa(df: pd.DataFrame, outcome: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    sample = df.dropna(subset=[outcome, "pid", "syear", "age_sq_centered"]).copy()
    sample, interaction_cols, support = make_interactions(sample)
    x_cols = interaction_cols + ["age_sq_centered"]
    model = sample[["pid", "syear", outcome] + x_cols].dropna().copy()
    demeaned = absorb_fixed_effects(model, [outcome] + x_cols, "pid", "syear")

    y = demeaned[outcome].to_numpy(float)
    X_full = demeaned[x_cols].to_numpy(float)
    keep = np.nanstd(X_full, axis=0) > 1e-12
    x_names = [x for x, flag in zip(x_cols, keep) if flag]
    X = X_full[:, keep]

    xtx_inv = np.linalg.pinv(X.T @ X)
    beta = xtx_inv @ X.T @ y
    resid = y - X @ beta
    cov = cluster_covariance(X, resid, model["pid"], xtx_inv)

    beta_map = dict(zip(x_names, beta))
    pos_map = {name: i for i, name in enumerate(x_names)}
    cell_rows = []
    for row in support.itertuples(index=False):
        if row.col not in beta_map:
            continue
        i = pos_map[row.col]
        cell_rows.append(
            {
                "outcome": outcome,
                "cohort_bin": int(row.cohort_bin),
                "event_time": int(row.event_time),
                "cell": row.col,
                "coef": float(beta_map[row.col]),
                "se": float(np.sqrt(max(cov[i, i], 0.0))),
                "n_cell_persons": int(row.n_persons),
                "n_model_obs": int(len(model)),
                "n_model_persons": int(model["pid"].nunique()),
            }
        )
    cells = pd.DataFrame(cell_rows)

    agg_rows = []
    for event_time, g in cells.groupby("event_time"):
        idx = [pos_map[c] for c in g["cell"] if c in pos_map]
        if not idx:
            continue
        weights = g["n_cell_persons"].to_numpy(float)
        weights = weights / weights.sum()
        coefs = g["coef"].to_numpy(float)
        w_full = np.zeros(len(x_names))
        for j, w in zip(idx, weights):
            w_full[j] = w
        se = float(np.sqrt(max(w_full @ cov @ w_full, 0.0)))
        coef = float(np.sum(weights * coefs))
        agg_rows.append(
            {
                "outcome": outcome,
                "label": OUTCOMES[outcome],
                "event_time": int(event_time),
                "reference": REFERENCE,
                "coef": coef,
                "se": se,
                "t_stat": coef / se if se > 0 else np.nan,
                "n_cohort_bins": int(g["cohort_bin"].nunique()),
                "n_cell_persons": int(g["n_cell_persons"].sum()),
                "n_model_obs": int(cells["n_model_obs"].iloc[0]) if not cells.empty else len(model),
                "n_model_persons": int(cells["n_model_persons"].iloc[0]) if not cells.empty else model["pid"].nunique(),
            }
        )
    return pd.DataFrame(agg_rows), cells


def write_support(df: pd.DataFrame) -> None:
    rows = []
    rows.append({"group": "never_treated", "persons": int(df[df["ever_treated"].eq(0)]["pid"].nunique()), "rows": int(df[df["ever_treated"].eq(0)].shape[0])})
    rows.append({"group": "treated_in_window", "persons": int(df[df["ever_treated"].eq(1)]["pid"].nunique()), "rows": int(df[df["ever_treated"].eq(1)].shape[0])})
    pd.DataFrame(rows).to_csv(TABLES / "soep_sa_never_treated_support.csv", index=False)

    event_support = (
        df[df["ever_treated"].eq(1)]
        .groupby("event_time")
        .agg(persons=("pid", "nunique"), rows=("pid", "size"))
        .reset_index()
    )
    event_support.to_csv(TABLES / "soep_sa_treated_event_support.csv", index=False)


def plot_sa(results: pd.DataFrame) -> None:
    outcomes = list(OUTCOMES)
    fig, axes = plt.subplots(3, 2, figsize=(11, 10.5), sharex=True)
    axes = axes.ravel()
    for ax, outcome in zip(axes, outcomes):
        sub = results[results["outcome"].eq(outcome)].sort_values("event_time")
        ax.axhline(0, color="#333333", lw=0.8)
        ax.axvline(0, color="#777777", lw=0.8, ls="--")
        ax.errorbar(sub["event_time"], sub["coef"], yerr=1.96 * sub["se"], marker="o", capsize=3, lw=1.5)
        ax.set_title(OUTCOMES[outcome])
        ax.set_xlabel("Event time")
        ax.set_ylabel("IW coefficient vs t=-1")
        ax.grid(axis="y", alpha=0.25)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    fig.suptitle("SOEP Sun-Abraham IW event study with never-treated controls")
    fig.tight_layout()
    fig.savefig(FIGURES / "soep_sa_never_treated_all_outcomes.png", dpi=200)
    plt.close(fig)

    wellbeing = ["life_satisfaction", "worried_last4w", "happy_last4w", "sad_last4w"]
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.5), sharex=True)
    axes = axes.ravel()
    for ax, outcome in zip(axes, wellbeing):
        sub = results[results["outcome"].eq(outcome)].sort_values("event_time")
        ax.axhline(0, color="#333333", lw=0.8)
        ax.axvline(0, color="#777777", lw=0.8, ls="--")
        ax.errorbar(sub["event_time"], sub["coef"], yerr=1.96 * sub["se"], marker="o", capsize=3, lw=1.5)
        ax.set_title(OUTCOMES[outcome])
        ax.set_xlabel("Event time")
        ax.set_ylabel("IW coefficient vs t=-1")
        ax.grid(axis="y", alpha=0.25)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    fig.suptitle("SOEP Sun-Abraham IW event study with never-treated controls")
    fig.tight_layout()
    fig.savefig(FIGURES / "soep_sa_never_treated_wellbeing.png", dpi=200)
    plt.close(fig)


def write_memo(results: pd.DataFrame, support: pd.DataFrame) -> None:
    focus = results[results["event_time"].isin([-3, -2, 0, 1, 2, 3])].copy()
    lines = [
        "# SOEP Sun-Abraham Event Study With Never-Treated Controls",
        "",
        "Estimator: interaction-weighted event study in the spirit of Sun and Abraham. Treated units are assigned to 10-year cohort bins by year of spouse death. Controls are ever-partnered individuals with no assigned spouse death in the observed panel. The model includes individual fixed effects, year fixed effects, and centered age squared. Reference event time is `t=-1`.",
        "",
        "Implementation note: cohort-bin x event-time cells with fewer than 20 treated persons are omitted before aggregation. Event-time coefficients aggregate cohort-bin-specific coefficients using treated cell person counts as weights.",
        "",
        "Support:",
        "",
        "```",
        support.to_string(index=False),
        "```",
        "",
        "Selected coefficients:",
        "",
        "```",
        focus[["outcome", "event_time", "coef", "se", "t_stat", "n_cohort_bins", "n_cell_persons", "n_model_persons"]].to_string(index=False),
        "```",
        "",
        "Outputs:",
        "",
        "- `tables/soep_sa_never_treated_panel.parquet`",
        "- `tables/soep_sa_never_treated_results.csv`",
        "- `tables/soep_sa_never_treated_cells.csv`",
        "- `tables/soep_sa_never_treated_support.csv`",
        "- `figures/soep_sa_never_treated_wellbeing.png`",
        "",
    ]
    (DOCS / "soep_sa_never_treated_results.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    panel_path = TABLES / "soep_sa_never_treated_panel.parquet"
    if panel_path.exists():
        panel = pd.read_parquet(panel_path)
    else:
        panel = build_sa_panel()
        panel.to_parquet(panel_path, index=False)
    write_support(panel)
    support = pd.read_csv(TABLES / "soep_sa_never_treated_support.csv")

    all_results = []
    all_cells = []
    for outcome in OUTCOMES:
        print(f"Estimating {outcome}", flush=True)
        result, cells = estimate_sa(panel, outcome)
        all_results.append(result)
        all_cells.append(cells)
    results = pd.concat(all_results, ignore_index=True)
    cells = pd.concat(all_cells, ignore_index=True)
    results.to_csv(TABLES / "soep_sa_never_treated_results.csv", index=False)
    cells.to_csv(TABLES / "soep_sa_never_treated_cells.csv", index=False)
    plot_sa(results)
    write_memo(results, support)
    print("Wrote SOEP Sun-Abraham never-treated outputs")


if __name__ == "__main__":
    main()
