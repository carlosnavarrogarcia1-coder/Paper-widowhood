from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_ROOT = PROJECT_ROOT / "Nueva carpeta"
RELEASE = "rel9-0-0"

MODULES_OF_INTEREST = {
    "ch",  # children
    "gv_children",
    "hc",  # health care
    "ph",  # physical health
    "mh",  # mental health
    "gv_health",
    "sn",  # social networks
    "sp",  # social support
    "hh",  # household
    "cv_r",
}

KEYWORDS = [
    "child",
    "children",
    "daughter",
    "son",
    "distance",
    "contact",
    "help",
    "care",
    "home care",
    "nursing",
    "formal",
    "paid",
    "adl",
    "iadl",
    "euro",
    "depress",
    "lonel",
    "life satisfaction",
    "satisfaction",
    "health",
    "doctor",
    "hospital",
    "household",
    "partner",
]


def module_from_name(name: str) -> str | None:
    match = re.match(r"sharew[0-9]+_[^_]+(?:-[^_]+)*_(.+)\.dta$", name)
    if not match:
        return None
    return match.group(1)


def wave_from_zip(name: str) -> str:
    match = re.match(r"sharew([0-9]+)_", name)
    if not match:
        raise ValueError(f"Cannot parse wave from {name}")
    return f"w{match.group(1)}"


def label_matches(name: str, label: str) -> bool:
    haystack = f"{name} {label}".lower()
    return any(keyword in haystack for keyword in KEYWORDS)


def read_metadata_from_zip(zip_path: Path, member: str) -> tuple[list[str], dict[str, str]]:
    with zipfile.ZipFile(zip_path) as archive:
        with archive.open(member) as fh:
            reader = pd.read_stata(fh, iterator=True, convert_categoricals=False)
            first_row = reader.read(1)
            columns = list(first_row.columns)
            labels = reader.variable_labels()
    return columns, labels


def build_inventory(data_root: Path) -> pd.DataFrame:
    rows: list[dict[str, object]] = []

    for zip_path in sorted(data_root.glob(f"sharew[0-9]_{RELEASE}_ALL_datasets_stata.zip")):
        wave = wave_from_zip(zip_path.name)
        with zipfile.ZipFile(zip_path) as archive:
            members = [name for name in archive.namelist() if name.lower().endswith(".dta")]

        for member in members:
            file_name = Path(member).name
            module = module_from_name(file_name)
            if module not in MODULES_OF_INTEREST:
                continue

            columns, labels = read_metadata_from_zip(zip_path, member)
            for column in columns:
                label = labels.get(column, "")
                if column in {"mergeid", "hhid", "coupleid", "mergeidp"} or label_matches(column, label):
                    rows.append(
                        {
                            "wave": wave,
                            "module": module,
                            "file": file_name,
                            "variable": column,
                            "label": label,
                        }
                    )

    return pd.DataFrame(rows).sort_values(["module", "variable", "wave"])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, default=DEFAULT_DATA_ROOT)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    output = args.output
    if output is None:
        output = args.data_root / "output" / "inventario_variables_candidatas.csv"

    inventory = build_inventory(args.data_root)
    output.parent.mkdir(parents=True, exist_ok=True)
    inventory.to_csv(output, index=False, encoding="utf-8")

    summary = (
        inventory.groupby(["module", "wave"], dropna=False)
        .agg(variables=("variable", "nunique"))
        .reset_index()
        .pivot(index="module", columns="wave", values="variables")
        .fillna(0)
        .astype(int)
    )

    print(f"Wrote {output}")
    print(summary.to_string())


if __name__ == "__main__":
    main()
