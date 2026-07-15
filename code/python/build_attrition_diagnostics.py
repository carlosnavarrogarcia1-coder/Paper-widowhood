from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "viudedad DiD"
OUT_TABLES = DATA / "a. salidas_paper" / "tables"
OUT_FIGS = DATA / "a. salidas_paper" / "figures"
OUT_TABLES.mkdir(parents=True, exist_ok=True)
OUT_FIGS.mkdir(parents=True, exist_ok=True)

PANEL = DATA / "widowhood_panel_partner_predeath_health.csv"
OUTCOMES = [
    "eurod",
    "casp",
    "adl",
    "iadl",
    "log_equiv_household_income",
    "formal_home_care",
    "any_formal_care",
    "nursing_home_12m",
]


def weighted_mean(values: pd.Series, weights: pd.Series) -> float:
    mask = values.notna() & weights.notna() & (weights > 0)
    if not mask.any():
        return float("nan")
    return float((values[mask] * weights[mask]).sum() / weights[mask].sum())


def summarize(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    rows = []
    for keys, g in df.groupby(by, dropna=False):
        if not isinstance(keys, tuple):
            keys = (keys,)
        row = dict(zip(by, keys))
        row["rows"] = len(g)
        row["persons"] = g["mergeid"].nunique()
        row["share_any_outcome_observed"] = g["any_outcome_observed"].mean()
        row["share_eurod_observed"] = g["eurod"].notna().mean()
        row["share_casp_observed"] = g["casp"].notna().mean()
        row["share_function_observed"] = g[["adl", "iadl"]].notna().any(axis=1).mean()
        row["share_income_observed"] = g["log_equiv_household_income"].notna().mean()
        rows.append(row)
    return pd.DataFrame(rows)


def plot_overall(summary: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    x = summary["event_time_years"]
    series = [
        ("Any headline outcome", "share_any_outcome_observed", "#2B6CB0"),
        ("EURO-D", "share_eurod_observed", "#2F855A"),
        ("Income", "share_income_observed", "#C05621"),
        ("ADL/IADL", "share_function_observed", "#805AD5"),
    ]
    for label, col, color in series:
        ax.plot(x, summary[col], marker="o", lw=2, ms=4, label=label, color=color)
    ax.axvline(0, color="#777777", lw=0.9, ls="--")
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("Years since widowhood")
    ax.set_ylabel("Share observed")
    ax.set_title("Observation rates around widowhood", weight="bold")
    ax.grid(axis="y", color="#E6E8EB")
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    ax.legend(frameon=False, ncol=2, loc="lower left")
    fig.tight_layout()
    for ext in ["svg", "png"]:
        fig.savefig(OUT_FIGS / f"figure_attrition_observation_rates.{ext}", dpi=220, bbox_inches="tight")
    plt.close(fig)


def plot_by_partner_health(summary: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    labels = {
        "anticipable_health_decline": "Prior spouse deterioration",
        "less_anticipable": "No recent deterioration observed",
    }
    colors = {
        "anticipable_health_decline": "#2B6CB0",
        "less_anticipable": "#C05621",
    }
    for group, g in summary.groupby("partner_death_anticipability_group"):
        g = g.sort_values("event_time_years")
        ax.plot(
            g["event_time_years"],
            g["share_any_outcome_observed"],
            marker="o",
            lw=2,
            ms=4,
            label=labels.get(group, str(group)),
            color=colors.get(group, "#4A5568"),
        )
    ax.axvline(0, color="#777777", lw=0.9, ls="--")
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("Years since widowhood")
    ax.set_ylabel("Share with any headline outcome observed")
    ax.set_title("Observation rates by prior spouse health", weight="bold")
    ax.grid(axis="y", color="#E6E8EB")
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    ax.legend(frameon=False, loc="lower left")
    fig.tight_layout()
    for ext in ["svg", "png"]:
        fig.savefig(OUT_FIGS / f"figure_attrition_by_partner_prior_health.{ext}", dpi=220, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    df = pd.read_csv(PANEL)
    df = df[df["event_time_years"].between(-5, 5)].copy()
    existing_outcomes = [c for c in OUTCOMES if c in df.columns]
    df["any_outcome_observed"] = df[existing_outcomes].notna().any(axis=1)

    overall = summarize(df, ["event_time_years"]).sort_values("event_time_years")
    by_health = summarize(df, ["partner_death_anticipability_group", "event_time_years"]).sort_values(
        ["partner_death_anticipability_group", "event_time_years"]
    )

    overall.to_csv(OUT_TABLES / "widowhood_attrition_observation_rates.csv", index=False)
    by_health.to_csv(OUT_TABLES / "widowhood_attrition_by_partner_prior_health.csv", index=False)
    plot_overall(overall)
    plot_by_partner_health(by_health)

    print("Overall observation rates")
    print(overall.to_string(index=False))
    print("\nBy prior spouse health")
    print(by_health.to_string(index=False))
    print(f"\nWrote attrition diagnostics to {OUT_TABLES} and {OUT_FIGS}")


if __name__ == "__main__":
    main()
