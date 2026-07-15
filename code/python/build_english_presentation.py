from pathlib import Path
import shutil
import textwrap

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "presentation_outputs"
REVIEW = OUT / "slide_review_png"
TABLES = ROOT / "viudedad DiD" / "a. salidas_paper" / "tables"
HET_TABLE = ROOT / "viudedad DiD" / "widowhood_anticipability_main_table.csv"
OUT.mkdir(exist_ok=True)
if REVIEW.exists():
    shutil.rmtree(REVIEW)
REVIEW.mkdir(exist_ok=True)

PDF_PATH = OUT / "2026A06_widowhood_research_presentation_EN_revised_v3.pdf"

NAVY = "#0b1f3a"
NAVY2 = "#16365c"
BLUE = "#24639b"
RED = "#b33f3a"
TEAL = "#08756f"
GOLD = "#9b6b08"
GREEN = "#3d7b45"
INK = "#172026"
MUTED = "#65757c"
LIGHT = "#eef3f2"
BG = "#ffffff"

FOOT = "Household Adjustment after Widowhood | SHARE 2004-2022"


def wrap(text, width):
    return "\n".join(textwrap.wrap(text, width=width, break_long_words=False))


def new_fig():
    return plt.figure(figsize=(13.333, 7.5), facecolor=BG)


def frame(fig, title, section, n, total=14):
    fig.add_artist(plt.Rectangle((0, 0.94), 1, 0.06, transform=fig.transFigure, color=NAVY, zorder=-1))
    fig.text(0.045, 0.958, section.upper(), fontsize=8.5, color="white", weight="bold", va="center")
    fig.text(0.045, 0.885, title, fontsize=21.5, color=INK, weight="bold", va="top")
    fig.add_artist(plt.Line2D([0.045, 0.955], [0.835, 0.835], transform=fig.transFigure, color=LIGHT, lw=1.2))
    fig.text(0.045, 0.035, FOOT, fontsize=8.5, color=MUTED)
    fig.text(0.955, 0.035, f"{n}/{total}", fontsize=8.5, color=MUTED, ha="right")


def section_slide(pdf, n, title, subtitle, total=14):
    f = new_fig()
    f.add_artist(plt.Rectangle((0, 0), 1, 1, transform=f.transFigure, color=NAVY, zorder=-1))
    f.text(0.08, 0.58, title, fontsize=34, color="white", weight="bold")
    f.text(0.08, 0.47, subtitle, fontsize=16, color="#c7d6e5")
    f.text(0.92, 0.08, f"{n}/{total}", fontsize=9, color="#c7d6e5", ha="right")
    save(pdf, f, n)


def text(fig, x, y, s, size=13, width=60, color=INK, weight=None, ha="left"):
    fig.text(x, y, wrap(s, width), fontsize=size, color=color, weight=weight, ha=ha, va="top", linespacing=1.18)


def bullets(fig, x, y, items, width=58, size=12.6, gap=0.095, color=INK):
    for i, item in enumerate(items):
        yy = y - i * gap
        fig.text(x, yy, "\u2022", fontsize=size + 1, color=NAVY2, va="top")
        fig.text(x + 0.025, yy, wrap(item, width), fontsize=size, color=color, va="top", linespacing=1.15)


def metric(fig, x, y, value, label, color=NAVY2):
    fig.text(x, y, value, fontsize=28, color=color, weight="bold")
    fig.text(x, y - 0.052, wrap(label, 18), fontsize=9.5, color=MUTED)


def axis_style(ax):
    ax.set_facecolor(BG)
    ax.grid(axis="y", color="#e4ebe9", lw=0.8)
    ax.tick_params(colors=MUTED, labelsize=9)
    for s in ax.spines.values():
        s.set_visible(False)


def event(ax, df, outcome, label, color, ref="t = -1", ylim=None):
    d = df[df["outcome"].eq(outcome)].sort_values("event_time")
    x = d["event_time"].to_numpy()
    y = d["coef"].to_numpy()
    se = d["se_cluster_person"].to_numpy()
    ax.fill_between(x, y - 1.96 * se, y + 1.96 * se, color=color, alpha=0.14, lw=0)
    ax.plot(x, y, color=color, lw=2.5, marker="o", markersize=5, label=label)
    ax.axhline(0, color="#7e8c92", lw=1)
    ax.axvline(0, color="#7e8c92", lw=1, ls="--")
    ax.set_xlabel("Years relative to spouse death", fontsize=10, color=MUTED)
    ax.set_ylabel(f"Coefficient relative to {ref}", fontsize=10, color=MUTED)
    if ylim:
        ax.set_ylim(*ylim)
    axis_style(ax)
    ax.legend(frameon=False, fontsize=10, loc="best")


def save(pdf, fig, n):
    pdf.savefig(fig)
    fig.savefig(REVIEW / f"slide_{n:02d}.png", dpi=170, facecolor=BG)
    plt.close(fig)


def clean_num(x):
    return str(x).replace(".", ",")


def add_simple_table(ax, rows, col_labels, col_widths=None, font_size=10.5):
    ax.axis("off")
    tbl = ax.table(cellText=rows, colLabels=col_labels, loc="center", cellLoc="left", colLoc="left", colWidths=col_widths)
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(font_size)
    tbl.scale(1, 1.55)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor("#d9e3e2")
        cell.set_linewidth(0.6)
        if r == 0:
            cell.set_facecolor(NAVY)
            cell.set_text_props(color="white", weight="bold")
        else:
            cell.set_facecolor("#fbfcfc" if r % 2 else "white")
            if c == 0:
                cell.set_text_props(weight="bold", color=INK)
    return tbl


def build():
    sun = pd.read_csv(TABLES / "widowhood_sun_abraham_results.csv")
    stacked = pd.read_csv(TABLES / "widowhood_stacked_did_ref_m2_wide_results.csv")
    het = pd.read_csv(HET_TABLE)
    total = 14

    with PdfPages(PDF_PATH) as pdf:
        # 1 title
        f = new_fig()
        f.add_artist(plt.Rectangle((0, 0.92), 1, 0.08, transform=f.transFigure, color=NAVY, zorder=-1))
        f.text(0.055, 0.955, "2026A06 Research Presentation", fontsize=10, color="white", weight="bold", va="center")
        f.text(0.07, 0.70, "Household Adjustment\nafter Widowhood", fontsize=38, color=INK, weight="bold", linespacing=0.98)
        f.text(0.07, 0.49, "Mental health, income and care in ageing Europe", fontsize=18, color=NAVY2, weight="bold")
        f.text(0.07, 0.405, "A longitudinal event-study using SHARE, 2004-2022", fontsize=13.5, color=MUTED)
        metric(f, 0.62, 0.66, "29", "European countries", NAVY2)
        metric(f, 0.78, 0.66, "13,164", "widowhood transitions", RED)
        metric(f, 0.62, 0.46, "477,612", "person-wave observations", TEAL)
        metric(f, 0.78, 0.46, "2004-2022", "SHARE waves", GOLD)
        f.text(0.07, 0.09, "Speciality: Global trends and institutional analysis", fontsize=11, color=MUTED)
        save(pdf, f, 1)

        # 2 Roadmap
        f = new_fig()
        frame(f, "Roadmap", "Structure", 2, total)
        rows = [
            ["1", "Question", "Widowhood as a later-life household shock"],
            ["2", "Data and design", "SHARE linked couples; dynamic event study"],
            ["3", "Main result", "Large mental-health deterioration"],
            ["4", "Beyond mental health", "Income, well-being, functioning and care"],
            ["5", "Interpretation", "What is causal, what is descriptive, and why it matters"],
        ]
        ax = f.add_axes([0.09, 0.24, 0.82, 0.50])
        add_simple_table(ax, rows, ["", "Part", "Message"], [0.08, 0.22, 0.70], 12)
        save(pdf, f, 2)

        # 3 Preview
        f = new_fig()
        frame(f, "Preview of findings", "Main message", 3, total)
        text(f, 0.075, 0.74, "The paper is strongest as a disciplined applied microeconometric study of a major ageing transition.", 18, 58, INK, "bold")
        bullets(f, 0.09, 0.55, [
            "Strong claim: widowhood is followed by a large and immediate deterioration in mental health.",
            "Intermediate claim: income, quality of life, functioning and care move around the transition.",
            "Interpretation: different timings are consistent with grief plus household health-production channels.",
            "Policy relevance: widowhood marks multidimensional vulnerability in ageing societies.",
        ], width=88, size=13.2, gap=0.083)
        save(pdf, f, 3)

        section_slide(pdf, 4, "1. Research Design", "Data, event time and identification strategy", total)

        # 5 data
        f = new_fig()
        frame(f, "Data: SHARE longitudinal panel", "Research design", 5, total)
        metric(f, 0.08, 0.68, "158,860", "individuals", NAVY2)
        metric(f, 0.30, 0.68, "477,612", "person-wave observations", TEAL)
        metric(f, 0.54, 0.68, "13,164", "observed widowhood transitions", RED)
        metric(f, 0.78, 0.68, "8", "SHARE waves", GOLD)
        bullets(f, 0.10, 0.42, [
            "Unit of observation: person-wave.",
            "Event time is the survey year relative to the observed year of spouse death.",
            "Spouse linkage provides pre-death health information for the deceased partner when available.",
            "Outcomes cover mental health, material conditions, functioning, quality of life and care.",
        ], width=86, size=12.7, gap=0.078)
        save(pdf, f, 5)

        # 6 design
        f = new_fig()
        frame(f, "Empirical strategy", "Research design", 6, total)
        text(f, 0.075, 0.72, "Dynamic event study around spouse death", 17, 50, NAVY, "bold")
        text(f, 0.075, 0.62, "Main specification: Sun and Abraham estimator for staggered treatment timing and heterogeneous dynamic effects.", 13.4, 72, INK)
        text(f, 0.075, 0.47, "Controls: individual fixed effects, year fixed effects, flexible age profile; standard errors clustered at the individual level.", 13.4, 72, INK)
        ax = f.add_axes([0.13, 0.20, 0.74, 0.13])
        ax.axis("off")
        ax.text(0.5, 0.5, r"$Y_{it} = \sum_k \beta_k \mathbf{1}\{t - T_i = k\} + \alpha_i + \lambda_t + f(age_{it}) + \varepsilon_{it}$",
                ha="center", va="center", fontsize=18, color=INK)
        text(f, 0.075, 0.12, "Reference period: year immediately before spouse death. Contemporary income, wealth and functioning are not controls because they may be outcomes.", 11.5, 103, MUTED)
        save(pdf, f, 6)

        section_slide(pdf, 7, "2. Results", "Mental health first; other margins interpreted cautiously", total)

        # 8 main mental health
        f = new_fig()
        frame(f, "Main result: depressive symptoms rise sharply", "Results", 8, total)
        ax = f.add_axes([0.075, 0.17, 0.62, 0.58])
        event(ax, sun, "eurod", "EURO-D", RED, ylim=(-0.25, 1.55))
        f.text(0.75, 0.64, "+1.09", fontsize=30, color=RED, weight="bold")
        text(f, 0.75, 0.56, "symptoms in the year of widowhood", 11.5, 24, MUTED)
        f.text(0.75, 0.39, "+1.32", fontsize=30, color=RED, weight="bold")
        text(f, 0.75, 0.31, "symptoms one year later, about 0.58 standard deviations", 11.5, 25, MUTED)
        save(pdf, f, 8)

        # 9 robustness
        f = new_fig()
        frame(f, "Mental-health result survives the main robustness check", "Results", 9, total)
        ax = f.add_axes([0.075, 0.17, 0.62, 0.58])
        event(ax, stacked, "eurod", "EURO-D, stacked DiD", RED, ref="t = -2", ylim=(-0.35, 1.45))
        text(f, 0.75, 0.64, "Stacked DiD with wider event window preserves the same qualitative pattern.", 13.2, 28, INK, "bold")
        text(f, 0.75, 0.42, "Some specifications reveal pre-event differences. That is why the presentation separates strong from cautious claims.", 11.7, 29, MUTED)
        save(pdf, f, 9)

        # 10 multidimensional
        f = new_fig()
        frame(f, "Adjustment beyond mental health", "Results", 10, total)
        outcomes = [
            ("log_equiv_household_income", "Equivalized income", BLUE),
            ("casp", "CASP-12 quality of life", GOLD),
            ("adl", "ADL limitations", GREEN),
            ("iadl", "IADL limitations", TEAL),
        ]
        positions = [(0.07, 0.48), (0.53, 0.48), (0.07, 0.15), (0.53, 0.15)]
        ylims = [(-0.45, 0.20), (-1.6, 0.3), (-0.04, 0.10), (-0.12, 0.18)]
        for (outcome, label, color), (x, y), ylim in zip(outcomes, positions, ylims):
            ax = f.add_axes([x, y, 0.38, 0.25])
            event(ax, sun, outcome, label, color, ylim=ylim)
            ax.set_xlabel("")
            ax.set_ylabel("")
            ax.legend(frameon=False, fontsize=8, loc="best")
        text(f, 0.075, 0.10, "Interpretation: these panels describe adjustment around widowhood; they do not all carry the same causal strength as EURO-D.", 10.5, 108, MUTED)
        save(pdf, f, 10)

        # 11 heterogeneity table
        f = new_fig()
        frame(f, "Spouse's prior health: a marker of the pre-death household context", "Heterogeneity", 11, total)
        subset = het[het["Outcome"].isin(["EURO-D", "Log renta equivalente", "ADL"])].copy()
        rows = []
        for _, r in subset.iterrows():
            rows.append([
                r["Grupo"].replace(" observado", "").replace(" reciente", ""),
                r["Outcome"].replace("Log renta equivalente", "Log equiv. income"),
                str(r["Coef. t=0"]),
                str(r["Coef. t=+1"]),
                str(r["p pretrend"]),
            ])
        ax = f.add_axes([0.055, 0.24, 0.89, 0.47])
        add_simple_table(ax, rows, ["Group", "Outcome", "t=0", "t=+1", "pretrend p"], [0.34, 0.20, 0.14, 0.14, 0.14], 9.8)
        text(f, 0.075, 0.14, "Interpretation: prior deterioration is not subjective anticipation and not an exogenous treatment. It marks whether the transition closes a longer household health process.", 11.2, 105, MUTED)
        save(pdf, f, 11)

        section_slide(pdf, 12, "3. Interpretation", "Claims, limits and relevance for institutions", total)

        # 13 identification
        f = new_fig()
        frame(f, "What I claim, and what I do not claim", "Interpretation", 13, total)
        rows = [
            ["Strong", "Widowhood is followed by a large immediate deterioration in mental health."],
            ["Cautious", "Income, quality of life, functioning and care show adjustment around the transition."],
            ["Conceptual", "The timing is consistent with grief plus household health-production channels."],
            ["Limit", "Spouse death is not random; some outcomes have pre-trend and attrition concerns."],
        ]
        ax = f.add_axes([0.09, 0.25, 0.82, 0.45])
        add_simple_table(ax, rows, ["Claim level", "Interpretation"], [0.20, 0.80], 11.2)
        text(f, 0.095, 0.15, "This framing is deliberate: the study is strongest when presented as disciplined applied microeconometrics, not as a universal causal mechanism.", 11.5, 98, MUTED)
        save(pdf, f, 13)

        # 14 takeaways
        f = new_fig()
        frame(f, "Takeaways for global trends and institutional analysis", "Conclusion", 14, total)
        bullets(f, 0.08, 0.70, [
            "Widowhood is a measurable marker of multidimensional vulnerability in ageing societies.",
            "The strongest empirical result is a large deterioration in mental health.",
            "Longitudinal surveys such as SHARE allow linked household trajectories to be followed before and after demographic shocks.",
            "Policy relevance: psychological support, income risk, functional decline and care substitution should be analysed jointly.",
        ], width=88, size=13.3, gap=0.09)
        save(pdf, f, 14)

    print(PDF_PATH)
    print(REVIEW)


if __name__ == "__main__":
    build()
