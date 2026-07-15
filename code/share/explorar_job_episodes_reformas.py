from __future__ import annotations

import zipfile
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = PROJECT_ROOT / "Nueva carpeta"
OUT = DATA_ROOT / "output"
JOB_ZIP = DATA_ROOT / "sharewX_rel9-0-0_gv_job_episodes_panel_stata.zip"


COUNTRIES = {12: "Germany", 15: "Spain", 17: "France"}


def read_job_panel() -> pd.DataFrame:
    columns = [
        "mergeid",
        "gender",
        "yrbirth",
        "age",
        "year",
        "country",
        "situation",
        "working",
        "unemployed",
        "in_education",
        "retired",
        "mainjob",
        "industry",
        "isco",
        "job_title",
        "working_hours",
        "ret_age",
        "early_age",
    ]
    with zipfile.ZipFile(JOB_ZIP) as archive:
        member = [name for name in archive.namelist() if name.endswith(".dta")][0]
        with archive.open(member) as fh:
            df = pd.read_stata(fh, columns=columns, convert_categoricals=False)
    return df


def spain_long_career_threshold_years(year: pd.Series) -> pd.Series:
    y = year.astype("Int64")
    schedule = {
        2013: 35.0 + 3.0 / 12.0,
        2014: 35.0 + 6.0 / 12.0,
        2015: 35.0 + 9.0 / 12.0,
        2016: 36.0,
        2017: 36.0 + 3.0 / 12.0,
        2018: 36.0 + 6.0 / 12.0,
        2019: 36.0 + 9.0 / 12.0,
        2020: 37.0,
        2021: 37.0 + 3.0 / 12.0,
        2022: 37.0 + 6.0 / 12.0,
        2023: 37.0 + 9.0 / 12.0,
        2024: 38.0,
        2025: 38.0 + 3.0 / 12.0,
        2026: 38.0 + 3.0 / 12.0,
    }
    threshold = pd.Series(np.nan, index=year.index, dtype="float")
    threshold.loc[y <= 2012] = 35.0
    for calendar_year, years in schedule.items():
        threshold.loc[y == calendar_year] = years
    threshold.loc[y >= 2027] = 38.5
    return threshold


def first_eligibility_years() -> pd.DataFrame:
    panel_path = OUT / "retirement_first_stage_de_es_fr_panel.csv"
    cols = ["mergeid", "country", "legal_age_months", "yrbirth", "mobirth"]
    panel = pd.read_csv(panel_path, usecols=cols)
    panel = panel.dropna(subset=["legal_age_months", "yrbirth"]).drop_duplicates("mergeid")
    birth_month = panel["mobirth"].where(panel["mobirth"].between(1, 12), 6).fillna(6)
    panel["eligibility_year_simple"] = np.floor(
        panel["yrbirth"] + (birth_month - 1 + panel["legal_age_months"]) / 12
    ).astype("int")
    return panel[["mergeid", "eligibility_year_simple"]]


def add_job_proxies(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["working_clean"] = df["working"].eq(1).astype("int8")
    df["retired_clean"] = df["retired"].eq(1).astype("int8")
    df["unemployed_clean"] = df["unemployed"].eq(1).astype("int8")
    df["mainjob_clean"] = df["mainjob"].eq(1).astype("int8")
    isco_major = np.floor(df["isco"].where(df["isco"] > 0) / 1000)
    df["isco_major"] = isco_major
    df["manual_isco"] = isco_major.isin([6, 7, 8, 9]).astype("float").where(isco_major.notna())
    df["low_skill_isco"] = isco_major.eq(9).astype("float").where(isco_major.notna())
    df["phys_industry"] = df["industry"].isin([1, 2, 3, 5, 8]).astype("float").where(df["industry"].gt(0))
    df["part_time"] = df["working_hours"].isin([2, 3]).astype("float").where(df["working_hours"].gt(0))
    return df


def build_person_summary(df: pd.DataFrame) -> pd.DataFrame:
    elig = first_eligibility_years()
    df = df.merge(elig, on="mergeid", how="left", validate="m:1")
    df["pre_eligibility"] = df["year"].lt(df["eligibility_year_simple"])
    df["worked_year_pre"] = df["working_clean"].where(df["pre_eligibility"], 0)
    df["unemployed_year_pre"] = df["unemployed_clean"].where(df["pre_eligibility"], 0)
    df["retired_year_pre"] = df["retired_clean"].where(df["pre_eligibility"], 0)
    for col in ["manual_isco", "low_skill_isco", "phys_industry", "part_time"]:
        df[f"{col}_pre"] = df[col].where(df["pre_eligibility"] & df["working_clean"].eq(1))

    summary = (
        df.groupby("mergeid", as_index=False)
        .agg(
            country=("country", "first"),
            gender=("gender", "first"),
            yrbirth=("yrbirth", "first"),
            eligibility_year_simple=("eligibility_year_simple", "first"),
            years_worked_pre=("worked_year_pre", "sum"),
            years_unemployed_pre=("unemployed_year_pre", "sum"),
            years_retired_pre=("retired_year_pre", "sum"),
            years_observed=("year", "count"),
            first_work_year=("year", lambda s: s[df.loc[s.index, "working_clean"].eq(1)].min()),
            last_work_year=("year", lambda s: s[df.loc[s.index, "working_clean"].eq(1)].max()),
            manual_share_pre=("manual_isco_pre", "mean"),
            low_skill_share_pre=("low_skill_isco_pre", "mean"),
            physical_industry_share_pre=("phys_industry_pre", "mean"),
            part_time_share_pre=("part_time_pre", "mean"),
            ret_age_panel=("ret_age", "max"),
            early_age_panel=("early_age", "max"),
        )
    )
    summary["career_span_years"] = summary["last_work_year"] - summary["first_work_year"] + 1
    summary["manual_pre"] = summary["manual_share_pre"].ge(0.5).astype("float").where(summary["manual_share_pre"].notna())
    summary["physical_industry_pre"] = (
        summary["physical_industry_share_pre"].ge(0.5).astype("float").where(summary["physical_industry_share_pre"].notna())
    )
    summary["unstable_career_pre"] = (
        summary["years_unemployed_pre"].gt(0).astype("float").where(summary["eligibility_year_simple"].notna())
    )

    spain = summary["country"].eq(15)
    threshold = spain_long_career_threshold_years(summary["eligibility_year_simple"])
    summary["spain_long_career_threshold_years"] = np.nan
    summary.loc[spain, "spain_long_career_threshold_years"] = threshold.loc[spain]
    summary["spain_long_career_proxy"] = np.nan
    summary.loc[spain, "spain_long_career_proxy"] = (
        summary.loc[spain, "years_worked_pre"].ge(summary.loc[spain, "spain_long_career_threshold_years"]).astype("float")
    )
    return summary


def main() -> None:
    df = read_job_panel()
    df = df[df["country"].isin(COUNTRIES)].copy()
    df = add_job_proxies(df)
    summary = build_person_summary(df)
    summary["country_name"] = summary["country"].map(COUNTRIES)

    out_person = OUT / "job_episode_reform_person_summary.csv"
    summary.to_csv(out_person, index=False, encoding="utf-8")

    diagnostics = (
        summary.groupby(["country", "country_name"], dropna=False)
        .agg(
            persons=("mergeid", "nunique"),
            mean_years_worked_pre=("years_worked_pre", "mean"),
            p50_years_worked_pre=("years_worked_pre", "median"),
            share_manual_pre=("manual_pre", "mean"),
            share_physical_industry_pre=("physical_industry_pre", "mean"),
            share_unstable_career_pre=("unstable_career_pre", "mean"),
            share_with_isco_pre=("manual_share_pre", lambda s: s.notna().mean()),
            spain_share_long_career_proxy=("spain_long_career_proxy", "mean"),
        )
        .reset_index()
    )
    out_diag = OUT / "job_episode_reform_diagnostics.csv"
    diagnostics.to_csv(out_diag, index=False, encoding="utf-8")

    spain = summary[summary["country"].eq(15)].copy()
    spain_bins = (
        spain.assign(
            worked_bin=pd.cut(
                spain["years_worked_pre"],
                bins=[-1, 10, 20, 30, 35, 37.75, 45, 80],
                labels=["0-10", "11-20", "21-30", "31-35", "35-37.75", "37.75-45", "45+"],
            )
        )
        .groupby("worked_bin", observed=True)
        .agg(n=("mergeid", "size"), long_career_proxy=("spain_long_career_proxy", "mean"))
        .reset_index()
    )
    out_spain = OUT / "job_episode_spain_worked_year_bins.csv"
    spain_bins.to_csv(out_spain, index=False, encoding="utf-8")

    print("Wrote", out_person)
    print("Wrote", out_diag)
    print("Wrote", out_spain)
    print()
    print(diagnostics.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    print()
    print(spain_bins.to_string(index=False, float_format=lambda x: f"{x:.3f}"))


if __name__ == "__main__":
    main()
