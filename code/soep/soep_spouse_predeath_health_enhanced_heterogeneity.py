from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "SOEP"
TABLES = OUT / "tables"
FIGURES = OUT / "figures"
DOCS = OUT / "docs"

PANEL = TABLES / "soep_widowhood_panel.parquet"
MEASURES = TABLES / "soep_spouse_predeath_health_measures.csv"

OUTCOMES = ["life_satisfaction", "worried_last4w", "happy_last4w", "sad_last4w"]
OUTCOME_LABELS = {
    "life_satisfaction": "Life satisfaction",
    "worried_last4w": "Worried/anxious",
    "happy_last4w": "Happy",
    "sad_last4w": "Sad",
}
REFERENCE = -1
TARGETS = [0, 1, 2, 3]


def add_groups(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    definitions = []
    df = df.copy()

    srh = "pl_ple0008_predeath"
    df["spouse_srh_group"] = np.select(
        [df[srh].between(1, 3), df[srh].between(4, 5)],
        ["good_fair", "poor_bad"],
        default="missing",
    )
    definitions.append(
        {
            "group_var": "spouse_srh_group",
            "measure": srh,
            "definition": "Self-rated current health: 1-3 good/fair vs 4-5 poor/bad.",
        }
    )

    for measure, group_var, label in [
        ("health_pcs_predeath", "spouse_pcs_tercile_group", "SF-12 physical component"),
        ("health_pf_nbs_predeath", "spouse_pf_tercile_group", "SF-12 physical functioning"),
        ("health_gh_nbs_predeath", "spouse_gh_tercile_group", "SF-12 general health"),
    ]:
        observed = df[measure].dropna()
        low_cut = observed.quantile(1 / 3)
        high_cut = observed.quantile(2 / 3)
        df[group_var] = np.select(
            [df[measure].le(low_cut), df[measure].ge(high_cut)],
            ["low_health", "high_health"],
            default="middle_missing",
        )
        definitions.append(
            {
                "group_var": group_var,
                "measure": measure,
                "definition": f"{label}: bottom tercile vs top tercile among observed spouses; cutpoints {low_cut:.3f}, {high_cut:.3f}.",
            }
        )

    definitions_df = pd.DataFrame(definitions)
    return df, definitions_df


def support_table(df: pd.DataFrame, definitions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for row in definitions.itertuples(index=False):
        for group, g in df.drop_duplicates("pid").groupby(row.group_var, dropna=False):
            rows.append(
                {
                    "group_var": row.group_var,
                    "group": group,
                    "persons": int(g["pid"].nunique()),
                }
            )
    return pd.DataFrame(rows)


def paired_changes(df: pd.DataFrame, definitions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for row in definitions.itertuples(index=False):
        usable_groups = [g for g in df[row.group_var].dropna().unique() if g not in ["missing", "middle_missing"]]
        for outcome in OUTCOMES:
            for group in sorted(usable_groups):
                g = df[df[row.group_var].eq(group)]
                wide = g[g["event_time"].between(-5, 5)].pivot_table(
                    index="pid", columns="event_time", values=outcome, aggfunc="first"
                )
                if REFERENCE not in wide.columns:
                    continue
                for target in TARGETS:
                    if target not in wide.columns:
                        continue
                    change = (wide[target] - wide[REFERENCE]).dropna()
                    rows.append(
                        {
                            "group_var": row.group_var,
                            "outcome": outcome,
                            "group": group,
                            "target_event_time": target,
                            "n_persons": int(change.shape[0]),
                            "mean_change": float(change.mean()) if not change.empty else np.nan,
                            "se_change": float(change.std(ddof=1) / np.sqrt(change.shape[0]))
                            if change.shape[0] > 1
                            else np.nan,
                        }
                    )
    return pd.DataFrame(rows)


def raw_means(df: pd.DataFrame, definitions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    base = df[df["event_time"].between(-5, 5)].copy()
    for row in definitions.itertuples(index=False):
        usable_groups = [g for g in base[row.group_var].dropna().unique() if g not in ["missing", "middle_missing"]]
        for outcome in OUTCOMES:
            for (group, event_time), g in base[base[row.group_var].isin(usable_groups)].groupby(
                [row.group_var, "event_time"]
            ):
                x = g[outcome].dropna()
                rows.append(
                    {
                        "group_var": row.group_var,
                        "outcome": outcome,
                        "group": group,
                        "event_time": int(event_time),
                        "n": int(x.shape[0]),
                        "mean": float(x.mean()) if not x.empty else np.nan,
                    }
                )
    return pd.DataFrame(rows)


def plot_group(paired: pd.DataFrame, group_var: str, filename: str, title: str) -> None:
    sub_all = paired[paired["group_var"].eq(group_var)].copy()
    colors = {"good_fair": "#2B6CB0", "poor_bad": "#C05621", "high_health": "#2B6CB0", "low_health": "#C05621"}
    labels = {
        "good_fair": "Spouse good/fair health",
        "poor_bad": "Spouse poor/bad health",
        "high_health": "Spouse high pre-death health",
        "low_health": "Spouse low pre-death health",
    }
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.8), sharex=True)
    axes = axes.ravel()
    for ax, outcome in zip(axes, OUTCOMES):
        for group in sorted(sub_all["group"].dropna().unique()):
            sub = sub_all[(sub_all["outcome"].eq(outcome)) & (sub_all["group"].eq(group))]
            sub = sub.sort_values("target_event_time")
            ax.errorbar(
                sub["target_event_time"],
                sub["mean_change"],
                yerr=1.96 * sub["se_change"],
                marker="o",
                capsize=3,
                lw=1.6,
                color=colors.get(group),
                label=labels.get(group, group),
            )
        ax.axhline(0, color="#333333", lw=0.8)
        ax.axvline(0, color="#777777", lw=0.8, ls="--")
        ax.set_title(OUTCOME_LABELS[outcome])
        ax.set_xlabel("Event time")
        ax.set_ylabel("Paired change vs t=-1")
        ax.grid(axis="y", alpha=0.25)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    axes[0].legend(frameon=False, fontsize=9)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=200)
    plt.close(fig)


def write_memo(definitions: pd.DataFrame, support: pd.DataFrame, paired: pd.DataFrame) -> None:
    focus = paired[paired["target_event_time"].isin([0, 1, 2])].copy()
    focus = focus[focus["group_var"].isin(["spouse_srh_group", "spouse_pcs_tercile_group"])]
    lines = [
        "# SOEP Enhanced Spouse Pre-Death Health Heterogeneity",
        "",
        "This module compares the original self-rated-health split with standardized SF-12 physical health measures for the deceased spouse before death.",
        "",
        "Group definitions:",
        "",
        "```",
        definitions.to_string(index=False),
        "```",
        "",
        "Support:",
        "",
        "```",
        support.to_string(index=False),
        "```",
        "",
        "Selected paired changes relative to survivor `t=-1`:",
        "",
        "```",
        focus.to_string(index=False),
        "```",
        "",
        "Generated outputs:",
        "",
        "- `tables/soep_spouse_predeath_health_enhanced_support.csv`",
        "- `tables/soep_spouse_predeath_health_enhanced_pairwise_changes.csv`",
        "- `tables/soep_spouse_predeath_health_enhanced_raw_means.csv`",
        "- `figures/soep_spouse_predeath_health_pairwise_srh.png`",
        "- `figures/soep_spouse_predeath_health_pairwise_pcs.png`",
        "",
    ]
    (DOCS / "soep_spouse_predeath_health_enhanced_heterogeneity.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    panel = pd.read_parquet(PANEL)
    measures = pd.read_csv(MEASURES)
    for col in ["pid", "partner_pid"]:
        panel[col] = panel[col].astype(str)
        measures[col] = measures[col].astype(str)
    panel["partner_death_year"] = panel["partner_death_year"].astype(int)
    measures["partner_death_year"] = measures["partner_death_year"].astype(int)
    df = panel.merge(measures, on=["pid", "partner_pid", "partner_death_year"], how="left")
    df, definitions = add_groups(df)
    support = support_table(df, definitions)
    paired = paired_changes(df, definitions)
    means = raw_means(df, definitions)

    definitions.to_csv(TABLES / "soep_spouse_predeath_health_enhanced_definitions.csv", index=False)
    support.to_csv(TABLES / "soep_spouse_predeath_health_enhanced_support.csv", index=False)
    paired.to_csv(TABLES / "soep_spouse_predeath_health_enhanced_pairwise_changes.csv", index=False)
    means.to_csv(TABLES / "soep_spouse_predeath_health_enhanced_raw_means.csv", index=False)

    plot_group(paired, "spouse_srh_group", "soep_spouse_predeath_health_pairwise_srh.png", "SOEP paired changes by spouse self-rated pre-death health")
    plot_group(paired, "spouse_pcs_tercile_group", "soep_spouse_predeath_health_pairwise_pcs.png", "SOEP paired changes by spouse SF-12 physical pre-death health")
    plot_group(paired, "spouse_pf_tercile_group", "soep_spouse_predeath_health_pairwise_pf.png", "SOEP paired changes by spouse physical functioning pre-death health")
    plot_group(paired, "spouse_gh_tercile_group", "soep_spouse_predeath_health_pairwise_gh.png", "SOEP paired changes by spouse general pre-death health")
    write_memo(definitions, support, paired)
    print("Wrote enhanced SOEP spouse pre-death health heterogeneity outputs")


if __name__ == "__main__":
    main()
