from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "viudedad DiD" / "widowhood_stacked_region_family_heterogeneity.csv"
OUT = ROOT / "presentation_outputs" / "ppt_assets"
OUT.mkdir(parents=True, exist_ok=True)

ORDER = ["Northern Europe", "Central Europe", "Eastern Europe", "Southern Europe"]
COLOR = "#08756F"
CI = "#B7D9D5"
EVENT = "#9B6B08"
INK = "#172026"
MUTED = "#5F6E75"


def main() -> None:
    df = pd.read_csv(DATA)
    df = df[(df["outcome"] == "eurod") & (df["group"] == "geo_region")].copy()
    df["ci_low"] = df["coef"] - 1.96 * df["se_cluster_person"]
    df["ci_high"] = df["coef"] + 1.96 * df["se_cluster_person"]

    fig, axes = plt.subplots(2, 2, figsize=(12.8, 6.9), sharex=True, sharey=True)
    axes = axes.ravel()

    for ax, region in zip(axes, ORDER):
        g = df[df["group_value"] == region].sort_values("event_time")
        x = g["event_time"].astype(float).to_numpy()
        y = g["coef"].astype(float).to_numpy()
        lo = g["ci_low"].astype(float).to_numpy()
        hi = g["ci_high"].astype(float).to_numpy()

        ax.fill_between(x, lo, hi, color=CI, alpha=0.75, linewidth=0)
        ax.plot(x, y, color=COLOR, lw=2.8, marker="o", ms=6.5)
        ax.axhline(0, color="#6B7280", lw=1.0)
        ax.axvline(0, color=EVENT, lw=1.6, ls="--")
        ax.set_title(region, loc="left", fontsize=15, weight="bold", color=INK, pad=8)
        n = int(g["n_treated_group"].dropna().iloc[0])
        p = float(g["pretrend_p"].dropna().iloc[0])
        ax.text(
            0.02,
            0.88,
            f"Transitions: {n:,} | pretrend p={p:.2f}",
            transform=ax.transAxes,
            fontsize=10.5,
            color=MUTED,
        )
        ax.grid(axis="y", color="#E6E8EB", lw=0.9)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(False)
        ax.spines["left"].set_color("#CBD5E1")
        ax.spines["bottom"].set_color("#CBD5E1")
        ax.tick_params(labelsize=10.5, colors="#334155")
        ax.set_xlim(-3.15, 3.15)
        ax.set_ylim(-1.15, 2.35)

    axes[0].set_ylabel("Effect on EURO-D symptoms", fontsize=11.5, color=INK)
    axes[2].set_ylabel("Effect on EURO-D symptoms", fontsize=11.5, color=INK)
    axes[2].set_xlabel("Years since widowhood", fontsize=11.5, color=INK)
    axes[3].set_xlabel("Years since widowhood", fontsize=11.5, color=INK)

    fig.suptitle(
        "Mental-health response by European area",
        fontsize=18,
        weight="bold",
        color=INK,
        y=0.985,
    )
    fig.text(
        0.5,
        0.025,
        "Dynamic stacked DiD estimates. Reference year is t = -1; shaded areas are 95% confidence intervals.",
        ha="center",
        fontsize=10.5,
        color=MUTED,
    )
    fig.tight_layout(rect=[0.03, 0.06, 1, 0.94], h_pad=1.45, w_pad=1.25)
    out = OUT / "region_eurod_presentation_2x2.png"
    fig.savefig(out, dpi=260, facecolor="white", bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(out)


if __name__ == "__main__":
    main()
