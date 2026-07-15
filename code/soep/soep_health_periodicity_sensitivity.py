from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "SOEP" / "tables"
DOCS = ROOT / "SOEP" / "docs"
PANEL = TABLES / "soep_widowhood_panel.parquet"

HEALTH_OUTCOMES = [
    "mental_health_mcs",
    "mental_health_nbs",
    "physical_health_pcs",
    "physical_functioning_nbs",
]


def paired_changes(df: pd.DataFrame, ref: int, targets: list[int]) -> pd.DataFrame:
    rows = []
    sub = df[df["event_time"].between(-5, 5)].copy()
    for outcome in HEALTH_OUTCOMES:
        wide = sub.pivot_table(index="pid", columns="event_time", values=outcome, aggfunc="first")
        if ref not in wide.columns:
            continue
        for target in targets:
            if target not in wide.columns:
                continue
            change = (wide[target] - wide[ref]).dropna()
            rows.append(
                {
                    "outcome": outcome,
                    "reference_event_time": ref,
                    "target_event_time": target,
                    "n_persons": int(change.shape[0]),
                    "mean_change": float(change.mean()) if not change.empty else np.nan,
                    "se_change": float(change.std(ddof=1) / np.sqrt(change.shape[0])) if change.shape[0] > 1 else np.nan,
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    df = pd.read_parquet(PANEL)
    checks = pd.concat(
        [
            paired_changes(df, -2, [0, 2, 4]),
            paired_changes(df, -1, [1, 3, 5]),
        ],
        ignore_index=True,
    )
    checks.to_csv(TABLES / "soep_widowhood_health_periodicity_sensitivity.csv", index=False)

    memo = [
        "# SOEP Health Periodicity Sensitivity",
        "",
        "SF-12 health measures are not observed in every SOEP year. This diagnostic avoids treating `t=-1` to `t=0` as a reliable paired contrast for SF-12 when the number of paired observations is nearly zero.",
        "",
        "```",
        checks.to_string(index=False),
        "```",
        "",
        "Output: `tables/soep_widowhood_health_periodicity_sensitivity.csv`",
        "",
    ]
    (DOCS / "soep_widowhood_health_periodicity_sensitivity.md").write_text("\n".join(memo), encoding="utf-8")
    print("Wrote SOEP health periodicity sensitivity outputs")


if __name__ == "__main__":
    main()
