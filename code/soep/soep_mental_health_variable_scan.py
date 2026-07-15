from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "SOEP" / "tables"
DOCS = ROOT / "SOEP" / "docs"
SOURCE = Path(r"C:\Users\carlo\Desktop\older workers paper\SOEP V41\extracted\CSV\soepdata")
PL = SOURCE / "pl.csv"
HEALTH = SOURCE / "health.csv"
PANEL = TABLES / "soep_widowhood_panel.parquet"

PL_CANDIDATES = {
    "life_satisfaction_today_plh0151": ("plh0151", "Satisfaction With Life Today", "0-10, higher better"),
    "current_life_satisfaction_plh0182": ("plh0182", "Current Life Satisfaction", "0-10, higher better"),
    "health_satisfaction_plh0171": ("plh0171", "Satisfaction With Health", "0-10, higher better"),
    "sleep_satisfaction_plh0172": ("plh0172", "Satisfaction With Sleep", "0-10, higher better"),
    "worried_own_health_plh0035": ("plh0035", "Worried About Own Health", "Likely 1 very concerned to 3 not concerned"),
    "anxious_last4w_plh0185": ("plh0185", "Frequency of being worried in the last 4 weeks", "Affect frequency"),
    "happy_last4w_plh0186": ("plh0186", "Frequency of being happy in the last 4 weeks", "Affect frequency"),
    "sad_last4w_plh0187": ("plh0187", "Frequency of being sad in the last 4 weeks", "Affect frequency"),
    "lonely_last4w_plh0407": ("plh0407", "Frequency of being lonely in the last 4 weeks", "Affect frequency"),
    "lonely_often_plh0189": ("plh0189", "Lonely", "Agreement/frequency"),
    "depressive_diagnosis_ple0019_v1": ("ple0019_v1", "Diagnosis: Depressive disorder", "Medical diagnosis module"),
    "complaints_depression_plh0340": ("plh0340", "Complaints: Depression", "Complaint module"),
    "complaints_nervousness_plh0341": ("plh0341", "Complaints: Nervousness", "Complaint module"),
    "cant_stop_worrying_plh0342": ("plh0342", "Complaints: Can't stop worrying", "Complaint module"),
}

HEALTH_CANDIDATES = {
    "sf12_mcs": ("mcs", "MCS: Summary Scale Mental (NBS)", "SF-12, higher better"),
    "sf12_mental_health_mh_nbs": ("mh_nbs", "Mental Health (NBS)", "SF-12 subscale, higher better"),
    "sf12_role_emotional_re_nbs": ("re_nbs", "Role Emotional (NBS)", "SF-12 subscale, higher better"),
    "sf12_social_functioning_sf_nbs": ("sf_nbs", "Social Functioning (NBS)", "SF-12 subscale, higher better"),
    "sf12_vitality_vt_nbs": ("vt_nbs", "Vitality (NBS)", "SF-12 subscale, higher better"),
}


def load_candidate_values() -> pd.DataFrame:
    pl_cols = ", ".join(f"try_cast({var} as double) as {name}" for name, (var, _, _) in PL_CANDIDATES.items())
    health_cols = ", ".join(f"try_cast({var} as double) as {name}" for name, (var, _, _) in HEALTH_CANDIDATES.items())
    query = f"""
    with pl as (
        select pid, cast(syear as int) as syear, {pl_cols}
        from read_csv_auto('{PL}', all_varchar=true)
    ),
    health as (
        select pid, cast(syear as int) as syear, {health_cols}
        from read_csv_auto('{HEALTH}', all_varchar=true)
    )
    select coalesce(pl.pid, health.pid) as pid,
           coalesce(pl.syear, health.syear) as syear,
           {", ".join("pl." + name for name in PL_CANDIDATES)},
           {", ".join("health." + name for name in HEALTH_CANDIDATES)}
    from pl
    full outer join health on pl.pid=health.pid and pl.syear=health.syear
    """
    con = duckdb.connect()
    df = con.execute(query).fetchdf()
    con.close()
    candidate_cols = list(PL_CANDIDATES) + list(HEALTH_CANDIDATES)
    for col in candidate_cols:
        df.loc[df[col] < 0, col] = pd.NA
    return df


def summarize_year_coverage(values: pd.DataFrame) -> pd.DataFrame:
    rows = []
    labels = {name: meta for name, meta in PL_CANDIDATES.items()} | {name: meta for name, meta in HEALTH_CANDIDATES.items()}
    for name, (_, label, coding) in labels.items():
        obs = values[values[name].notna()]
        years = sorted(obs["syear"].dropna().astype(int).unique().tolist())
        rows.append(
            {
                "candidate": name,
                "label": label,
                "coding": coding,
                "first_year": min(years) if years else None,
                "last_year": max(years) if years else None,
                "n_years": len(years),
                "n_person_years": int(obs.shape[0]),
                "years": " ".join(str(y) for y in years),
            }
        )
    return pd.DataFrame(rows)


def summarize_event_support(values: pd.DataFrame) -> pd.DataFrame:
    panel = pd.read_parquet(PANEL)[["pid", "syear", "event_time", "age"]]
    merged = panel.merge(values, on=["pid", "syear"], how="left")
    merged = merged[merged["event_time"].between(-5, 5)]
    rows = []
    for name in list(PL_CANDIDATES) + list(HEALTH_CANDIDATES):
        for event_time, g in merged.groupby("event_time"):
            obs = g[g[name].notna()]
            rows.append(
                {
                    "candidate": name,
                    "event_time": int(event_time),
                    "n_obs": int(obs.shape[0]),
                    "n_persons": int(obs["pid"].nunique()),
                    "mean": float(obs[name].mean()) if not obs.empty else None,
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    values = load_candidate_values()
    year_coverage = summarize_year_coverage(values)
    event_support = summarize_event_support(values)

    year_coverage.to_csv(TABLES / "soep_mental_health_candidate_year_coverage.csv", index=False)
    event_support.to_csv(TABLES / "soep_mental_health_candidate_event_support.csv", index=False)

    compact_support = event_support[event_support["event_time"].isin([-2, -1, 0, 1, 2])]
    compact = (
        compact_support.pivot_table(index="candidate", columns="event_time", values="n_persons", aggfunc="first")
        .reset_index()
        .rename(columns={-2: "n_t_minus2", -1: "n_t_minus1", 0: "n_t0", 1: "n_t1", 2: "n_t2"})
    )
    report = year_coverage.merge(compact, on="candidate", how="left")
    report.to_csv(TABLES / "soep_mental_health_candidate_scan.csv", index=False)

    memo = [
        "# SOEP Mental Health Candidate Variable Scan",
        "",
        "This scan uses SOEP variable labels from the delivered design files and checks actual year coverage and widowhood event-time support.",
        "",
        "```",
        report[
            [
                "candidate",
                "label",
                "first_year",
                "last_year",
                "n_years",
                "n_t_minus2",
                "n_t_minus1",
                "n_t0",
                "n_t1",
                "n_t2",
            ]
        ].to_string(index=False),
        "```",
        "",
        "Generated outputs:",
        "",
        "- `tables/soep_mental_health_candidate_scan.csv`",
        "- `tables/soep_mental_health_candidate_year_coverage.csv`",
        "- `tables/soep_mental_health_candidate_event_support.csv`",
        "",
    ]
    (DOCS / "soep_mental_health_candidate_scan.md").write_text("\n".join(memo), encoding="utf-8")
    print("Wrote SOEP mental health candidate scan")


if __name__ == "__main__":
    main()
