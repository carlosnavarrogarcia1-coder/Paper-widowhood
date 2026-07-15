from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "SOEP" / "tables"
DOCS = ROOT / "SOEP" / "docs"
SOURCE = Path(r"C:\Users\carlo\Desktop\older workers paper\SOEP V41\extracted\CSV\soepdata")
PL = SOURCE / "pl.csv"
PANEL = TABLES / "soep_widowhood_panel.parquet"

OUTCOMES = ["life_satisfaction", "worried_last4w", "happy_last4w", "sad_last4w", "mental_health_mcs"]
EVENT_TIMES = list(range(-5, 6))
REFERENCE = -1


def load_spouse_prior_health(panel: pd.DataFrame) -> pd.DataFrame:
    links = panel[["pid", "partner_pid", "partner_death_year"]].drop_duplicates().copy()
    links["partner_pid"] = links["partner_pid"].astype(str)
    links["pre_year_1"] = links["partner_death_year"].astype(int) - 1
    links["pre_year_2"] = links["partner_death_year"].astype(int) - 2

    con = duckdb.connect()
    partner_health = con.execute(
        f"""
        select pid as partner_pid, cast(syear as int) as syear,
               try_cast(ple0008 as int) as spouse_self_rated_health
        from read_csv_auto('{PL}', all_varchar=true)
        where try_cast(ple0008 as int) between 1 and 5
        """
    ).fetchdf()
    con.close()
    partner_health["partner_pid"] = partner_health["partner_pid"].astype(str)

    h1 = partner_health.rename(
        columns={"syear": "pre_year_1", "spouse_self_rated_health": "spouse_health_tminus1"}
    )
    h2 = partner_health.rename(
        columns={"syear": "pre_year_2", "spouse_self_rated_health": "spouse_health_tminus2"}
    )
    out = links.merge(h1, on=["partner_pid", "pre_year_1"], how="left")
    out = out.merge(h2, on=["partner_pid", "pre_year_2"], how="left")
    out["spouse_prior_health"] = out["spouse_health_tminus1"].combine_first(out["spouse_health_tminus2"])
    out["spouse_prior_health_timing"] = np.select(
        [out["spouse_health_tminus1"].notna(), out["spouse_health_tminus2"].notna()],
        ["t-1", "t-2"],
        default="missing",
    )
    out["spouse_prior_health_group"] = np.select(
        [
            out["spouse_prior_health"].isin([1, 2, 3]),
            out["spouse_prior_health"].isin([4, 5]),
        ],
        ["good_fair", "poor_bad"],
        default="missing",
    )
    return out[
        [
            "pid",
            "partner_pid",
            "partner_death_year",
            "spouse_health_tminus1",
            "spouse_health_tminus2",
            "spouse_prior_health",
            "spouse_prior_health_timing",
            "spouse_prior_health_group",
        ]
    ]


def paired_changes_by_group(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for outcome in OUTCOMES:
        for group, g in df[df["spouse_prior_health_group"].isin(["good_fair", "poor_bad"])].groupby(
            "spouse_prior_health_group"
        ):
            wide = g[g["event_time"].between(-5, 5)].pivot_table(
                index="pid", columns="event_time", values=outcome, aggfunc="first"
            )
            if REFERENCE not in wide.columns:
                continue
            for target in [0, 1, 2, 3]:
                if target not in wide.columns:
                    continue
                change = (wide[target] - wide[REFERENCE]).dropna()
                rows.append(
                    {
                        "outcome": outcome,
                        "spouse_prior_health_group": group,
                        "target_event_time": target,
                        "n_persons": int(change.shape[0]),
                        "mean_change": float(change.mean()) if not change.empty else np.nan,
                        "se_change": float(change.std(ddof=1) / np.sqrt(change.shape[0]))
                        if change.shape[0] > 1
                        else np.nan,
                    }
                )
    return pd.DataFrame(rows)


def raw_means_by_group(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    sub = df[df["event_time"].between(-5, 5) & df["spouse_prior_health_group"].isin(["good_fair", "poor_bad"])]
    for outcome in OUTCOMES:
        for (group, event_time), g in sub.groupby(["spouse_prior_health_group", "event_time"]):
            x = g[outcome].dropna()
            rows.append(
                {
                    "outcome": outcome,
                    "spouse_prior_health_group": group,
                    "event_time": int(event_time),
                    "n": int(x.shape[0]),
                    "mean": float(x.mean()) if not x.empty else np.nan,
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    panel = pd.read_parquet(PANEL)
    spouse_health = load_spouse_prior_health(panel)
    df = panel.merge(spouse_health[["pid", "spouse_prior_health_group", "spouse_prior_health_timing"]], on="pid", how="left")

    support = (
        df.drop_duplicates("pid")
        .groupby(["spouse_prior_health_group", "spouse_prior_health_timing"], dropna=False)
        .agg(persons=("pid", "nunique"))
        .reset_index()
    )
    event_support = (
        df[df["event_time"].between(-5, 5)]
        .groupby(["spouse_prior_health_group", "event_time"], dropna=False)
        .agg(persons=("pid", "nunique"), life_satisfaction_obs=("life_satisfaction", "count"), mcs_obs=("mental_health_mcs", "count"))
        .reset_index()
    )
    paired = paired_changes_by_group(df)
    means = raw_means_by_group(df)

    spouse_health.to_csv(TABLES / "soep_spouse_prior_health_assignment.csv", index=False)
    support.to_csv(TABLES / "soep_spouse_prior_health_support.csv", index=False)
    event_support.to_csv(TABLES / "soep_spouse_prior_health_event_support.csv", index=False)
    paired.to_csv(TABLES / "soep_spouse_prior_health_pairwise_changes.csv", index=False)
    means.to_csv(TABLES / "soep_spouse_prior_health_raw_means.csv", index=False)

    focus = paired[paired["target_event_time"].isin([0, 1, 2])]
    memo = [
        "# SOEP Heterogeneity By Spouse Prior Health",
        "",
        "Spouse prior health is measured using the deceased partner's `pl.ple0008` current health before death. The preferred measure is partner health at `death_year - 1`; if missing, partner health at `death_year - 2` is used.",
        "",
        "Groups:",
        "",
        "- `good_fair`: spouse prior health 1-3: very good, good, satisfactory.",
        "- `poor_bad`: spouse prior health 4-5: poor, bad.",
        "",
        "## Assignment Support",
        "",
        "```",
        support.to_string(index=False),
        "```",
        "",
        "## Paired Changes Relative To Survivor t=-1",
        "",
        "```",
        focus.to_string(index=False),
        "```",
        "",
        "Generated outputs:",
        "",
        "- `tables/soep_spouse_prior_health_assignment.csv`",
        "- `tables/soep_spouse_prior_health_support.csv`",
        "- `tables/soep_spouse_prior_health_event_support.csv`",
        "- `tables/soep_spouse_prior_health_pairwise_changes.csv`",
        "- `tables/soep_spouse_prior_health_raw_means.csv`",
        "",
    ]
    (DOCS / "soep_spouse_prior_health_heterogeneity.md").write_text("\n".join(memo), encoding="utf-8")
    print("Wrote SOEP spouse prior health heterogeneity outputs")


if __name__ == "__main__":
    main()
