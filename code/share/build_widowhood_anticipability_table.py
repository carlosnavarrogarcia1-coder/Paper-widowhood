from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "viudedad DiD"
HTML_DIR = BASE / "a. salidas_paper" / "html"
INPUT = BASE / "widowhood_partner_health_sun_abraham_heterogeneity.csv"
CSV_OUT = BASE / "widowhood_anticipability_main_table.csv"
HTML_OUT = HTML_DIR / "table_anticipability_sa.html"

GROUP_LABELS = {
    "anticipable_health_decline": "Con deterioro previo observado",
    "less_anticipable": "Sin deterioro reciente observado",
}
OUTCOME_LABELS = {
    "eurod": "EURO-D",
    "log_equiv_household_income": "Log renta equivalente",
    "adl": "ADL",
    "casp": "CASP-12",
}


def sig(t: object) -> str:
    if pd.isna(t):
        return ""
    a = abs(float(t))
    if a >= 2.58:
        return "***"
    if a >= 1.96:
        return "**"
    if a >= 1.65:
        return "*"
    return ""


def p_label(p: object) -> str:
    if pd.isna(p):
        return ""
    p = float(p)
    if p < 0.001:
        return "<0,001"
    return f"{p:.3f}".replace(".", ",")


def main() -> None:
    df = pd.read_csv(INPUT)
    focus = df.loc[
        df["event_time"].isin([0, 1]) & df["outcome"].isin(OUTCOME_LABELS),
    ].copy()
    focus["Grupo"] = focus["group_value"].map(GROUP_LABELS)
    focus["Outcome"] = focus["outcome"].map(OUTCOME_LABELS)
    focus["Evento"] = focus["event_time"].map({0: "t=0", 1: "t=+1"})
    focus["Coef."] = focus.apply(lambda r: f"{r['coef']:.3f}{sig(r['t_stat'])}", axis=1)
    focus["EE"] = focus["se_cluster_person"].map(lambda x: f"{x:.3f}")
    focus["p pretrend"] = focus["pretrend_p"].map(p_label)
    focus["N tratados"] = focus["n_treated_group"].map(lambda x: f"{int(x):,}".replace(",", "."))

    wide = focus.pivot_table(
        index=["Grupo", "Outcome", "p pretrend", "N tratados"],
        columns="Evento",
        values=["Coef.", "EE"],
        aggfunc="first",
    ).reset_index()
    wide.columns = [
        " ".join(str(part) for part in col if str(part)).strip() if isinstance(col, tuple) else str(col)
        for col in wide.columns
    ]
    order = [
        (group, outcome)
        for group in ["Con deterioro previo observado", "Sin deterioro reciente observado"]
        for outcome in OUTCOME_LABELS.values()
    ]
    wide["_order"] = wide.apply(
        lambda r: order.index((r["Grupo"], r["Outcome"])) if (r["Grupo"], r["Outcome"]) in order else 99,
        axis=1,
    )
    wide = wide.sort_values("_order").drop(columns="_order")
    preferred_cols = [
        "Grupo",
        "Outcome",
        "Coef. t=0",
        "EE t=0",
        "Coef. t=+1",
        "EE t=+1",
        "p pretrend",
        "N tratados",
    ]
    wide = wide[[col for col in preferred_cols if col in wide.columns]]

    HTML_DIR.mkdir(parents=True, exist_ok=True)
    CSV_OUT.parent.mkdir(parents=True, exist_ok=True)
    wide.to_csv(CSV_OUT, index=False)

    table = wide.to_html(index=False, escape=False)
    page = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Tabla deterioro previo observable</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;margin:0;color:#172026}}
h1{{font-size:20px;margin:0 0 12px}}
table{{border-collapse:collapse;font-size:13px;width:100%}}
th,td{{border-bottom:1px solid #d7e0e3;padding:7px 9px;text-align:right}}
th{{background:#edf2f3}}
td:first-child,th:first-child,td:nth-child(2),th:nth-child(2){{text-align:left}}
.note{{font-size:12px;color:#5d6b73;margin-top:8px}}
</style></head><body>
<h1>Deterioro previo observable del cónyuge: Sun-Abraham</h1>
{table}
<p class="note">Coeficientes relativos a t=-1. Errores estándar agrupados por persona. *** p&lt;0,01; ** p&lt;0,05; * p&lt;0,10. La clasificación usa salud previa observable del cónyuge fallecido en SHARE.</p>
</body></html>"""
    HTML_OUT.write_text(page, encoding="utf-8")
    print(f"Wrote {CSV_OUT}")
    print(f"Wrote {HTML_OUT}")


if __name__ == "__main__":
    main()
