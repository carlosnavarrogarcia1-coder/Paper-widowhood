from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "SOEP" / "tables"
FIGURES = ROOT / "SOEP" / "figures"

OUTCOME_LABELS = {
    "life_satisfaction": "Life satisfaction",
    "worried_last4w": "Worried/anxious",
    "happy_last4w": "Happy",
    "sad_last4w": "Sad",
    "mental_health_mcs": "SF-12 mental health",
}


def style_axis(ax, title: str, ylabel: str) -> None:
    ax.axhline(0, color="#303030", lw=0.8)
    ax.axvline(0, color="#777777", lw=0.8, ls="--")
    ax.set_title(title, fontsize=11)
    ax.set_xlabel("Event time")
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=0.25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def plot_fe_event_study() -> None:
    results = pd.read_csv(TABLES / "soep_widowhood_event_study_results.csv")
    outcomes = ["life_satisfaction", "worried_last4w", "happy_last4w", "sad_last4w", "mental_health_mcs"]
    fig, axes = plt.subplots(3, 2, figsize=(11, 10), sharex=True)
    axes = axes.ravel()
    for ax, outcome in zip(axes, outcomes):
        sub = results[results["outcome"].eq(outcome)].sort_values("event_time")
        ax.errorbar(
            sub["event_time"],
            sub["coef"],
            yerr=1.96 * sub["se"],
            marker="o",
            lw=1.6,
            capsize=3,
            color="#2B6CB0",
        )
        style_axis(ax, OUTCOME_LABELS[outcome], "Coefficient vs t=-1")
    axes[-1].axis("off")
    fig.suptitle("SOEP widowhood event-study: mental wellbeing outcomes", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIGURES / "soep_event_time_wellbeing_fe.png", dpi=200)
    plt.close(fig)


def plot_pairwise_changes() -> None:
    pairwise = pd.read_csv(TABLES / "soep_widowhood_pairwise_changes.csv")
    outcomes = ["life_satisfaction", "worried_last4w", "happy_last4w", "sad_last4w"]
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.5), sharex=True)
    axes = axes.ravel()
    for ax, outcome in zip(axes, outcomes):
        sub = pairwise[pairwise["outcome"].eq(outcome)].sort_values("event_time")
        ax.errorbar(
            sub["event_time"],
            sub["mean_change"],
            yerr=1.96 * sub["se_change"],
            marker="o",
            lw=1.6,
            capsize=3,
            color="#2F855A",
        )
        style_axis(ax, OUTCOME_LABELS[outcome], "Paired change vs t=-1")
    fig.suptitle("SOEP widowhood paired changes: mental wellbeing outcomes", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIGURES / "soep_event_time_wellbeing_pairwise.png", dpi=200)
    plt.close(fig)


def plot_spouse_health_heterogeneity() -> None:
    means = pd.read_csv(TABLES / "soep_spouse_prior_health_raw_means.csv")
    outcomes = ["life_satisfaction", "worried_last4w", "happy_last4w", "sad_last4w", "mental_health_mcs"]
    colors = {"good_fair": "#2B6CB0", "poor_bad": "#C05621"}
    labels = {"good_fair": "Spouse prior health: good/fair", "poor_bad": "Spouse prior health: poor/bad"}
    fig, axes = plt.subplots(3, 2, figsize=(11, 10), sharex=True)
    axes = axes.ravel()
    for ax, outcome in zip(axes, outcomes):
        for group in ["good_fair", "poor_bad"]:
            sub = means[(means["outcome"].eq(outcome)) & (means["spouse_prior_health_group"].eq(group))]
            sub = sub.sort_values("event_time")
            ax.plot(sub["event_time"], sub["mean"], marker="o", lw=1.8, color=colors[group], label=labels[group])
        ax.axvline(0, color="#777777", lw=0.8, ls="--")
        ax.set_title(OUTCOME_LABELS[outcome], fontsize=11)
        ax.set_xlabel("Event time")
        ax.set_ylabel("Raw mean")
        ax.grid(axis="y", alpha=0.25)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    axes[0].legend(frameon=False, fontsize=9)
    axes[-1].axis("off")
    fig.suptitle("SOEP widowhood trajectories by spouse prior health", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIGURES / "soep_event_time_by_spouse_prior_health.png", dpi=200)
    plt.close(fig)


def plot_spouse_health_pairwise_changes() -> None:
    paired = pd.read_csv(TABLES / "soep_spouse_prior_health_pairwise_changes.csv")
    outcomes = ["life_satisfaction", "worried_last4w", "happy_last4w", "sad_last4w", "mental_health_mcs"]
    colors = {"good_fair": "#2B6CB0", "poor_bad": "#C05621"}
    labels = {"good_fair": "Spouse prior health: good/fair", "poor_bad": "Spouse prior health: poor/bad"}
    fig, axes = plt.subplots(3, 2, figsize=(11, 10), sharex=True)
    axes = axes.ravel()
    for ax, outcome in zip(axes, outcomes):
        for group in ["good_fair", "poor_bad"]:
            sub = paired[(paired["outcome"].eq(outcome)) & (paired["spouse_prior_health_group"].eq(group))]
            sub = sub.sort_values("target_event_time")
            ax.errorbar(
                sub["target_event_time"],
                sub["mean_change"],
                yerr=1.96 * sub["se_change"],
                marker="o",
                lw=1.7,
                capsize=3,
                color=colors[group],
                label=labels[group],
            )
        style_axis(ax, OUTCOME_LABELS[outcome], "Paired change vs t=-1")
    axes[0].legend(frameon=False, fontsize=9)
    axes[-1].axis("off")
    fig.suptitle("SOEP widowhood paired changes by spouse prior health", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIGURES / "soep_event_time_pairwise_by_spouse_prior_health.png", dpi=200)
    plt.close(fig)


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    plot_fe_event_study()
    plot_pairwise_changes()
    plot_spouse_health_heterogeneity()
    plot_spouse_health_pairwise_changes()
    print("Wrote SOEP event-time wellbeing figures")


if __name__ == "__main__":
    main()
