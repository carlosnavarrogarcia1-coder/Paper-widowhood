from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "viudedad DiD"
OUT = DATA / "a. salidas_paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)


OUTCOMES = {
    "eurod": "EURO-D symptoms",
    "log_equiv_household_income": "Log equivalized income",
    "adl": "ADL limitations",
    "iadl": "IADL limitations",
    "casp": "CASP-12 quality of life",
}


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "group_value" in df.columns:
        df["heterogeneity_type"] = df["group"] if "group" in df.columns else ""
        df["group"] = df["group_value"]
        df = df.drop(columns=["group_value"])
    rename = {}
    for c in df.columns:
        lc = c.lower()
        if lc in {"event_time", "rel_time", "time", "k"}:
            rename[c] = "event_time"
        elif lc in {"estimate", "coef", "att", "beta"}:
            rename[c] = "estimate"
        elif lc in {"std_error", "se", "stderr", "se_cluster_person"}:
            rename[c] = "std_error"
        elif lc in {"outcome", "y"}:
            rename[c] = "outcome"
        elif lc in {"group", "subgroup", "geo_region", "region", "sex", "wealth_group", "partner_health_group", "group_value"}:
            rename[c] = "group"
        elif lc in {"event_bin"}:
            rename[c] = "event_time"
    df = df.rename(columns=rename)
    if "group" not in df.columns and "sample" in df.columns:
        df["group"] = df["sample"].astype(str).str.replace("_window_-5_5", "", regex=False).str.title()
    if "ci_low" not in df.columns and {"estimate", "std_error"}.issubset(df.columns):
        df["ci_low"] = df["estimate"] - 1.96 * df["std_error"]
        df["ci_high"] = df["estimate"] + 1.96 * df["std_error"]
    return df


def inspect_file(path: Path) -> None:
    df = pd.read_csv(path)
    print(f"\n{path.name}: {df.shape[0]} rows, {df.shape[1]} columns")
    print(", ".join(df.columns))
    print(df.head(2).to_string(index=False))


def plot_event_panels(
    csv_name: str,
    group_title: str,
    filename: str,
    outcomes: list[str] | None = None,
    groups_order: list[str] | None = None,
) -> None:
    path = DATA / csv_name
    df = normalize_columns(pd.read_csv(path))
    required = {"outcome", "group", "event_time", "estimate", "ci_low", "ci_high"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"{csv_name} missing columns: {sorted(missing)}")

    if outcomes is None:
        outcomes = [o for o in OUTCOMES if o in set(df["outcome"])]
    groups = list(groups_order or sorted(df["group"].dropna().unique()))
    colors = ["#2B6CB0", "#C05621", "#2F855A", "#805AD5", "#718096", "#B7791F"]

    n = len(outcomes)
    fig, axes = plt.subplots(1, n, figsize=(4.2 * n, 3.4), sharex=True)
    if n == 1:
        axes = [axes]

    for ax, outcome in zip(axes, outcomes):
        sub = df[df["outcome"].eq(outcome)].copy()
        for i, group in enumerate(groups):
            g = sub[sub["group"].eq(group)].sort_values("event_time")
            if g.empty:
                continue
            x = g["event_time"].astype(float)
            ax.plot(x, g["estimate"], marker="o", lw=1.8, ms=4, color=colors[i % len(colors)], label=str(group))
            ax.fill_between(
                x,
                g["ci_low"].astype(float),
                g["ci_high"].astype(float),
                color=colors[i % len(colors)],
                alpha=0.14,
                linewidth=0,
            )
        ax.axhline(0, color="#333333", lw=0.8)
        ax.axvline(0, color="#777777", lw=0.8, ls="--")
        ax.set_title(OUTCOMES.get(outcome, outcome), fontsize=10, weight="bold")
        ax.set_xlabel("Years since widowhood")
        ax.grid(axis="y", color="#E6E8EB", lw=0.8)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(False)
        ax.spines["left"].set_color("#C7CBD1")
        ax.spines["bottom"].set_color("#C7CBD1")

    axes[0].set_ylabel("Effect relative to pre-event year")
    handles, labels = axes[-1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=min(len(labels), 4), frameon=False, fontsize=9)
    fig.suptitle(group_title, fontsize=13, weight="bold", y=1.04)
    fig.tight_layout(rect=[0, 0.13, 1, 1])
    for ext in ["svg", "png"]:
        fig.savefig(OUT / f"{filename}.{ext}", dpi=220, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    files = [
        "widowhood_stacked_region_family_heterogeneity.csv",
        "widowhood_stacked_wealth_heterogeneity.csv",
        "widowhood_event_study_sex_heterogeneity.csv",
        "widowhood_partner_health_sun_abraham_heterogeneity.csv",
    ]
    for f in files:
        inspect_file(DATA / f)

    plot_event_panels(
        "widowhood_stacked_region_family_heterogeneity.csv",
        "Widowhood effects by European area",
        "figure_heterogeneity_region_european_area",
        outcomes=["eurod", "log_equiv_household_income", "adl", "iadl", "casp"],
        groups_order=["Northern Europe", "Central Europe", "Eastern Europe", "Southern Europe"],
    )
    plot_event_panels(
        "widowhood_stacked_wealth_heterogeneity.csv",
        "Widowhood effects by initial wealth",
        "figure_heterogeneity_initial_wealth",
        outcomes=["eurod", "log_equiv_household_income", "adl", "casp"],
    )
    plot_event_panels(
        "widowhood_event_study_sex_heterogeneity.csv",
        "Widowhood effects by sex",
        "figure_heterogeneity_sex",
        outcomes=["eurod", "log_equiv_household_income", "adl", "iadl", "casp"],
    )
    plot_event_panels(
        "widowhood_partner_health_sun_abraham_heterogeneity.csv",
        "Widowhood effects by prior spouse health deterioration",
        "figure_heterogeneity_partner_prior_health",
        outcomes=["eurod", "log_equiv_household_income", "adl", "casp"],
    )
    print(f"\nWrote heterogeneity figures to {OUT}")


if __name__ == "__main__":
    main()
