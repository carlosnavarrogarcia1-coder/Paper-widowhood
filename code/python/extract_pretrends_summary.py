from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
TABLES = ROOT / "viudedad DiD" / "a. salidas_paper" / "tables"
OUT = TABLES / "pretrend_coefficients_summary.csv"


FILES = {
    "sun_abraham_main": TABLES / "widowhood_sun_abraham_results.csv",
    "stacked_did": TABLES / "widowhood_stacked_did_results.csv",
    "stacked_ref_m2_wide": TABLES / "widowhood_stacked_did_ref_m2_wide_results.csv",
    "callaway_santanna_simple": TABLES / "widowhood_callaway_santanna_simple_results.csv",
}


def norm(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "coef" not in df.columns and "estimate" in df.columns:
        df = df.rename(columns={"estimate": "coef"})
    if "se_cluster_person" not in df.columns:
        for c in ["std_error", "se", "stderr"]:
            if c in df.columns:
                df = df.rename(columns={c: "se_cluster_person"})
                break
    return df


rows = []
for name, path in FILES.items():
    if not path.exists():
        continue
    d = norm(pd.read_csv(path))
    if "event_time" not in d.columns:
        continue
    d["event_time"] = pd.to_numeric(d["event_time"], errors="coerce")
    pre = d[d["event_time"].lt(0)].copy()
    # Drop the omitted reference if it appears explicitly with coef 0.
    pre = pre[~((pre["event_time"].eq(-1)) & (pre["coef"].abs().lt(1e-12)))]
    for outcome, g in pre.groupby("outcome"):
        g = g.sort_values("event_time")
        max_abs = g["coef"].abs().max()
        rows.append(
            {
                "specification": name,
                "outcome": outcome,
                "pre_event_times": ",".join(str(int(x)) for x in g["event_time"]),
                "pre_coefficients": ",".join(f"{x:.3f}" for x in g["coef"]),
                "max_abs_pre_coef": max_abs,
                "pretrend_p": g["pretrend_p"].dropna().iloc[0] if "pretrend_p" in g.columns and g["pretrend_p"].notna().any() else pd.NA,
            }
        )

res = pd.DataFrame(rows)
res.to_csv(OUT, index=False)
print(res.to_string(index=False))
print(OUT)
