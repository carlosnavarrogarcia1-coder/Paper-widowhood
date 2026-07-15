from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
WIDOW = ROOT / "viudedad DiD"
SALIDAS = WIDOW / "salidas_paper"
if not SALIDAS.exists() or not (SALIDAS / "tables").exists():
    SALIDAS = WIDOW / "a. salidas_paper"
TABLES = SALIDAS / "tables"
HTML = SALIDAS / "html"
PANEL = WIDOW / "widowhood_panel_preliminar.csv"

OUT_CSV = TABLES / "table_1_descriptive_statistics.csv"
OUT_HTML = HTML / "table_1_descriptive_statistics.html"
PANEL_CSV = TABLES / "table_1_panel_overview.csv"


VARIABLES = [
    ("Demographics", "age_int", "Age"),
    ("Demographics", "female", "Female"),
    ("Demographics", "hhsize", "Household size"),
    ("Demographics", "has_children", "Has children"),
    ("Demographics", "n_children", "Number of children"),
    ("Demographics", "age_at_widowhood", "Age at widowhood"),
    ("Transition", "ever_widowed", "Ever transitions to widowhood"),
    ("Health-related outcomes", "eurod", "EURO-D score"),
    ("Health-related outcomes", "casp", "CASP-12 quality of life"),
    ("Health-related outcomes", "sphus", "Self-rated health"),
    ("Functional outcomes", "adl", "ADL limitations"),
    ("Functional outcomes", "iadl", "IADL limitations"),
    ("Material conditions", "household_income", "Household income"),
    ("Material conditions", "equiv_household_income", "Equivalized household income"),
    ("Material conditions", "log_equiv_household_income", "Log equivalized household income"),
    ("Material conditions", "net_worth", "Net worth"),
    ("Material conditions", "material_difficulty", "Material difficulty"),
    ("Care", "formal_home_care", "Formal home care"),
]


def fmt(x: float) -> str:
    if pd.isna(x):
        return ""
    if abs(x) >= 1000:
        return f"{x:,.0f}".replace(",", ".")
    return f"{x:.3f}"


def within_between_stats(panel: pd.DataFrame, var: str) -> dict[str, float | int]:
    df = panel[["mergeid", var]].copy()
    df[var] = pd.to_numeric(df[var], errors="coerce")
    df = df.dropna(subset=[var])
    if df.empty:
        return {
            "Obs": 0,
            "Individuals": 0,
            "Mean": pd.NA,
            "SD overall": pd.NA,
            "SD between": pd.NA,
            "SD within": pd.NA,
            "Min": pd.NA,
            "Max": pd.NA,
        }
    person_mean = df.groupby("mergeid")[var].mean()
    demeaned = df[var] - df["mergeid"].map(person_mean) + df[var].mean()
    return {
        "Obs": int(len(df)),
        "Individuals": int(df["mergeid"].nunique()),
        "Mean": df[var].mean(),
        "SD overall": df[var].std(),
        "SD between": person_mean.std(),
        "SD within": demeaned.std(),
        "Min": df[var].min(),
        "Max": df[var].max(),
    }


def main() -> None:
    usecols = sorted({v for _, v, _ in VARIABLES if v not in {"female", "age_at_widowhood"}} | {"gender", "mergeid", "survey_year", "yrbirth", "partner_deceased_year"})
    panel = pd.read_csv(PANEL, usecols=lambda c: c in usecols)
    panel["female"] = panel["gender"].eq(2).astype(float)
    panel["partner_deceased_year"] = pd.to_numeric(panel["partner_deceased_year"], errors="coerce")
    panel["age_at_widowhood"] = panel["partner_deceased_year"] - pd.to_numeric(panel["yrbirth"], errors="coerce")
    if "age_int" in panel.columns:
        panel.loc[~panel["age_int"].between(40, 110), "age_int"] = pd.NA
    panel.loc[~panel["age_at_widowhood"].between(40, 110), "age_at_widowhood"] = pd.NA

    person_periods = panel.groupby("mergeid")["survey_year"].nunique()
    overview = pd.DataFrame(
        [
            {"Metric": "Unique individuals", "Value": panel["mergeid"].nunique()},
            {"Metric": "Person-wave observations", "Value": len(panel)},
            {"Metric": "Survey waves", "Value": panel["survey_year"].nunique()},
            {"Metric": "Average waves per individual", "Value": person_periods.mean()},
            {"Metric": "Median waves per individual", "Value": person_periods.median()},
            {"Metric": "Minimum waves per individual", "Value": person_periods.min()},
            {"Metric": "Maximum waves per individual", "Value": person_periods.max()},
            {"Metric": "Balanced panel", "Value": "No"},
        ]
    )
    overview.to_csv(PANEL_CSV, index=False)

    rows = []
    for block, var, label in VARIABLES:
        if var not in panel.columns:
            continue
        stats = within_between_stats(panel, var)
        rows.append(
            {
                "Block": block,
                "Variable": label,
                **stats,
            }
        )
    out = pd.DataFrame(rows)
    out_csv = out.copy()
    out_csv.to_csv(OUT_CSV, index=False)

    display = out.copy()
    for col in ["Mean", "SD overall", "SD between", "SD within", "Min", "Max"]:
        display[col] = display[col].map(fmt)
    for col in ["Obs", "Individuals"]:
        display[col] = display[col].map(lambda x: f"{int(x):,}".replace(",", "."))
    overview_display = overview.copy()
    overview_display["Value"] = overview_display["Value"].map(lambda x: fmt(x) if isinstance(x, float) else (f"{int(x):,}".replace(",", ".") if isinstance(x, int) else x))

    styles = """
    body{font-family:Arial,Helvetica,sans-serif;margin:32px;color:#172026;line-height:1.45}
    table{border-collapse:collapse;font-size:13px;min-width:900px}
    th,td{border-bottom:1px solid #d7e0e3;padding:7px 9px;text-align:right}
    th{background:#edf2f3}
    td:first-child,th:first-child,td:nth-child(2),th:nth-child(2){text-align:left}
    h1{font-size:24px}
    .note{font-size:12px;color:#5d6b73;max-width:900px}
    """
    table = display.to_html(index=False, escape=False)
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Table 1 descriptives</title><style>{styles}</style></head><body>
<h1>Table 1. Panel structure and descriptive statistics, 2004-2022</h1>
<h2>Panel structure</h2>
{overview_display.to_html(index=False, escape=False)}
<h2>Variables</h2>
{table}
<p class="note">Notes: The table reports descriptive statistics for the unbalanced person-wave panel. `Obs` is the number of non-missing person-wave observations. `Individuals` is the number of unique persons contributing at least one non-missing observation. `SD overall` is computed across all person-wave observations; `SD between` is the standard deviation of individual-specific means; `SD within` is the standard deviation of deviations from individual means, re-centered at the overall mean. Monetary variables are reported in the units available in SHARE-derived files. Implausible age values outside 40-110 are set to missing for descriptive purposes.</p>
</body></html>"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_CSV}")
    print(f"Wrote {OUT_HTML}")


if __name__ == "__main__":
    main()
