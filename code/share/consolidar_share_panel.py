from __future__ import annotations

import re
import zipfile
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ROOT = PROJECT_ROOT
if not any(ROOT.glob("sharew*_rel9-0-0_*_stata.zip")) and (PROJECT_ROOT / "Nueva carpeta").exists():
    ROOT = PROJECT_ROOT / "Nueva carpeta"
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

RELEASE = "rel9-0-0"
WAVES = ["w1", "w2", "w3", "w4", "w5", "w6", "w7", "w8", "w8ca", "w9ca", "w9"]
WAVE_ORDER = {wave: i + 1 for i, wave in enumerate(WAVES)}
WAVE_NUM_TO_TOKEN = {
    "1": "w1",
    "2": "w2",
    "3": "w3",
    "4": "w4",
    "5": "w5",
    "6": "w6",
    "7": "w7",
    "8": "w8",
    "8ca": "w8ca",
    "9ca": "w9ca",
    "9": "w9",
}
WAVE_YEAR = {
    "w1": 2004,
    "w2": 2007,
    "w3": 2009,
    "w4": 2011,
    "w5": 2013,
    "w6": 2015,
    "w7": 2017,
    "w8": 2020,
    "w8ca": 2021,
    "w9ca": 2022,
    "w9": 2022,
}


def read_single_dta_from_zip(zip_path: Path, dta_name: str | None = None) -> pd.DataFrame:
    with zipfile.ZipFile(zip_path) as archive:
        members = [name for name in archive.namelist() if name.lower().endswith(".dta")]
        if dta_name is not None:
            members = [name for name in members if Path(name).name == dta_name]
        if len(members) != 1:
            raise ValueError(f"Expected one .dta in {zip_path.name}, found {members}")
        with archive.open(members[0]) as fh:
            return pd.read_stata(fh, convert_categoricals=False)


def read_named_dtas_from_zip(zip_path: Path, pattern: str) -> list[tuple[str, pd.DataFrame]]:
    out: list[tuple[str, pd.DataFrame]] = []
    regex = re.compile(pattern)
    with zipfile.ZipFile(zip_path) as archive:
        for member in archive.namelist():
            if not regex.search(Path(member).name):
                continue
            with archive.open(member) as fh:
                out.append((Path(member).name, pd.read_stata(fh, convert_categoricals=False)))
    return out


def base_var_and_wave(column: str) -> tuple[str, str] | None:
    suffix = re.search(r"_(w(?:[1-9](?:ca)?))$", column)
    if suffix and suffix.group(1) in WAVE_ORDER:
        return column[: suffix.start()], suffix.group(1)

    compact = re.match(r"^(hhid|coupleid|mergeidp)([1-9](?:ca)?)$", column)
    if compact:
        wave = WAVE_NUM_TO_TOKEN.get(compact.group(2))
        if wave:
            return compact.group(1), wave

    return None


def build_cv_panel() -> pd.DataFrame:
    cv_zip = ROOT / f"sharewX_{RELEASE}_gv_allwaves_cv_r_stata.zip"
    wide = read_single_dta_from_zip(cv_zip, f"sharewX_{RELEASE}_gv_allwaves_cv_r.dta")

    wave_columns: dict[str, list[tuple[str, str]]] = {wave: [] for wave in WAVES}
    for column in wide.columns:
        parsed = base_var_and_wave(column)
        if parsed:
            base, wave = parsed
            wave_columns[wave].append((column, base))

    static_cols = [
        col
        for col in [
            "mergeid",
            "country",
            "language",
            "gender",
            "yrbirth",
            "mobirth",
            "firstwave",
            "firstwave_hh",
            "waveid",
            "waveid_hh",
            "interview_ever",
            "interview_ca_ever",
            "interview_xt_ever",
            "deceased_year",
            "deceased_month",
            "deceased_age",
        ]
        if col in wide.columns
    ]

    panels = []
    for wave in WAVES:
        cols = wave_columns[wave]
        if not cols:
            continue
        rename = {column: base for column, base in cols}
        frame = wide[static_cols + list(rename)].rename(columns=rename).copy()
        frame.insert(1, "wave", wave)
        frame.insert(2, "wave_order", WAVE_ORDER[wave])
        frame.insert(3, "survey_year", WAVE_YEAR[wave])
        frame = frame.loc[:, ~frame.columns.duplicated()]
        panels.append(frame)

    panel = pd.concat(panels, ignore_index=True)

    if "interview" in panel.columns:
        panel["in_cv_panel_wave"] = panel["interview"].notna() & (panel["interview"] > 0)
    else:
        panel["in_cv_panel_wave"] = True

    return panel


def build_cross_sectional_weights() -> pd.DataFrame:
    frames = []
    for zip_path in sorted(ROOT.glob(f"sharew[0-9]_{RELEASE}_ALL_datasets_stata.zip")):
        wave_num = re.search(r"sharew([0-9])_", zip_path.name).group(1)
        wave = WAVE_NUM_TO_TOKEN[wave_num]
        named = read_named_dtas_from_zip(zip_path, rf"sharew{wave_num}_{RELEASE}_gv_weights\.dta$")
        if not named:
            continue
        _, df = named[0]

        rename = {}
        for col in df.columns:
            parsed = base_var_and_wave(col)
            if parsed:
                rename[col] = parsed[0]
            elif col in {f"dw_{wave}", f"cchw_{wave}", f"cciw_{wave}"}:
                rename[col] = col.replace(f"_{wave}", "")

        df = df.rename(columns=rename)
        keep = [
            col
            for col in [
                "mergeid",
                "wave",
                "country",
                "language",
                "hhid",
                "mergeidp",
                "coupleid",
                "dw",
                "cchw",
                "cciw",
                "subsample",
                "stratum1",
                "stratum2",
                "psu",
                "ssu",
            ]
            if col in df.columns or col == "wave"
        ]
        df.insert(1, "wave", wave)
        df.insert(2, "wave_order", WAVE_ORDER[wave])
        frames.append(df[keep + (["wave_order"] if "wave_order" not in keep else [])])

    if not frames:
        return pd.DataFrame(columns=["mergeid", "wave"])
    return pd.concat(frames, ignore_index=True)


def build_longitudinal_weights() -> pd.DataFrame:
    zip_path = ROOT / f"sharewX_{RELEASE}_gv_longitudinal_weights_stata.zip"
    frames = []
    for name, df in read_named_dtas_from_zip(zip_path, r"gv_longitudinal_weights_.*\.dta$"):
        combo = re.search(r"weights_(.+)\.dta$", name).group(1)
        weight_cols = [col for col in df.columns if col.startswith(("clhw_", "cliw_", "dw_"))]
        renamed = df.rename(columns={col: f"{col}_{combo}" for col in weight_cols})
        renamed.insert(1, "weight_panel", combo)
        frames.append(renamed)
    return pd.concat(frames, ignore_index=True)


def write_outputs() -> None:
    cv_panel = build_cv_panel()
    cs_weights = build_cross_sectional_weights()

    panel = cv_panel.merge(
        cs_weights.drop(columns=["country", "language"], errors="ignore"),
        on=["mergeid", "wave"],
        how="left",
        suffixes=("", "_weight"),
        validate="m:1",
    )
    if "wave_order_weight" in panel.columns:
        panel = panel.drop(columns=["wave_order_weight"])

    long_weights = build_longitudinal_weights()
    panel_interviewed = panel.loc[panel["in_cv_panel_wave"]].copy()

    panel.to_parquet(OUT / "share_panel_base.parquet", index=False)
    panel.to_csv(OUT / "share_panel_base.csv", index=False, encoding="utf-8")
    panel_interviewed.to_parquet(OUT / "share_panel_interviewed.parquet", index=False)
    panel_interviewed.to_csv(OUT / "share_panel_interviewed.csv", index=False, encoding="utf-8")
    cs_weights.to_parquet(OUT / "share_cross_sectional_weights_long.parquet", index=False)
    cs_weights.to_csv(OUT / "share_cross_sectional_weights_long.csv", index=False, encoding="utf-8")
    long_weights.to_parquet(OUT / "share_longitudinal_weights_long.parquet", index=False)
    long_weights.to_csv(OUT / "share_longitudinal_weights_long.csv", index=False, encoding="utf-8")

    summary = (
        panel.groupby("wave", dropna=False)
        .agg(
            rows=("mergeid", "size"),
            persons=("mergeid", "nunique"),
            interviewed=("in_cv_panel_wave", "sum"),
            rows_with_cross_sectional_weight=("dw", lambda s: int(s.notna().sum()) if "dw" in panel else 0),
        )
        .reset_index()
    )
    summary["wave_order"] = summary["wave"].map(WAVE_ORDER)
    summary = summary.sort_values("wave_order").drop(columns="wave_order")
    summary.to_csv(OUT / "share_panel_summary_by_wave.csv", index=False, encoding="utf-8")

    print(f"Wrote {OUT / 'share_panel_base.parquet'}")
    print(f"Wrote {OUT / 'share_panel_interviewed.parquet'}")
    print(f"Wrote {OUT / 'share_panel_base.csv'}")
    print(f"Wrote {OUT / 'share_panel_summary_by_wave.csv'}")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    write_outputs()
