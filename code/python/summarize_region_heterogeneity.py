from pathlib import Path

import pandas as pd

path = Path("viudedad DiD/widowhood_stacked_region_family_heterogeneity.csv")
d = pd.read_csv(path)
focus = d[
    d["group"].eq("geo_region")
    & d["outcome"].isin(["eurod", "log_equiv_household_income", "adl", "iadl", "casp"])
    & d["event_time"].isin([0, 1])
].copy()
focus["coef"] = focus["coef"].round(3)
focus["se_cluster_person"] = focus["se_cluster_person"].round(3)
focus["pretrend_p"] = focus["pretrend_p"].round(3)
print(
    focus[
        [
            "group_value",
            "outcome",
            "event_time",
            "coef",
            "se_cluster_person",
            "pretrend_p",
            "n_treated_group",
        ]
    ]
    .sort_values(["outcome", "group_value", "event_time"])
    .to_string(index=False)
)
