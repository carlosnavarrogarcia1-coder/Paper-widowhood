from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
path = ROOT / "viudedad DiD" / "widowhood_panel_partner_predeath_health.csv"
d = pd.read_csv(path, nrows=5)
print(path)
print(d.shape)
for c in d.columns:
    print(c)
print(d.head().to_string(index=False))
