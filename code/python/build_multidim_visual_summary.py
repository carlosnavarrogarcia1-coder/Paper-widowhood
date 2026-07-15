from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "viudedad DiD" / "a. salidas_paper" / "tables" / "widowhood_sun_abraham_results.csv"
OUT = ROOT / "presentation_outputs" / "ppt_assets"
OUT.mkdir(parents=True, exist_ok=True)

OUTCOMES = [
    ("log_equiv_household_income", "Income"),
    ("casp", "CASP-12"),
    ("adl", "ADL"),
    ("iadl", "IADL"),
]
YLIMS = {
    "log_equiv_household_income": (-0.55, 0.18),
    "casp": (-1.55, 0.35),
    "adl": (-0.04, 0.10),
    "iadl": (-0.08, 0.18),
}
BLUE = "#2B6CB0"
CI = "#D7E6F7"
EVENT = "#9B6B08"
INK = "#172026"
MUTED = "#5F6E75"


def main() -> None:
    df = pd.read_csv(DATA)
    fig, axes = plt.subplots(2, 2, figsize=(8.8, 5.1), sharex=True)
    axes = axes.ravel()

    for ax, (outcome, title) in zip(axes, OUTCOMES):
        g = df[df["outcome"].eq(outcome)].sort_values("event_time")
        x = g["event_time"].astype(float).to_numpy()
        y = g["coef"].astype(float).to_numpy()
        lo = y - 1.96 * g["se_cluster_person"].astype(float).to_numpy()
        hi = y + 1.96 * g["se_cluster_person"].astype(float).to_numpy()

        ax.fill_between(x, lo, hi, color=CI, alpha=0.9, linewidth=0)
        ax.plot(x, y, color=BLUE, marker="o", ms=4.7, lw=2.1)
        ax.axhline(0, color="#6B7280", lw=0.9)
        ax.axvline(0, color=EVENT, lw=1.2, ls="--")
        ax.set_title(title, loc="left", fontsize=12.8, weight="bold", color=INK)
        ax.set_xlim(-3.15, 3.15)
        ax.set_ylim(*YLIMS[outcome])
        ax.grid(axis="y", color="#E6E8EB", lw=0.8)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(False)
        ax.spines["left"].set_color("#CBD5E1")
        ax.spines["bottom"].set_color("#CBD5E1")
        ax.tick_params(labelsize=9.2, colors="#334155")

    axes[2].set_xlabel("Years since widowhood", fontsize=9.8, color=INK)
    axes[3].set_xlabel("Years since widowhood", fontsize=9.8, color=INK)
    axes[0].set_ylabel("Effect", fontsize=9.8, color=INK)
    axes[2].set_ylabel("Effect", fontsize=9.8, color=INK)

    fig.suptitle("Visual evidence across other margins", fontsize=15, weight="bold", color=INK, y=0.985)
    fig.text(
        0.5,
        0.025,
        "Sun-Abraham event studies. Reference year is t = -1; shaded areas are 95% confidence intervals.",
        ha="center",
        fontsize=8.8,
        color=MUTED,
    )
    fig.tight_layout(rect=[0.04, 0.06, 1, 0.93], h_pad=1.0, w_pad=1.1)
    out = OUT / "multidim_results_visual_summary.png"
    fig.savefig(out, dpi=260, facecolor="white", bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print(out)


if __name__ == "__main__":
    main()
