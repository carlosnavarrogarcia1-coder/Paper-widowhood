from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "presentation_outputs" / "ppt_assets"
OUT.mkdir(parents=True, exist_ok=True)
TABLES = ROOT / "viudedad DiD" / "a. salidas_paper" / "tables"

NAVY = "#0b1f3a"
BLUE = "#24639b"
RED = "#b33f3a"
TEAL = "#08756f"
GOLD = "#9b6b08"
GREEN = "#3d7b45"
MUTED = "#65757c"
GRID = "#dfe8e6"


def style(ax):
    ax.set_facecolor("white")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.tick_params(colors=MUTED, labelsize=9)
    for s in ax.spines.values():
        s.set_visible(False)


def event(ax, df, outcome, label, color, ref="t=-1", ylim=None):
    d = df[df["outcome"].eq(outcome)].sort_values("event_time")
    x = d["event_time"].to_numpy()
    y = d["coef"].to_numpy()
    se = d["se_cluster_person"].to_numpy()
    ax.fill_between(x, y - 1.96 * se, y + 1.96 * se, color=color, alpha=0.16, lw=0)
    ax.plot(x, y, color=color, lw=2.6, marker="o", ms=5, label=label)
    ax.axhline(0, color="#87959a", lw=1)
    ax.axvline(0, color="#87959a", lw=1, ls="--")
    ax.set_xlabel("Years relative to spouse death", fontsize=10, color=MUTED)
    ax.set_ylabel(f"Coefficient relative to {ref}", fontsize=10, color=MUTED)
    if ylim:
        ax.set_ylim(*ylim)
    style(ax)
    ax.legend(frameon=False, fontsize=10, loc="best")


def main():
    sun = pd.read_csv(TABLES / "widowhood_sun_abraham_results.csv")
    stacked = pd.read_csv(TABLES / "widowhood_stacked_did_ref_m2_wide_results.csv")

    fig, ax = plt.subplots(figsize=(8.8, 4.8), dpi=180)
    event(ax, sun, "eurod", "EURO-D depressive symptoms", RED, ylim=(-0.25, 1.55))
    fig.tight_layout()
    fig.savefig(OUT / "eurod_main.png", bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.8, 4.8), dpi=180)
    event(ax, stacked, "eurod", "EURO-D, stacked DiD", RED, ref="t=-2", ylim=(-0.35, 1.45))
    fig.tight_layout()
    fig.savefig(OUT / "eurod_stacked.png", bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(10.5, 6.3), dpi=180)
    series = [
        ("log_equiv_household_income", "Equivalized income", BLUE, (-0.45, 0.20)),
        ("casp", "CASP-12 quality of life", GOLD, (-1.6, 0.3)),
        ("adl", "ADL limitations", GREEN, (-0.04, 0.10)),
        ("iadl", "IADL limitations", TEAL, (-0.12, 0.18)),
    ]
    for ax, (outcome, label, color, ylim) in zip(axes.ravel(), series):
        event(ax, sun, outcome, label, color, ylim=ylim)
        ax.set_xlabel("")
        ax.set_ylabel("")
        ax.legend(frameon=False, fontsize=8, loc="best")
    fig.tight_layout(pad=2.0)
    fig.savefig(OUT / "multidim_4panel.png", bbox_inches="tight")
    plt.close(fig)

    print(OUT)


if __name__ == "__main__":
    main()
