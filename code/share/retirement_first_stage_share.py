from __future__ import annotations

import zipfile
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = PROJECT_ROOT / "Nueva carpeta"
OUT = DATA_ROOT / "output"
RELEASE = "rel9-0-0"
WAVES = ["w1", "w2", "w4", "w5", "w6", "w7", "w8", "w9"]


def zip_for_wave(wave: str) -> Path:
    wave_num = wave.removeprefix("w")
    return DATA_ROOT / f"sharew{wave_num}_{RELEASE}_ALL_datasets_stata.zip"


def member_for_module(zip_path: Path, module: str) -> str | None:
    with zipfile.ZipFile(zip_path) as archive:
        matches = [name for name in archive.namelist() if name.endswith(f"_{module}.dta")]
    if not matches:
        return None
    if len(matches) > 1:
        raise ValueError(f"Multiple matches for {module} in {zip_path.name}: {matches}")
    return matches[0]


def read_ep_wave(wave: str) -> pd.DataFrame:
    zip_path = zip_for_wave(wave)
    member = member_for_module(zip_path, "ep")
    if member is None:
        return pd.DataFrame(columns=["mergeid", "wave"])

    columns = ["mergeid", "ep005_", "ep002_", "ep013_", "ep027_", "ep036_", "ep037_"]
    with zipfile.ZipFile(zip_path) as archive:
        with archive.open(member) as fh:
            header = pd.read_stata(fh, iterator=True, convert_categoricals=False).read(1)
            keep = [column for column in columns if column in header.columns]
        with archive.open(member) as fh:
            df = pd.read_stata(fh, columns=keep, convert_categoricals=False)
    df.insert(1, "wave", wave)
    return df


def read_module_wave(wave: str, module: str, columns: list[str]) -> pd.DataFrame:
    zip_path = zip_for_wave(wave)
    member = member_for_module(zip_path, module)
    if member is None:
        return pd.DataFrame(columns=["mergeid", "wave"])

    with zipfile.ZipFile(zip_path) as archive:
        with archive.open(member) as fh:
            header = pd.read_stata(fh, iterator=True, convert_categoricals=False).read(1)
            keep = [column for column in columns if column in header.columns]
            if "mergeid" not in keep:
                keep.insert(0, "mergeid")
        with archive.open(member) as fh:
            df = pd.read_stata(fh, columns=keep, convert_categoricals=False)
    df.insert(1, "wave", wave)
    return df


def build_labor_panel() -> pd.DataFrame:
    frames = []
    for wave in WAVES:
        df = read_ep_wave(wave)
        if df.empty:
            continue
        out = df[["mergeid", "wave"]].copy()
        status = df["ep005_"].where(df["ep005_"] > 0) if "ep005_" in df else np.nan
        out["job_status"] = status
        out["retired"] = status.eq(1).astype("float").where(status.notna())
        out["employed"] = status.eq(2).astype("float").where(status.notna())
        out["unemployed"] = status.eq(3).astype("float").where(status.notna())
        out["disabled"] = status.eq(4).astype("float").where(status.notna())
        out["homemaker"] = status.eq(5).astype("float").where(status.notna())
        if "ep002_" in df:
            paid_work = df["ep002_"].where(df["ep002_"] > 0)
            out["paid_work_last4w"] = paid_work.eq(1).astype("float").where(paid_work.notna())
        else:
            out["paid_work_last4w"] = np.nan
        if "ep013_" in df:
            out["hours_worked_week"] = df["ep013_"].where(df["ep013_"] >= 0)
        if "ep027_" in df:
            phys = df["ep027_"].where(df["ep027_"] > 0)
            out["job_physically_demanding"] = phys.isin([1, 2]).astype("float").where(phys.notna())
        if "ep036_" in df:
            early = df["ep036_"].where(df["ep036_"] > 0)
            out["looks_for_early_retirement"] = early.isin([1, 2]).astype("float").where(early.notna())
        if "ep037_" in df:
            health_limit = df["ep037_"].where(df["ep037_"] > 0)
            out["afraid_health_limits_work"] = health_limit.isin([1, 2]).astype("float").where(health_limit.notna())
        frames.append(out)
    return pd.concat(frames, ignore_index=True)


def build_imputations_panel() -> pd.DataFrame:
    frames = []
    columns = ["mergeid", "isced", "yedu", "thinc", "thinc2", "hnetw", "fdistress"]
    for wave in WAVES:
        df = read_module_wave(wave, "gv_imputations", columns)
        if df.empty:
            continue
        out = df[["mergeid", "wave"]].copy()
        for column in columns[1:]:
            if column in df:
                out[column] = df[column].where(df[column] >= 0)
        value_cols = [column for column in out.columns if column not in {"mergeid", "wave"}]
        out = out.groupby(["mergeid", "wave"], as_index=False)[value_cols].mean()
        frames.append(out)
    return pd.concat(frames, ignore_index=True)


def age_months_at_interview(df: pd.DataFrame) -> pd.Series:
    birth_month = df["mobirth"].where(df["mobirth"].between(1, 12), 6).fillna(6)
    interview_month = df["int_month"].where(df["int_month"].between(1, 12), 6).fillna(6)
    return (df["int_year"] - df["yrbirth"]) * 12 + (interview_month - birth_month)


def germany_regular_age_months(yrbirth: pd.Series) -> pd.Series:
    y = yrbirth.astype("Int64")
    age = pd.Series(np.nan, index=yrbirth.index, dtype="float")
    age.loc[y <= 1946] = 65 * 12
    for cohort in range(1947, 1959):
        age.loc[y == cohort] = 65 * 12 + (cohort - 1946)
    for cohort in range(1959, 1964):
        age.loc[y == cohort] = 66 * 12 + 2 * (cohort - 1958)
    age.loc[y >= 1964] = 67 * 12
    return age


def france_minimum_age_months(yrbirth: pd.Series, mobirth: pd.Series) -> pd.Series:
    y = yrbirth.astype("Int64")
    m = mobirth.where(mobirth.between(1, 12), 6).fillna(6)
    age = pd.Series(np.nan, index=yrbirth.index, dtype="float")
    age.loc[y <= 1950] = 60 * 12
    age.loc[(y == 1951) & (m <= 6)] = 60 * 12
    age.loc[(y == 1951) & (m >= 7)] = 60 * 12 + 4
    age.loc[y == 1952] = 60 * 12 + 9
    age.loc[y == 1953] = 61 * 12 + 2
    age.loc[y == 1954] = 61 * 12 + 7
    age.loc[y >= 1955] = 62 * 12
    return age


def spain_ordinary_age_months(int_year: pd.Series) -> pd.Series:
    year = int_year.astype("Int64")
    schedule = {
        2013: 65 * 12 + 1,
        2014: 65 * 12 + 2,
        2015: 65 * 12 + 3,
        2016: 65 * 12 + 4,
        2017: 65 * 12 + 5,
        2018: 65 * 12 + 6,
        2019: 65 * 12 + 8,
        2020: 65 * 12 + 10,
        2021: 66 * 12,
        2022: 66 * 12 + 2,
        2023: 66 * 12 + 4,
        2024: 66 * 12 + 6,
        2025: 66 * 12 + 8,
        2026: 66 * 12 + 10,
    }
    age = pd.Series(65 * 12, index=int_year.index, dtype="float")
    for y, months in schedule.items():
        age.loc[year == y] = months
    age.loc[year >= 2027] = 67 * 12
    return age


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


def spain_legal_schedule_table() -> pd.DataFrame:
    years = pd.Series(range(2012, 2028), name="calendar_year")
    ordinary_months = spain_ordinary_age_months(years)
    long_career_years = spain_long_career_threshold_years(years)
    return pd.DataFrame(
        {
            "calendar_year": years,
            "ordinary_age_years": np.floor(ordinary_months / 12).astype(int),
            "ordinary_age_extra_months": (ordinary_months % 12).astype(int),
            "long_career_threshold_years": np.floor(long_career_years).astype(int),
            "long_career_threshold_extra_months": np.round((long_career_years % 1) * 12).astype(int),
            "long_career_age_years": 65,
            "long_career_age_extra_months": 0,
        }
    )


def add_eligibility(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["age_months"] = age_months_at_interview(df)
    df["legal_age_months"] = np.nan
    de = df["country"].eq(12)
    es = df["country"].eq(15)
    fr = df["country"].eq(17)
    df.loc[de, "legal_age_months"] = germany_regular_age_months(df.loc[de, "yrbirth"])
    df.loc[es, "legal_age_months"] = spain_ordinary_age_months(df.loc[es, "int_year"])
    df.loc[fr, "legal_age_months"] = france_minimum_age_months(df.loc[fr, "yrbirth"], df.loc[fr, "mobirth"])
    if "years_worked_pre" in df.columns:
        threshold = spain_long_career_threshold_years(df["int_year"])
        df["spain_long_career_threshold_years_at_interview"] = np.nan
        df.loc[es, "spain_long_career_threshold_years_at_interview"] = threshold.loc[es]
        long_career = df["years_worked_pre"].ge(threshold)
        df.loc[es & long_career, "legal_age_months"] = 65 * 12
    df["eligible_legal"] = df["age_months"].ge(df["legal_age_months"]).astype("float")
    df.loc[df["legal_age_months"].isna() | df["age_months"].isna(), "eligible_legal"] = np.nan
    df["months_to_eligibility"] = df["legal_age_months"] - df["age_months"]
    df["country_name"] = df["country"].map({12: "Germany", 15: "Spain", 17: "France"})
    return df


def simple_fe_regression(df: pd.DataFrame, y: str) -> dict[str, float]:
    # Parsimonious first-stage check:
    # outcome = eligible + age FE + wave FE + birth-cohort FE.
    # We intentionally avoid person FE here because eligibility is near-monotone
    # within person and the first diagnostic is whether legal thresholds bite.
    sub = df[[y, "eligible_legal", "mergeid", "wave", "age_floor", "cohort"]].dropna().copy()
    if len(sub) < 100:
        return {"n": len(sub), "coef": np.nan, "se_cluster_person": np.nan}
    x = pd.concat(
        [
            pd.Series(1.0, index=sub.index, name="const"),
            sub["eligible_legal"].rename("eligible_legal"),
            pd.get_dummies(sub["age_floor"].astype("Int64").astype(str), prefix="age", drop_first=True, dtype=float),
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float),
        ],
        axis=1,
    )
    x_mat = x.to_numpy(dtype=float)
    y_vec = sub[y].to_numpy(dtype=float)
    beta = np.linalg.lstsq(x_mat, y_vec, rcond=None)[0]
    coef = float(beta[1])
    err = y_vec - x_mat @ beta
    bread = np.linalg.pinv(x_mat.T @ x_mat)
    meat = 0.0
    positions = pd.Series(np.arange(len(sub)), index=sub.index)
    for _, idx in sub.groupby("mergeid").groups.items():
        pos = positions.loc[idx].to_numpy()
        xg = x_mat[pos, :]
        eg = err[pos]
        score = xg.T @ eg
        meat += np.outer(score, score)
    cov = bread @ meat @ bread
    se = float(np.sqrt(cov[1, 1]))
    return {"n": len(sub), "coef": coef, "se_cluster_person": se}


def interaction_fe_regression(df: pd.DataFrame, y: str, subgroup: str) -> dict[str, float]:
    sub = df[[y, "eligible_legal", subgroup, "mergeid", "wave", "age_floor", "cohort"]].dropna().copy()
    if len(sub) < 100 or sub[subgroup].nunique() < 2:
        return {"n": len(sub), "coef_main": np.nan, "coef_interaction": np.nan, "se_interaction": np.nan}
    sub["eligible_x_group"] = sub["eligible_legal"] * sub[subgroup]
    x = pd.concat(
        [
            pd.Series(1.0, index=sub.index, name="const"),
            sub["eligible_legal"].rename("eligible_legal"),
            sub["eligible_x_group"].rename("eligible_x_group"),
            sub[subgroup].rename(subgroup),
            pd.get_dummies(sub["age_floor"].astype("Int64").astype(str), prefix="age", drop_first=True, dtype=float),
            pd.get_dummies(sub["wave"].astype(str), prefix="wave", drop_first=True, dtype=float),
            pd.get_dummies(sub["cohort"].astype("Int64").astype(str), prefix="cohort", drop_first=True, dtype=float),
        ],
        axis=1,
    )
    x_mat = x.to_numpy(dtype=float)
    y_vec = sub[y].to_numpy(dtype=float)
    beta = np.linalg.lstsq(x_mat, y_vec, rcond=None)[0]
    err = y_vec - x_mat @ beta
    bread = np.linalg.pinv(x_mat.T @ x_mat)
    meat = 0.0
    positions = pd.Series(np.arange(len(sub)), index=sub.index)
    for _, idx in sub.groupby("mergeid").groups.items():
        pos = positions.loc[idx].to_numpy()
        xg = x_mat[pos, :]
        eg = err[pos]
        score = xg.T @ eg
        meat += np.outer(score, score)
    cov = bread @ meat @ bread
    return {
        "n": len(sub),
        "coef_main": float(beta[1]),
        "coef_interaction": float(beta[2]),
        "se_interaction": float(np.sqrt(cov[2, 2])),
    }


def add_subgroups(analysis: pd.DataFrame) -> pd.DataFrame:
    analysis = analysis.sort_values(["mergeid", "wave_order"]).copy()
    subgroup_cols = [
        "low_education",
        "low_years_education",
        "low_wealth",
        "poor_initial_health",
        "initial_adl_any",
        "initial_iadl_any",
        "ever_physical_job",
        "long_career_pre",
        "manual_pre_jobepisodes",
        "physical_industry_pre",
        "unstable_career_pre",
        "spain_long_career_proxy",
    ]
    first = (
        analysis.groupby("mergeid")
        .agg(
            first_country=("country", "first"),
            first_isced=("isced", "first"),
            first_yedu=("yedu", "first"),
            first_hnetw=("hnetw", "first"),
            first_sphus=("sphus", "first"),
            first_adl=("adl", "first"),
            first_iadl=("iadl", "first"),
            ever_physical_job=("job_physically_demanding", "max"),
            years_worked_pre=("years_worked_pre", "first"),
            manual_pre_jobepisodes=("manual_pre", "first"),
            physical_industry_pre=("physical_industry_pre", "first"),
            unstable_career_pre=("unstable_career_pre", "first"),
            spain_long_career_proxy=("spain_long_career_proxy", "first"),
        )
        .reset_index()
    )
    first["low_education"] = first["first_isced"].le(2).astype("float").where(first["first_isced"].notna())
    first["low_years_education"] = (
        first["first_yedu"]
        .le(first.groupby("first_country")["first_yedu"].transform("median"))
        .astype("float")
        .where(first["first_yedu"].notna())
    )
    first["low_wealth"] = (
        first["first_hnetw"]
        .le(first.groupby("first_country")["first_hnetw"].transform("median"))
        .astype("float")
        .where(first["first_hnetw"].notna())
    )
    first["poor_initial_health"] = (
        first["first_sphus"]
        .ge(first.groupby("first_country")["first_sphus"].transform("median"))
        .astype("float")
        .where(first["first_sphus"].notna())
    )
    first["initial_adl_any"] = first["first_adl"].gt(0).astype("float").where(first["first_adl"].notna())
    first["initial_iadl_any"] = first["first_iadl"].gt(0).astype("float").where(first["first_iadl"].notna())
    first["ever_physical_job"] = first["ever_physical_job"].astype("float")
    first["long_career_pre"] = (
        first["years_worked_pre"]
        .ge(first.groupby("first_country")["years_worked_pre"].transform("median"))
        .astype("float")
        .where(first["years_worked_pre"].notna())
    )
    analysis = analysis.drop(columns=[col for col in subgroup_cols if col in analysis.columns])
    return analysis.merge(
        first[
            ["mergeid", *subgroup_cols]
        ],
        on="mergeid",
        how="left",
        validate="m:1",
    )


def descriptive_event_table(df: pd.DataFrame) -> pd.DataFrame:
    sub = df[df["months_to_eligibility"].between(-36, 48)].copy()
    sub["months_from_eligibility"] = -sub["months_to_eligibility"]
    sub["months_bin"] = pd.cut(
        sub["months_from_eligibility"],
        bins=[-49, -37, -25, -13, -7, -1, 0, 6, 12, 24, 36],
        labels=["[-48,-37]", "[-36,-25]", "[-24,-13]", "[-12,-7]", "[-6,-1]", "0", "[1,6]", "[7,12]", "[13,24]", "[25,36]"],
    )
    return (
        sub.groupby(["country_name", "months_bin"], observed=True)
        .agg(
            n=("mergeid", "size"),
            retired=("retired", "mean"),
            employed=("employed", "mean"),
            paid_work_last4w=("paid_work_last4w", "mean"),
        )
        .reset_index()
    )


def main() -> None:
    base_cols = [
        "mergeid",
        "wave",
        "wave_order",
        "survey_year",
        "int_year",
        "int_month",
        "country",
        "gender",
        "yrbirth",
        "mobirth",
        "age_int",
        "dw",
    ]
    base = pd.read_parquet(OUT / "share_panel_interviewed.parquet", columns=base_cols)
    base = base[base["country"].isin([12, 15, 17]) & base["wave"].isin(WAVES)].copy()
    labor = build_labor_panel()
    panel = base.merge(labor, on=["mergeid", "wave"], how="left", validate="1:1")
    imputations = build_imputations_panel()
    panel = panel.merge(imputations, on=["mergeid", "wave"], how="left", validate="1:1")
    job_summary_path = OUT / "job_episode_reform_person_summary.csv"
    if job_summary_path.exists():
        job_summary_cols = [
            "mergeid",
            "years_worked_pre",
            "manual_pre",
            "physical_industry_pre",
            "unstable_career_pre",
            "spain_long_career_proxy",
        ]
        job_summary = pd.read_csv(job_summary_path, usecols=job_summary_cols)
        panel = panel.merge(job_summary, on="mergeid", how="left", validate="m:1")
    health_cols = ["mergeid", "wave", "sphus", "adl", "iadl", "eurod", "casp", "loneliness"]
    health_path = OUT / "share_panel_analitico.parquet"
    if health_path.exists():
        health = pd.read_parquet(health_path, columns=health_cols)
        panel = panel.merge(health, on=["mergeid", "wave"], how="left", validate="1:1")
    panel = add_eligibility(panel)
    panel["age_floor"] = np.floor(panel["age_int"]).astype("Int64")
    panel["cohort"] = panel["yrbirth"].astype("Int64")

    analysis = panel[panel["age_int"].between(58, 67) & panel["yrbirth"].between(1945, 1960)].copy()
    analysis = add_subgroups(analysis)
    analysis.to_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv", index=False, encoding="utf-8")

    rows = []
    for country_code, country_name in [(12, "Germany"), (15, "Spain"), (17, "France")]:
        cdf = analysis[analysis["country"].eq(country_code)].copy()
        for y in ["retired", "employed", "paid_work_last4w"]:
            result = simple_fe_regression(cdf, y)
            result.update({"country": country_name, "outcome": y})
            rows.append(result)
    results = pd.DataFrame(rows)[["country", "outcome", "n", "coef", "se_cluster_person"]]
    results["t_stat"] = results["coef"] / results["se_cluster_person"]
    results.to_csv(OUT / "retirement_first_stage_de_es_fr_results.csv", index=False, encoding="utf-8")

    health_rows = []
    health_outcomes = ["sphus", "adl", "iadl", "eurod", "casp", "loneliness"]
    first_stage = results[results["outcome"].eq("retired")].set_index("country")["coef"]
    for country_code, country_name in [(12, "Germany"), (15, "Spain"), (17, "France")]:
        cdf = analysis[analysis["country"].eq(country_code)].copy()
        for y in [outcome for outcome in health_outcomes if outcome in cdf.columns]:
            result = simple_fe_regression(cdf, y)
            result.update({"country": country_name, "outcome": y})
            result["wald_iv_per_retirement"] = result["coef"] / first_stage.loc[country_name]
            health_rows.append(result)
    health_results = pd.DataFrame(health_rows)[
        ["country", "outcome", "n", "coef", "se_cluster_person", "wald_iv_per_retirement"]
    ]
    health_results["t_stat"] = health_results["coef"] / health_results["se_cluster_person"]
    health_results.to_csv(OUT / "retirement_health_reduced_form_de_es_fr_results.csv", index=False, encoding="utf-8")

    heterogeneity_rows = []
    subgroups = [
        "low_education",
        "low_years_education",
        "low_wealth",
        "poor_initial_health",
        "initial_adl_any",
        "initial_iadl_any",
        "ever_physical_job",
        "long_career_pre",
        "manual_pre_jobepisodes",
        "physical_industry_pre",
        "unstable_career_pre",
        "spain_long_career_proxy",
    ]
    heterogeneity_outcomes = ["retired", "sphus", "adl", "iadl", "eurod", "casp", "loneliness"]
    for country_code, country_name in [(12, "Germany"), (15, "Spain"), (17, "France")]:
        cdf = analysis[analysis["country"].eq(country_code)].copy()
        for subgroup in subgroups:
            if subgroup not in cdf:
                continue
            for y in [outcome for outcome in heterogeneity_outcomes if outcome in cdf.columns]:
                result = interaction_fe_regression(cdf, y, subgroup)
                result.update({"country": country_name, "outcome": y, "subgroup": subgroup})
                heterogeneity_rows.append(result)
    heterogeneity = pd.DataFrame(heterogeneity_rows)[
        ["country", "outcome", "subgroup", "n", "coef_main", "coef_interaction", "se_interaction"]
    ]
    heterogeneity["t_interaction"] = heterogeneity["coef_interaction"] / heterogeneity["se_interaction"]
    heterogeneity.to_csv(OUT / "retirement_heterogeneity_de_es_fr_results.csv", index=False, encoding="utf-8")

    desc = descriptive_event_table(analysis)
    desc.to_csv(OUT / "retirement_first_stage_de_es_fr_event_bins.csv", index=False, encoding="utf-8")
    spain_schedule = spain_legal_schedule_table()
    spain_schedule.to_csv(OUT / "retirement_spain_legal_schedule.csv", index=False, encoding="utf-8")

    print("Wrote", OUT / "retirement_first_stage_de_es_fr_panel.csv")
    print("Wrote", OUT / "retirement_first_stage_de_es_fr_results.csv")
    print("Wrote", OUT / "retirement_health_reduced_form_de_es_fr_results.csv")
    print("Wrote", OUT / "retirement_heterogeneity_de_es_fr_results.csv")
    print("Wrote", OUT / "retirement_first_stage_de_es_fr_event_bins.csv")
    print("Wrote", OUT / "retirement_spain_legal_schedule.csv")
    print()
    print(results.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print()
    print(health_results.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print()
    focus = heterogeneity[
        heterogeneity["outcome"].isin(["retired", "sphus", "adl", "eurod", "casp"])
        & heterogeneity["subgroup"].isin(
            [
                "low_education",
                "low_wealth",
                "poor_initial_health",
                "ever_physical_job",
                "manual_pre_jobepisodes",
                "physical_industry_pre",
                "unstable_career_pre",
                "spain_long_career_proxy",
            ]
        )
    ]
    print(focus.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print()
    print(desc.to_string(index=False, float_format=lambda x: f"{x:.3f}"))


if __name__ == "__main__":
    main()
