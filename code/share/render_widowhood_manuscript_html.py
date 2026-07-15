from __future__ import annotations

import html
import os
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "viudedad DiD"
SALIDAS = BASE / "salidas_paper"
if not (SALIDAS / "widowhood_manuscrito_es.md").exists():
    SALIDAS = BASE / "a. salidas_paper"
SRC = SALIDAS / os.environ.get("WIDOWHOOD_MD", "widowhood_manuscrito_es.md")
out_name = os.environ.get("WIDOWHOOD_HTML", "widowhood_manuscrito_es.html")
OUT = SALIDAS / "html" / out_name
OUT_SELFCONTAINED = SALIDAS / "html" / out_name.replace(".html", "_selfcontained.html")


FIGURES_BY_HEADING = {
    "3. Datos y muestra": [
        ("table", "../html/table_1_descriptive_statistics.html", "Tabla 1. Estadistica descriptiva de variables principales."),
    ],
    "5. Resultados principales": [
        ("figure", "../figures/figure_widowhood_sun-abraham-iw-never-controls_eurod.svg", "EURO-D: Sun-Abraham, modelo principal."),
        ("figure", "../figures/figure_widowhood_sun-abraham-iw-never-controls_log_equiv_household_income.svg", "Renta equivalente: Sun-Abraham, modelo principal."),
        ("figure", "../figures/figure_widowhood_sun-abraham-iw-never-controls_adl.svg", "ADL: Sun-Abraham, modelo principal."),
    ],
    "7. Deterioro previo del cónyuge y vulnerabilidad previa": [
        ("table", "../html/table_anticipability_sa.html", "Tabla 2. Deterioro previo observable del conyuge y ajuste multidimensional."),
        ("figure", "../figures/figure_heterogeneity_partner_prior_health.svg", "Heterogeneidad por deterioro previo observable del conyuge."),
        ("figure", "../figures/figure_heterogeneity_region_european_area.svg", "Heterogeneidad por area geografica europea."),
        ("figure", "../figures/figure_heterogeneity_initial_wealth.svg", "Heterogeneidad por riqueza inicial."),
        ("figure", "../figures/figure_heterogeneity_sex.svg", "Heterogeneidad por sexo."),
        ("figure", "../figures/figure_widowhood_partner_health_sa_eurod_anticipable_health_decline.svg", "EURO-D: muerte con deterioro previo observado del conyuge."),
        ("figure", "../figures/figure_widowhood_partner_health_sa_eurod_less_anticipable.svg", "EURO-D: muerte sin deterioro reciente observado."),
        ("figure", "../figures/figure_widowhood_partner_health_sa_log_equiv_household_income_anticipable_health_decline.svg", "Renta equivalente: muerte con deterioro previo observado del conyuge."),
        ("figure", "../figures/figure_widowhood_partner_health_sa_log_equiv_household_income_less_anticipable.svg", "Renta equivalente: muerte sin deterioro reciente observado."),
    ],
    "8. Robustez": [
        ("figure", "../figures/figure_widowhood_stacked_ref_m2_wide_eurod.svg", "EURO-D: stacked DiD, ventana -5 a +5, referencia t=-2."),
        ("figure", "../figures/figure_widowhood_stacked_ref_m2_wide_log_equiv_household_income.svg", "Renta equivalente: stacked DiD, ventana -5 a +5, referencia t=-2."),
        ("figure", "../figures/figure_attrition_observation_rates.svg", "Tasas de observacion alrededor de la viudedad."),
        ("figure", "../figures/figure_attrition_by_partner_prior_health.svg", "Tasas de observacion por deterioro previo del conyuge."),
        ("figure", "../figures/figure_robustness_pairwise_balanced_changes.svg", "Cambios balanceados por pares entre t=-1 y t=+1."),
        ("figure", "../figures/figure_robustness_ipcw_changes_t1.svg", "Sensibilidad a pesos inversos de probabilidad de observacion."),
    ],
}


def inline(text: str) -> str:
    text = html.escape(text)
    text = text.replace("**", "__BOLD__")
    parts = text.split("__BOLD__")
    if len(parts) > 1:
        out = []
        bold = False
        for part in parts:
            out.append(("<strong>" + part + "</strong>") if bold else part)
            bold = not bold
        text = "".join(out)
    text = text.replace("`", "")
    return text


def render(md: str, *, embed_assets: bool = False) -> str:
    blocks: list[str] = []
    paragraph: list[str] = []

    def flush() -> None:
        nonlocal paragraph
        if paragraph:
            blocks.append("<p>" + inline(" ".join(paragraph)) + "</p>")
            paragraph = []

    def asset_path(src: str) -> Path:
        return (OUT.parent / src).resolve()

    def embedded_table(src: str) -> str:
        path = asset_path(src)
        table_html = path.read_text(encoding="utf-8")
        body_match = re.search(r"<body[^>]*>(.*)</body>", table_html, flags=re.IGNORECASE | re.DOTALL)
        body = body_match.group(1) if body_match else table_html
        return f'<div class="embedded-table">{body}</div>'

    def embedded_svg(src: str, caption: str) -> str:
        path = asset_path(src)
        svg = path.read_text(encoding="utf-8")
        svg = re.sub(r"<\?xml[^>]*>\s*", "", svg, count=1, flags=re.IGNORECASE)
        svg = re.sub(r"<!DOCTYPE[^>]*>\s*", "", svg, count=1, flags=re.IGNORECASE)
        return (
            f'<figure><div class="svgwrap" role="img" aria-label="{html.escape(caption, quote=True)}">'
            f"{svg}</div><figcaption>{html.escape(caption)}</figcaption></figure>"
        )

    def figure_grid(items: list[tuple[str, str, str]]) -> str:
        figs = []
        for kind, src, caption in items:
            if kind == "table":
                if embed_assets:
                    figs.append(
                        f'<figure class="wide">{embedded_table(src)}'
                        f"<figcaption>{html.escape(caption)}</figcaption></figure>"
                    )
                else:
                    figs.append(
                        f'<figure class="wide"><iframe src="{html.escape(src, quote=True)}" title="{html.escape(caption, quote=True)}"></iframe>'
                        f"<figcaption>{html.escape(caption)}</figcaption></figure>"
                    )
            else:
                if embed_assets:
                    figs.append(embedded_svg(src, caption))
                else:
                    figs.append(
                        f'<figure><img src="{html.escape(src, quote=True)}" alt="{html.escape(caption, quote=True)}">'
                        f"<figcaption>{html.escape(caption)}</figcaption></figure>"
                    )
        return '<div class="figgrid">' + "".join(figs) + "</div>"

    for raw in md.splitlines():
        line = raw.strip()
        if not line:
            flush()
            continue
        if line.startswith("# "):
            flush()
            blocks.append(f"<h1>{inline(line[2:])}</h1>")
        elif line.startswith("## "):
            flush()
            heading = line[3:]
            blocks.append(f"<h2>{inline(heading)}</h2>")
            if heading in FIGURES_BY_HEADING:
                blocks.append(figure_grid(FIGURES_BY_HEADING[heading]))
        elif line.startswith("### "):
            flush()
            blocks.append(f"<h3>{inline(line[4:])}</h3>")
        else:
            paragraph.append(line)
    flush()
    body = "\n".join(blocks)
    css = """
    body{margin:0;background:#fff;color:#172026;font-family:Arial,Helvetica,sans-serif;line-height:1.6}
    main{max-width:900px;margin:0 auto;padding:44px 28px 80px}
    h1{font-size:34px;line-height:1.15;margin:0 0 24px;border-bottom:2px solid #172026;padding-bottom:18px}
    h2{font-size:23px;margin:34px 0 12px;border-bottom:1px solid #d7e0e3;padding-bottom:6px}
    h3{font-size:18px;margin:24px 0 8px}
    p{font-size:15.5px;margin:10px 0}
    strong{font-weight:700}
    .figgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:14px 0 24px}
    figure{margin:0;border:1px solid #d7e0e3;padding:10px;background:#fff}
    figure.wide{grid-column:1/-1}
    img{max-width:100%;display:block}
    .svgwrap svg{width:100%;height:auto;display:block}
    iframe{width:100%;height:760px;border:0;background:white}
    figcaption{font-size:12.5px;color:#5d6b73;margin-top:7px}
    .embedded-table{overflow-x:auto}
    .embedded-table h1{font-size:20px;border:0;margin:0 0 12px;padding:0}
    .embedded-table h2{font-size:16px;border:0;margin:16px 0 8px;padding:0}
    .embedded-table table{border-collapse:collapse;font-size:13px;min-width:760px;width:100%}
    .embedded-table th,.embedded-table td{border-bottom:1px solid #d7e0e3;padding:7px 9px;text-align:right}
    .embedded-table th{background:#edf2f3}
    .embedded-table td:first-child,.embedded-table th:first-child,.embedded-table td:nth-child(2),.embedded-table th:nth-child(2){text-align:left}
    .embedded-table .note{font-size:12px;color:#5d6b73}
    @media(max-width:760px){main{padding:28px 16px 60px}h1{font-size:27px}.figgrid{grid-template-columns:1fr}}
    """
    return f"<!doctype html><html lang=\"es\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><title>Manuscrito viudedad</title><style>{css}</style></head><body><main>{body}</main></body></html>"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    md = SRC.read_text(encoding="utf-8")
    OUT.write_text(render(md), encoding="utf-8")
    OUT_SELFCONTAINED.write_text(render(md, embed_assets=True), encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"Wrote {OUT_SELFCONTAINED}")


if __name__ == "__main__":
    main()
