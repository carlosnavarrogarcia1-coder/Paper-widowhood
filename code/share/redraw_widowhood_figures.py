from __future__ import annotations

from pathlib import Path

import pandas as pd

from build_widowhood_region_panel_figures import make_panel_svg
from widowhood_event_study_share import render_svg
from widowhood_wealth_heterogeneity import make_two_panel_svg


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "viudedad DiD"
DOCS = ROOT / "docs"
FIGS = DOCS / "figures"


def redraw_standard() -> None:
    order = ["-3", "-2", "-1", "0", "1", "2", "3"]
    specs = [
        (
            "widowhood_sun_abraham_results.csv",
            "event_time",
            "figure_widowhood_sun-abraham-iw-never-controls_{outcome}.svg",
            "Sun-Abraham: {label}",
            "Transition into widowhood event study; reference year -1.",
            ["eurod", "casp", "log_equiv_household_income", "adl", "iadl"],
        ),
        (
            "widowhood_stacked_did_results.csv",
            "event_time",
            "figure_widowhood_stacked_{outcome}.svg",
            "Stacked DiD: {label}",
            "Stacked DiD, cohort-specific stacks; reference year -1.",
            ["eurod", "casp", "log_equiv_household_income", "adl", "iadl"],
        ),
        (
            "widowhood_q1_primary_results.csv",
            "event_bin",
            "figure_widowhood_q1_{outcome}.svg",
            "Preferred window: {label}",
            "Window -3 to +3; individual FE, year FE, age-squared control; reference year -1.",
            ["eurod", "casp", "log_equiv_household_income", "adl", "iadl"],
        ),
    ]
    labels = {
        "eurod": "EURO-D",
        "casp": "CASP-12",
        "log_equiv_household_income": "equivalized household income",
        "adl": "ADL limitations",
        "iadl": "IADL limitations",
    }
    for filename, event_col, pattern, title, subtitle, outcomes in specs:
        path = OUT / filename
        if not path.exists():
            continue
        df = pd.read_csv(path)
        if filename == "widowhood_q1_primary_results.csv" and "sample" in df.columns:
            df = df[df["sample"].eq("primary_window_-3_3")].copy()
        if event_col != "event_bin":
            df = df.rename(columns={event_col: "event_bin"})
        df["event_bin"] = df["event_bin"].astype(str)
        for outcome in outcomes:
            render_svg(
                df,
                outcome,
                title.format(label=labels[outcome]),
                subtitle,
                FIGS / pattern.format(outcome=outcome),
                order,
            )


def redraw_region_panels() -> None:
    path = OUT / "widowhood_stacked_region_family_heterogeneity.csv"
    if not path.exists():
        return
    df = pd.read_csv(path)
    outcomes = {
        "eurod": ("EURO-D", "figure_widowhood_region_panel_eurod.svg"),
        "log_equiv_household_income": (
            "Log renta equivalente",
            "figure_widowhood_region_panel_log_equiv_household_income.svg",
        ),
        "adl": ("Limitaciones ADL", "figure_widowhood_region_panel_adl.svg"),
        "casp": ("CASP-12", "figure_widowhood_region_panel_casp.svg"),
    }
    for outcome, (title, filename) in outcomes.items():
        (FIGS / filename).write_text(make_panel_svg(df, outcome, title), encoding="utf-8")


def redraw_wealth_panels() -> None:
    path = OUT / "widowhood_stacked_wealth_heterogeneity.csv"
    if not path.exists():
        return
    df = pd.read_csv(path)
    for outcome in ["eurod", "log_equiv_household_income", "adl", "casp"]:
        (FIGS / f"figure_widowhood_wealth_panel_{outcome}.svg").write_text(
            make_two_panel_svg(df, outcome),
            encoding="utf-8",
        )


def main() -> None:
    FIGS.mkdir(parents=True, exist_ok=True)
    redraw_standard()
    redraw_region_panels()
    redraw_wealth_panels()
    print("Redrew widowhood figures with event line at t=0 and reference point t=-1.")


if __name__ == "__main__":
    main()
