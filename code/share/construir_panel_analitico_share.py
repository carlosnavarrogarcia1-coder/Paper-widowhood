from __future__ import annotations

import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = PROJECT_ROOT / "Nueva carpeta"
OUT = DATA_ROOT / "output"
RELEASE = "rel9-0-0"
WAVES = ["w1", "w2", "w4", "w5", "w6", "w7", "w8", "w9"]
CHILD_EVENT_WAVES = ["w4", "w6", "w8", "w9"]
WAVE_ORDER = {"w1": 1, "w2": 2, "w4": 4, "w5": 5, "w6": 6, "w7": 7, "w8": 8, "w9": 9}

COUNTRY_REGIME = {
    11: "continental",  # Austria
    12: "continental",  # Germany
    13: "nordic",  # Sweden
    14: "continental",  # Netherlands
    15: "mediterranean",  # Spain
    16: "mediterranean",  # Italy
    17: "continental",  # France
    18: "nordic",  # Denmark
    19: "mediterranean",  # Greece
    20: "continental",  # Switzerland
    23: "continental",  # Belgium
    25: "other",  # Israel
    28: "eastern",  # Czech Republic
    29: "eastern",  # Poland
    30: "liberal",  # Ireland
    31: "continental",  # Luxembourg
    32: "eastern",  # Hungary
    33: "mediterranean",  # Portugal
    34: "eastern",  # Slovenia
    35: "eastern",  # Estonia
    47: "eastern",  # Croatia
    48: "eastern",  # Lithuania
    51: "eastern",  # Bulgaria
    53: "eastern",  # Cyprus
    55: "nordic",  # Finland
    57: "eastern",  # Latvia
    59: "eastern",  # Malta
    61: "eastern",  # Romania
    63: "eastern",  # Slovakia
}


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


def read_module(wave: str, module: str, columns: list[str] | None = None) -> pd.DataFrame:
    zip_path = zip_for_wave(wave)
    member = member_for_module(zip_path, module)
    if member is None:
        return pd.DataFrame(columns=["mergeid", "wave"])

    with zipfile.ZipFile(zip_path) as archive:
        with archive.open(member) as fh:
            header = pd.read_stata(fh, iterator=True, convert_categoricals=False).read(1)
            available = set(header.columns)

    if columns is None:
        keep = None
    else:
        keep = [column for column in columns if column in available]
        if "mergeid" not in keep:
            keep.insert(0, "mergeid")

    with zipfile.ZipFile(zip_path) as archive:
        with archive.open(member) as fh:
            df = pd.read_stata(fh, columns=keep, convert_categoricals=False)

    df.insert(1, "wave", wave)
    return df


def clean_negative(series: pd.Series) -> pd.Series:
    return series.where(series >= 0)


def any_positive(df: pd.DataFrame, columns: list[str]) -> pd.Series:
    present = [column for column in columns if column in df.columns]
    if not present:
        return pd.Series(np.nan, index=df.index)
    valid = df[present].where(df[present] >= 0)
    return valid.eq(1).any(axis=1).astype("float").where(valid.notna().any(axis=1))


def build_children_panel() -> pd.DataFrame:
    frames = []
    child_slots = range(1, 21)
    cols = ["mergeid", "ch001_"]
    cols += [f"ch_proximity_{i}" for i in child_slots]
    cols += [f"ch_contact_{i}" for i in child_slots]

    for wave in CHILD_EVENT_WAVES:
        df = read_module(wave, "gv_children", cols)
        if df.empty:
            continue

        proximity_cols = [c for c in df.columns if re.match(r"ch_proximity_[0-9]+$", c)]
        contact_cols = [c for c in df.columns if re.match(r"ch_contact_[0-9]+$", c)]

        prox = df[proximity_cols].where(df[proximity_cols] > 0)
        contact = df[contact_cols].where(df[contact_cols] > 0)

        out = df[["mergeid", "wave"]].copy()
        out["n_children"] = clean_negative(df["ch001_"]) if "ch001_" in df else np.nan
        out["n_children_observed_proximity"] = prox.notna().sum(axis=1)
        out["min_child_proximity"] = prox.min(axis=1)
        out["n_children_close_25km"] = prox.le(5).sum(axis=1).where(prox.notna().any(axis=1))
        out["has_child_close_25km"] = out["n_children_close_25km"].gt(0).astype("float")
        out.loc[out["n_children_close_25km"].isna(), "has_child_close_25km"] = np.nan
        out["n_children_100km_plus"] = prox.ge(7).sum(axis=1).where(prox.notna().any(axis=1))
        out["best_child_contact"] = contact.min(axis=1)
        out["has_weekly_child_contact"] = contact.le(3).any(axis=1).astype("float").where(contact.notna().any(axis=1))
        frames.append(out)

    return pd.concat(frames, ignore_index=True)


def build_health_care_panel() -> pd.DataFrame:
    frames = []
    cols = [
        "mergeid",
        "hc029_",
        "hc031_",
        "hc032d1",
        "hc032d2",
        "hc032d3",
        "hc033_",
        "hc034_",
        "hc035_",
        "hc036_",
        "hc127d1",
        "hc127d2",
        "hc127d4",
    ]

    for wave in WAVES:
        df = read_module(wave, "hc", cols)
        if df.empty:
            continue

        out = df[["mergeid", "wave"]].copy()
        formal_items = ["hc032d1", "hc032d2", "hc032d3", "hc127d1", "hc127d2", "hc127d4"]
        out["formal_home_care"] = any_positive(df, formal_items)

        intensity_items = [column for column in ["hc033_", "hc034_", "hc035_", "hc036_"] if column in df]
        if intensity_items:
            intensity = df[intensity_items].where(df[intensity_items] >= 0)
            out["formal_home_care_intensity_observed"] = intensity.notna().any(axis=1)
            out["formal_home_care"] = out["formal_home_care"].where(
                out["formal_home_care"].notna(),
                intensity.gt(0).any(axis=1).astype("float").where(intensity.notna().any(axis=1)),
            )
        else:
            out["formal_home_care_intensity_observed"] = False

        if "hc029_" in df:
            nursing = df["hc029_"].where(df["hc029_"] >= 0)
            out["nursing_home_12m"] = nursing.isin([1, 3]).astype("float").where(nursing.notna())
        else:
            out["nursing_home_12m"] = np.nan

        if "hc031_" in df:
            weeks = df["hc031_"].where(df["hc031_"] >= 0)
            out["nursing_home_weeks"] = weeks
            out["nursing_home_12m"] = out["nursing_home_12m"].where(
                out["nursing_home_12m"].notna(),
                weeks.gt(0).astype("float").where(weeks.notna()),
            )
        else:
            out["nursing_home_weeks"] = np.nan

        out["any_formal_care"] = (
            pd.concat([out["formal_home_care"], out["nursing_home_12m"]], axis=1)
            .eq(1)
            .any(axis=1)
            .astype("float")
            .where(pd.concat([out["formal_home_care"], out["nursing_home_12m"]], axis=1).notna().any(axis=1))
        )
        frames.append(out)

    return pd.concat(frames, ignore_index=True)


def build_health_panel() -> pd.DataFrame:
    frames = []
    cols = ["mergeid", "adl", "adl2", "iadl", "iadl2", "eurod", "eurodcat", "loneliness", "sphus", "casp"]
    for wave in WAVES:
        df = read_module(wave, "gv_health", cols)
        if df.empty:
            continue
        out = df[[c for c in ["mergeid", "wave"] + cols[1:] if c in df.columns]].copy()
        for column in out.columns:
            if column not in {"mergeid", "wave"}:
                out[column] = clean_negative(out[column])
        frames.append(out)
    return pd.concat(frames, ignore_index=True)


def add_event_time(panel: pd.DataFrame) -> pd.DataFrame:
    panel = panel.sort_values(["mergeid", "wave_order"]).copy()
    event_sample = panel["wave"].isin(CHILD_EVENT_WAVES)
    close_for_event = panel["has_child_close_25km"].where(event_sample)
    panel["lag_has_child_close_25km"] = close_for_event.groupby(panel["mergeid"]).shift(1)
    panel["loss_close_child_event"] = (
        panel["lag_has_child_close_25km"].eq(1) & close_for_event.eq(0)
    ).astype("int8")
    panel.loc[
        panel["lag_has_child_close_25km"].isna() | close_for_event.isna(),
        "loss_close_child_event",
    ] = 0

    first_event = (
        panel.loc[panel["loss_close_child_event"].eq(1)]
        .groupby("mergeid")["wave_order"]
        .min()
        .rename("first_loss_close_child_wave_order")
    )
    panel = panel.merge(first_event, on="mergeid", how="left")
    panel["ever_loss_close_child"] = panel["first_loss_close_child_wave_order"].notna().astype("int8")
    panel["event_time_loss_close_child"] = panel["wave_order"] - panel["first_loss_close_child_wave_order"]
    return panel


def write_outputs() -> None:
    base = pd.read_parquet(OUT / "share_panel_interviewed.parquet")
    base = base.loc[base["wave"].isin(WAVES)].copy()
    keep_base = [
        "mergeid",
        "wave",
        "wave_order",
        "survey_year",
        "country",
        "gender",
        "yrbirth",
        "age_int",
        "hhsize",
        "partnerinhh",
        "dw",
    ]
    base = base[[column for column in keep_base if column in base.columns]]
    base["welfare_regime"] = base["country"].map(COUNTRY_REGIME)

    panel = base.merge(build_children_panel(), on=["mergeid", "wave"], how="left", validate="1:1")
    panel = panel.merge(build_health_care_panel(), on=["mergeid", "wave"], how="left", validate="1:1")
    panel = panel.merge(build_health_panel(), on=["mergeid", "wave"], how="left", validate="1:1")

    panel["regular_wave_for_main_analysis"] = panel["wave"].isin(["w4", "w5", "w6", "w7", "w8", "w9"])
    panel["child_event_wave"] = panel["wave"].isin(CHILD_EVENT_WAVES)
    panel["has_children"] = panel["n_children"].gt(0).astype("float").where(panel["n_children"].notna())
    panel = add_event_time(panel)

    out_parquet = OUT / "share_panel_analitico.parquet"
    out_csv = OUT / "share_panel_analitico.csv"
    panel.to_parquet(out_parquet, index=False)
    panel.to_csv(out_csv, index=False, encoding="utf-8")

    diagnostics = (
        panel.groupby("wave", dropna=False)
        .agg(
            rows=("mergeid", "size"),
            persons=("mergeid", "nunique"),
            with_children=("has_children", "sum"),
            has_close_child=("has_child_close_25km", "sum"),
            loss_close_child_events=("loss_close_child_event", "sum"),
            formal_home_care=("formal_home_care", "sum"),
            nursing_home_12m=("nursing_home_12m", "sum"),
            any_formal_care=("any_formal_care", "sum"),
        )
        .reset_index()
    )
    diagnostics.to_csv(OUT / "diagnostico_panel_analitico.csv", index=False, encoding="utf-8")

    print(f"Wrote {out_parquet}")
    print(f"Wrote {out_csv}")
    print(f"Wrote {OUT / 'diagnostico_panel_analitico.csv'}")
    print(diagnostics.to_string(index=False))
    print()
    print("Persons with first loss-close-child event:", int(panel["ever_loss_close_child"].groupby(panel["mergeid"]).max().sum()))


if __name__ == "__main__":
    write_outputs()
