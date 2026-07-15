from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "SOEP"
TABLES = OUT / "tables"
DOCS = OUT / "docs"
SOURCE = Path(r"C:\Users\carlo\Desktop\older workers paper\SOEP V41\extracted\CSV\soepdata")

PL = SOURCE / "pl.csv"
PL_VARS = SOURCE / "pl_variables.csv"
HEALTH = SOURCE / "health.csv"
HEALTH_VARS = SOURCE / "health_variables.csv"
PANEL = TABLES / "soep_widowhood_panel.parquet"


MANUAL_CANDIDATES = [
    ("health", "mcs", "SF-12 mental component", "higher_better"),
    ("health", "pcs", "SF-12 physical component", "higher_better"),
    ("health", "pf_nbs", "SF-12 physical functioning", "higher_better"),
    ("health", "rp_nbs", "SF-12 role physical", "higher_better"),
    ("health", "bp_nbs", "SF-12 bodily pain", "higher_better"),
    ("health", "gh_nbs", "SF-12 general health", "higher_better"),
    ("health", "vt_nbs", "SF-12 vitality", "higher_better"),
    ("health", "mh_nbs", "SF-12 mental health", "higher_better"),
    ("health", "bmi", "Body-mass index", "nonmissing"),
    ("pl", "ple0008", "Current health self-rating", "higher_worse"),
    ("pl", "plh0171", "Satisfaction with health", "higher_better"),
    ("pl", "plh0035", "Worried about own health", "higher_worse"),
    ("pl", "plc0446", "Degree of disability / reduced earning capacity", "higher_worse"),
    ("pl", "plc0595", "Sickness benefit last month", "positive_bad"),
    ("pl", "plc0597", "Sickness benefit previous year", "positive_bad"),
    ("pl", "plb0255", "Absent sick previous year, days", "higher_worse"),
    ("pl", "plb0260", "Absent sick, days", "higher_worse"),
]


def candidate_metadata() -> pd.DataFrame:
    rows = []
    for table, var, fallback_label, direction in MANUAL_CANDIDATES:
        meta_path = HEALTH_VARS if table == "health" else PL_VARS
        meta = pd.read_csv(meta_path)
        hit = meta[meta["variable"].eq(var)]
        label = hit["label"].iloc[0] if not hit.empty else fallback_label
        rows.append({"table": table, "variable": var, "label": label, "direction": direction})
    return pd.DataFrame(rows)


def death_links() -> pd.DataFrame:
    panel = pd.read_parquet(PANEL, columns=["pid", "partner_pid", "partner_death_year"])
    links = panel[["pid", "partner_pid", "partner_death_year"]].drop_duplicates().copy()
    links["partner_pid"] = links["partner_pid"].astype(str)
    links["pre_year_1"] = links["partner_death_year"].astype(int) - 1
    links["pre_year_2"] = links["partner_death_year"].astype(int) - 2
    return links


def read_partner_values(table: str, variables: list[str]) -> pd.DataFrame:
    path = HEALTH if table == "health" else PL
    select_expr = ", ".join([f"try_cast({v} as double) as {v}" for v in variables])
    con = duckdb.connect()
    df = con.execute(
        f"""
        select pid as partner_pid, cast(syear as int) as syear, {select_expr}
        from read_csv_auto('{path}', all_varchar=true)
        """
    ).fetchdf()
    con.close()
    df["partner_pid"] = df["partner_pid"].astype(str)
    for var in variables:
        df.loc[df[var] < 0, var] = np.nan
    return df


def audit_candidates() -> tuple[pd.DataFrame, pd.DataFrame]:
    links = death_links()
    meta = candidate_metadata()
    rows = []
    assigned_frames = [links[["pid", "partner_pid", "partner_death_year", "pre_year_1", "pre_year_2"]].copy()]
    for table, g in meta.groupby("table"):
        variables = g["variable"].tolist()
        values = read_partner_values(table, variables)
        h1 = values.rename(columns={"syear": "pre_year_1", **{v: f"{v}_tminus1" for v in variables}})
        h2 = values.rename(columns={"syear": "pre_year_2", **{v: f"{v}_tminus2" for v in variables}})
        merged = links.merge(h1, on=["partner_pid", "pre_year_1"], how="left")
        merged = merged.merge(h2, on=["partner_pid", "pre_year_2"], how="left")
        keep_cols = ["pid"]
        for var in variables:
            preferred = merged[f"{var}_tminus1"].combine_first(merged[f"{var}_tminus2"])
            timing = np.select(
                [merged[f"{var}_tminus1"].notna(), merged[f"{var}_tminus2"].notna()],
                ["t-1", "t-2"],
                default="missing",
            )
            rows.append(
                {
                    "table": table,
                    "variable": var,
                    "n_tminus1": int(merged[f"{var}_tminus1"].notna().sum()),
                    "n_tminus2_only": int(merged[f"{var}_tminus1"].isna().mul(merged[f"{var}_tminus2"].notna()).sum()),
                    "n_any_predeath": int(preferred.notna().sum()),
                    "share_any_predeath": float(preferred.notna().mean()),
                    "mean_predeath": float(preferred.mean()) if preferred.notna().any() else np.nan,
                    "sd_predeath": float(preferred.std(ddof=1)) if preferred.notna().sum() > 1 else np.nan,
                }
            )
            assigned_frames.append(
                pd.DataFrame(
                    {
                        "pid": merged["pid"],
                        f"{table}_{var}_predeath": preferred,
                        f"{table}_{var}_timing": timing,
                    }
                )
            )
            keep_cols.append(var)
    audit = pd.DataFrame(rows).merge(meta, on=["table", "variable"], how="left")
    assigned = assigned_frames[0]
    for frame in assigned_frames[1:]:
        assigned = assigned.merge(frame, on="pid", how="left")
    return audit.sort_values(["n_any_predeath", "table", "variable"], ascending=[False, True, True]), assigned


def write_memo(audit: pd.DataFrame) -> None:
    focus_cols = [
        "table",
        "variable",
        "label",
        "direction",
        "n_tminus1",
        "n_tminus2_only",
        "n_any_predeath",
        "share_any_predeath",
        "mean_predeath",
        "sd_predeath",
    ]
    lines = [
        "# SOEP Spouse Pre-Death Health Variable Audit",
        "",
        "This audit checks candidate measures of the deceased spouse's health at `death_year - 1`, falling back to `death_year - 2` when `t-1` is missing.",
        "",
        "Candidate coverage:",
        "",
        "```",
        audit[focus_cols].to_string(index=False),
        "```",
        "",
        "Interpretation notes:",
        "",
        "- `health` variables are SF-12 derived scales and BMI. They are closer to objective/standardized health measures, but are not annual in all SOEP years.",
        "- `pl.ple0008` is self-rated current health and has the strongest annual coverage.",
        "- Sickness benefit, disability, and sick leave variables are more objective but may be employment- or benefit-system conditional, so they should be used as robustness/mechanism rather than the main anticipability split unless support is strong.",
        "",
    ]
    (DOCS / "soep_spouse_predeath_health_variable_audit.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    audit, assigned = audit_candidates()
    audit.to_csv(TABLES / "soep_spouse_predeath_health_variable_audit.csv", index=False)
    assigned.to_csv(TABLES / "soep_spouse_predeath_health_measures.csv", index=False)
    write_memo(audit)
    print("Wrote SOEP spouse pre-death health variable audit")


if __name__ == "__main__":
    main()
