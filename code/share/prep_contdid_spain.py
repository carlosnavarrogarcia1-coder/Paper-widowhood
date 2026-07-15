from __future__ import annotations

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INFILE = PROJECT_ROOT / "Nueva carpeta" / "output" / "retirement_first_stage_de_es_fr_panel.csv"
SCHEDULE = PROJECT_ROOT / "Nueva carpeta" / "output" / "retirement_spain_legal_schedule.csv"
OUTFILE = PROJECT_ROOT / "Nueva carpeta" / "output" / "contdid_spain_panel.csv"


def main() -> None:
    df = pd.read_csv(INFILE)
    df = df[df["country"].eq(15)].copy()

    sched = pd.read_csv(SCHEDULE)
    sched["reform_delay_years"] = sched["ordinary_age_years"] + sched["ordinary_age_extra_months"] / 12.0 - 65.0
    dose_map = sched.set_index("calendar_year")["reform_delay_years"].to_dict()

    df["tname"] = df["survey_year"].astype(int)
    df["gname"] = (df["cohort"].astype(int) + 65).astype(int)
    df.loc[df["gname"] < 2013, "gname"] = 0

    def cohort_dose(g: int) -> float:
        if g == 0:
            return 0.0
        return float(dose_map.get(g, 0.0))

    df["dname"] = df["gname"].map(cohort_dose)

    # Keep only variables needed for contdid plus outcomes and clustering.
    keep = [
        "mergeid",
        "tname",
        "gname",
        "dname",
        "dw",
        "retired",
        "eurod",
        "adl",
        "iadl",
        "sphus",
        "casp",
        "loneliness",
        "age_floor",
        "cohort",
        "gender",
        "low_education",
        "low_years_education",
        "low_wealth",
        "ever_physical_job",
        "manual_pre_jobepisodes",
        "physical_industry_pre",
        "unstable_career_pre",
        "eligible_legal",
        "months_to_eligibility",
    ]
    existing = [c for c in keep if c in df.columns]
    out = df[existing].copy()
    out = out.rename(columns={"mergeid": "id", "tname": "time", "gname": "G", "dname": "D"})
    out = out.sort_values(["id", "time"]).reset_index(drop=True)
    out.to_csv(OUTFILE, index=False, encoding="utf-8")
    print(f"Wrote {OUTFILE}")
    print("Rows:", len(out))
    print("Never treated:", int((out["G"] == 0).sum()))
    print("Ever treated:", int((out["G"] > 0).sum()))
    print(out[["id", "time", "G", "D"]].drop_duplicates().head(15).to_string(index=False))


if __name__ == "__main__":
    main()
