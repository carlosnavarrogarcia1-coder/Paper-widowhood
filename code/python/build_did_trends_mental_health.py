from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "viudedad DiD" / "widowhood_panel_preliminar.csv"
FIG_DIR = ROOT / "viudedad DiD" / "a. salidas_paper" / "figures"
TABLE_DIR = ROOT / "viudedad DiD" / "a. salidas_paper" / "tables"
HTML_DIR = ROOT / "viudedad DiD" / "a. salidas_paper" / "html"
FIG_DIR.mkdir(parents=True, exist_ok=True)
TABLE_DIR.mkdir(parents=True, exist_ok=True)


def load_needed() -> pd.DataFrame:
    cols = ["mergeid", "survey_year", "eurod", "partner_deceased_year", "event_time_years"]
    df = pd.read_csv(DATA, usecols=cols)
    df["eurod"] = pd.to_numeric(df["eurod"], errors="coerce")
    df["survey_year"] = pd.to_numeric(df["survey_year"], errors="coerce")
    df["partner_deceased_year"] = pd.to_numeric(df["partner_deceased_year"], errors="coerce")
    df["event_time_years"] = pd.to_numeric(df["event_time_years"], errors="coerce")
    return df.dropna(subset=["eurod", "survey_year"])


def build_trends(df: pd.DataFrame, window=range(-5, 4)) -> pd.DataFrame:
    rows = []
    for k in window:
        treated = df[df["event_time_years"].eq(k)].copy()
        if treated.empty:
            continue
        year_counts = treated["survey_year"].value_counts(normalize=True)

        control_means = []
        control_counts = []
        for year, weight in year_counts.items():
            control = df[
                df["survey_year"].eq(year)
                & (df["partner_deceased_year"].isna() | (df["partner_deceased_year"] > year))
            ]
            if control.empty:
                continue
            control_means.append(weight * control["eurod"].mean())
            control_counts.append(control["mergeid"].nunique())

        rows.append(
            {
                "event_time": k,
                "treated_mean_eurod": treated["eurod"].mean(),
                "control_same_year_mean_eurod": sum(control_means) if control_means else float("nan"),
                "treated_persons": treated["mergeid"].nunique(),
                "control_persons_average_across_years": sum(control_counts) / len(control_counts) if control_counts else float("nan"),
            }
        )
    return pd.DataFrame(rows)


def plot(trends: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8.4, 4.8), facecolor="white")
    ax.plot(
        trends["event_time"],
        trends["treated_mean_eurod"],
        marker="o",
        lw=2.4,
        color="#B33F3A",
        label="Treated: widowed individuals",
    )
    ax.plot(
        trends["event_time"],
        trends["control_same_year_mean_eurod"],
        marker="o",
        lw=2.4,
        color="#2B6CB0",
        label="Controls: not-yet / never widowed in same survey years",
    )
    ax.axvline(0, color="#555555", lw=1, ls="--")
    ax.axhline(0, color="#D0D7DE", lw=0.8)
    ax.set_title("Descriptive DiD trends: mental health around widowhood", fontsize=13, weight="bold")
    ax.set_xlabel("Years relative to spouse death for treated group")
    ax.set_ylabel("Mean EURO-D symptoms")
    ax.grid(axis="y", color="#E6E8EB", lw=0.8)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    ax.legend(frameon=False, loc="upper left")
    fig.text(
        0.01,
        0.01,
        "Control line uses observations in the same survey years as treated event-time cells, excluding already widowed controls.",
        fontsize=8.5,
        color="#5F6E75",
    )
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(FIG_DIR / "figure_did_trends_eurod_treated_controls.png", dpi=240, bbox_inches="tight")
    fig.savefig(FIG_DIR / "figure_did_trends_eurod_treated_controls.svg", bbox_inches="tight")
    plt.close(fig)

    norm = trends.copy()
    for col in ["treated_mean_eurod", "control_same_year_mean_eurod"]:
        base = float(norm.loc[norm["event_time"].eq(-1), col].iloc[0])
        norm[col + "_norm"] = norm[col] - base

    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.8), facecolor="white")
    ax = axes[0]
    ax.plot(trends["event_time"], trends["treated_mean_eurod"], marker="o", lw=2.2, color="#B33F3A", label="Treated")
    ax.plot(trends["event_time"], trends["control_same_year_mean_eurod"], marker="o", lw=2.2, color="#2B6CB0", label="Controls")
    ax.set_title("Levels", fontsize=11, weight="bold")
    ax.set_ylabel("Mean EURO-D symptoms")

    ax = axes[1]
    ax.plot(norm["event_time"], norm["treated_mean_eurod_norm"], marker="o", lw=2.2, color="#B33F3A", label="Treated")
    ax.plot(norm["event_time"], norm["control_same_year_mean_eurod_norm"], marker="o", lw=2.2, color="#2B6CB0", label="Controls")
    ax.set_title("Normalized to t=-1", fontsize=11, weight="bold")
    ax.set_ylabel("Change in mean EURO-D from t=-1")

    for ax in axes:
        ax.axvline(0, color="#555555", lw=1, ls="--")
        ax.axhline(0, color="#D0D7DE", lw=0.8)
        ax.set_xlabel("Years relative to spouse death for treated group")
        ax.grid(axis="y", color="#E6E8EB", lw=0.8)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(False)
        ax.legend(frameon=False, loc="upper left")
    fig.suptitle("Descriptive DiD trends for mental health", fontsize=14, weight="bold")
    fig.text(
        0.01,
        0.01,
        "Control line uses not-yet / never widowed observations in the same survey years; normalized panel is anchored at t=-1.",
        fontsize=8.5,
        color="#5F6E75",
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.96])
    fig.savefig(FIG_DIR / "figure_did_trends_eurod_levels_and_normalized.png", dpi=240, bbox_inches="tight")
    fig.savefig(FIG_DIR / "figure_did_trends_eurod_levels_and_normalized.svg", bbox_inches="tight")
    plt.close(fig)


def write_note(trends: pd.DataFrame) -> None:
    pre = trends[trends["event_time"].between(-5, -1)].copy()
    post = trends[trends["event_time"].between(0, 1)].copy()
    pre_gap_start = pre.iloc[0]["treated_mean_eurod"] - pre.iloc[0]["control_same_year_mean_eurod"]
    pre_gap_end = pre.iloc[-1]["treated_mean_eurod"] - pre.iloc[-1]["control_same_year_mean_eurod"]
    post_gap = post.iloc[-1]["treated_mean_eurod"] - post.iloc[-1]["control_same_year_mean_eurod"]
    note = f"""# Descriptive DiD Trends for Mental Health

This figure is a descriptive visual diagnostic, not the main estimator.

Construction:
- Treated line: mean EURO-D among individuals who become widowed, by event time relative to spouse death.
- Control line: mean EURO-D among individuals observed in the same survey years who are not yet widowed or never widowed.
- Already widowed observations are excluded from the control line.

Key readings:
- Pre-event treated-control gap at k={int(pre.iloc[0]['event_time'])}: {pre_gap_start:.3f}.
- Pre-event treated-control gap at k={int(pre.iloc[-1]['event_time'])}: {pre_gap_end:.3f}.
- Post-event treated-control gap at k=+1: {post_gap:.3f}.

Interpretation:
The graph should be read as an intuitive parallel-trends diagnostic. It supports the idea that the main discontinuity in mental health occurs at widowhood, while also showing that treated individuals may differ in levels from controls before the event. The causal evidence should still rely on the event-study estimators with individual fixed effects.
"""
    (TABLE_DIR / "did_trends_eurod_note.md").write_text(note, encoding="utf-8")


def main() -> None:
    df = load_needed()
    trends = build_trends(df)
    trends.to_csv(TABLE_DIR / "did_trends_eurod_treated_controls.csv", index=False)
    plot(trends)
    write_note(trends)
    print(trends.to_string(index=False))
    print(FIG_DIR / "figure_did_trends_eurod_treated_controls.png")


if __name__ == "__main__":
    main()
