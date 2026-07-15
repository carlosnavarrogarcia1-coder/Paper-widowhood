from __future__ import annotations

import html
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "viudedad DiD"
DOCS = ROOT / "docs"
FIGS = DOCS / "figures"

HTML_OUT = DOCS / "widowhood_paper_draft_es.html"
MD_OUT = DOCS / "widowhood_paper_draft_es.md"


OUTCOME_LABELS = {
    "eurod": "EURO-D",
    "casp": "CASP-12",
    "sphus": "Salud autopercibida",
    "log_equiv_household_income": "Log renta equivalente del hogar",
    "log_household_income": "Log renta total del hogar",
    "adl": "Limitaciones ADL",
    "iadl": "Limitaciones IADL",
}

PRIMARY_OUTCOMES = [
    "eurod",
    "casp",
    "log_equiv_household_income",
    "adl",
    "iadl",
]


def read_csv(name: str) -> pd.DataFrame:
    path = OUT / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def fmt_num(x, digits: int = 3) -> str:
    if pd.isna(x):
        return ""
    try:
        return f"{float(x):,.{digits}f}"
    except (TypeError, ValueError):
        return str(x)


def fmt_int(x) -> str:
    if pd.isna(x):
        return ""
    try:
        return f"{int(round(float(x))):,}".replace(",", ".")
    except (TypeError, ValueError):
        return str(x)


def p_label(p) -> str:
    if pd.isna(p):
        return ""
    p = float(p)
    if p < 0.001:
        return "<0,001"
    return f"{p:.3f}".replace(".", ",")


def sig(t) -> str:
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


def esc(s: object) -> str:
    return html.escape(str(s), quote=True)


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    out = ["| " + " | ".join(headers) + " |"]
    out.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for row in rows:
        out.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(out)


def html_table(headers: list[str], rows: list[list[object]], klass: str = "") -> str:
    cls = f' class="{klass}"' if klass else ""
    thead = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = []
    for row in rows:
        body.append("<tr>" + "".join(f"<td>{esc(x)}</td>" for x in row) + "</tr>")
    return f"<table{cls}><thead><tr>{thead}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def pick(df: pd.DataFrame, outcome: str, event: int) -> pd.Series | None:
    if df.empty:
        return None
    x = df[(df["outcome"] == outcome) & (df["event_time"] == event)]
    if x.empty:
        return None
    return x.iloc[0]


def sa_summary_rows(sa: pd.DataFrame) -> list[list[str]]:
    rows = []
    for outcome in PRIMARY_OUTCOMES:
        r0 = pick(sa, outcome, 0)
        r1 = pick(sa, outcome, 1)
        pre = r0["pretrend_p"] if r0 is not None and "pretrend_p" in r0 else pd.NA
        rows.append(
            [
                OUTCOME_LABELS[outcome],
                f"{fmt_num(r0['coef'])}{sig(r0['t_stat'])}" if r0 is not None else "",
                fmt_num(r0["se_cluster_person"]) if r0 is not None else "",
                f"{fmt_num(r1['coef'])}{sig(r1['t_stat'])}" if r1 is not None else "",
                fmt_num(r1["se_cluster_person"]) if r1 is not None else "",
                p_label(pre),
                robustness_label(outcome, pre),
            ]
        )
    return rows


def robustness_label(outcome: str, pre_p) -> str:
    if outcome == "eurod":
        return "Alta"
    if outcome == "log_equiv_household_income":
        return "Media-alta"
    if outcome == "adl":
        return "Alta, efecto retardado"
    if outcome == "iadl":
        return "Media"
    if outcome == "casp":
        return "Media: sensibilidad en pretrends"
    if pd.isna(pre_p):
        return "Pendiente"
    return "Alta" if float(pre_p) >= 0.10 else "Media"


def stacked_rows(stacked: pd.DataFrame) -> list[list[str]]:
    rows = []
    for outcome in PRIMARY_OUTCOMES:
        r0 = pick(stacked, outcome, 0)
        r1 = pick(stacked, outcome, 1)
        rows.append(
            [
                OUTCOME_LABELS[outcome],
                f"{fmt_num(r0['coef'])}{sig(r0['t_stat'])}" if r0 is not None else "",
                fmt_num(r0["se_cluster_person"]) if r0 is not None else "",
                f"{fmt_num(r1['coef'])}{sig(r1['t_stat'])}" if r1 is not None else "",
                fmt_num(r1["se_cluster_person"]) if r1 is not None else "",
                p_label(r0["pretrend_p"]) if r0 is not None else "",
            ]
        )
    return rows


def mechanism_rows(mech: pd.DataFrame) -> list[list[str]]:
    rows = []
    for outcome in ["eurod", "casp"]:
        for sample in [
            "mental_baseline",
            "mental_plus_income",
            "mental_plus_income_wealth",
            "mental_plus_income_wealth_function",
        ]:
            x = mech[
                (mech["sample"] == sample)
                & (mech["outcome"] == outcome)
                & (mech["event_bin"] == 0)
            ]
            if x.empty:
                continue
            r = x.iloc[0]
            rows.append(
                [
                    OUTCOME_LABELS[outcome],
                    sample.replace("mental_", "").replace("_", " + "),
                    f"{fmt_num(r['coef'])}{sig(r['t_stat'])}",
                    fmt_num(r["se_cluster_person"]),
                ]
            )
    return rows


def wealth_rows(wealth: pd.DataFrame) -> list[list[str]]:
    if wealth.empty:
        return []
    labels = {
        "low_initial_wealth": "Baja riqueza inicial",
        "high_initial_wealth": "Alta riqueza inicial",
    }
    rows = []
    for outcome in ["eurod", "log_equiv_household_income", "adl", "casp"]:
        for group in ["low_initial_wealth", "high_initial_wealth"]:
            x0 = wealth[
                (wealth["outcome"] == outcome)
                & (wealth["group_value"] == group)
                & (wealth["event_time"] == 0)
            ]
            x1 = wealth[
                (wealth["outcome"] == outcome)
                & (wealth["group_value"] == group)
                & (wealth["event_time"] == 1)
            ]
            if x0.empty:
                continue
            r0 = x0.iloc[0]
            r1 = x1.iloc[0] if not x1.empty else None
            rows.append(
                [
                    OUTCOME_LABELS[outcome],
                    labels[group],
                    f"{fmt_num(r0['coef'])}{sig(r0['t_stat'])}",
                    fmt_num(r0["se_cluster_person"]),
                    f"{fmt_num(r1['coef'])}{sig(r1['t_stat'])}" if r1 is not None else "",
                    fmt_num(r1["se_cluster_person"]) if r1 is not None else "",
                    p_label(r0["pretrend_p"]),
                ]
            )
    return rows


def descriptive_rows(sample: pd.DataFrame, desc: pd.DataFrame) -> list[list[str]]:
    metrics = {
        "unique_persons": "Personas",
        "panel_rows": "Persona-olas",
        "ever_widowed_persons": "Transiciones a viudedad",
        "countries": "Paises",
        "waves": "Olas",
    }
    rows = []
    if not sample.empty:
        for metric, label in metrics.items():
            x = sample[sample["metric"] == metric]
            if not x.empty:
                rows.append([label, fmt_int(x.iloc[0]["value"])])
    if not desc.empty:
        for outcome in PRIMARY_OUTCOMES:
            x = desc[desc["outcome"] == outcome]
            if not x.empty:
                r = x.iloc[0]
                rows.append(
                    [
                        f"{OUTCOME_LABELS[outcome]}: media (DE)",
                        f"{fmt_num(r['mean'])} ({fmt_num(r['sd'])})",
                    ]
                )
    return rows


def sex_rows(sex: pd.DataFrame) -> list[list[str]]:
    if sex.empty:
        return []
    group_col = "group_value" if "group_value" in sex.columns else "sex"
    if group_col not in sex.columns:
        return []
    rows = []
    for outcome in ["eurod", "casp", "log_equiv_household_income"]:
        for group in ["female", "male"]:
            x = sex[
                (sex["outcome"] == outcome)
                & (sex["event_time"] == 0)
                & (sex[group_col].astype(str).str.lower() == group)
            ]
            if x.empty:
                continue
            r = x.iloc[0]
            rows.append(
                [
                    OUTCOME_LABELS[outcome],
                    "Mujeres" if group == "female" else "Hombres",
                    f"{fmt_num(r['coef'])}{sig(r['t_stat'])}",
                    fmt_num(r["se_cluster_person"]),
                    p_label(r["pretrend_p"]),
                ]
            )
    return rows


def figure(path_name: str, caption: str) -> str:
    path = FIGS / path_name
    if not path.exists():
        return ""
    rel = Path("figures") / path_name
    return (
        f'<figure><img src="{esc(rel.as_posix())}" alt="{esc(caption)}">'
        f"<figcaption>{esc(caption)}</figcaption></figure>"
    )


def make_md(sa: pd.DataFrame, stacked: pd.DataFrame, sample: pd.DataFrame, desc: pd.DataFrame) -> str:
    rows = sa_summary_rows(sa)
    stacked_rs = stacked_rows(stacked)
    desc_rs = descriptive_rows(sample, desc)
    return f"""# Transicion a la viudedad, salud y condiciones materiales en Europa

## Resumen

Este borrador estudia como la transicion a la viudedad afecta la salud mental, la calidad de vida, la situacion funcional y las condiciones materiales de las personas mayores en Europa. Usamos SHARE 2004-2022 y explotamos la variacion en el momento de fallecimiento de la pareja mediante un diseno de event study con adopcion escalonada. La especificacion principal usa Sun y Abraham con controles nunca tratados; los resultados se contrastan con stacked DiD y una implementacion dinamica tipo Callaway y Sant'Anna.

El resultado central es claro: la viudedad produce un deterioro inmediato y grande de salud mental, una caida de bienestar subjetivo y una perdida material visible alrededor del primer ano tras la transicion. Los efectos funcionales son menos instantaneos, pero aparecen de forma retardada en ADL/IADL. Los controles por renta y riqueza apenas modifican el efecto en salud mental, lo que sugiere que el canal emocional y de reorganizacion social no queda explicado mecanicamente por la perdida de recursos economicos.

## Tabla 1. Muestra y descriptivos

{md_table(["Concepto", "Valor"], desc_rs)}

## Tabla 2. Resultados principales: Sun-Abraham

{md_table(["Outcome", "t=0", "EE", "t=+1", "EE", "p pretrend", "Lectura"], rows)}

## Tabla 3. Robustez: stacked DiD

{md_table(["Outcome", "t=0", "EE", "t=+1", "EE", "p pretrend"], stacked_rs)}

## Comentario de interpretacion

La evidencia mas fuerte para el paper esta en EURO-D, renta equivalente y ADL retardado. CASP es sustantivamente relevante, pero debe narrarse con cautela porque Sun-Abraham detecta diferencias previas; stacked DiD mejora el diagnostico. IADL apoya la historia funcional, aunque conviene tratarlo como resultado complementario hasta terminar la seleccion final de outcomes.

## Siguiente paso metodologico

El siguiente bloque que falta cerrar es heterogeneidad por riqueza inicial. La especificacion recomendada es dividir a las personas segun riqueza neta inicial por debajo o por encima de la mediana de su pais, evitando usar riqueza contemporanea como control post-tratamiento.
"""


def make_html(
    sa: pd.DataFrame,
    stacked: pd.DataFrame,
    cs: pd.DataFrame,
    mech: pd.DataFrame,
    sample: pd.DataFrame,
    desc: pd.DataFrame,
    sex: pd.DataFrame,
    wealth: pd.DataFrame,
) -> str:
    sa_rows = sa_summary_rows(sa)
    stacked_rs = stacked_rows(stacked)
    mech_rs = mechanism_rows(mech)
    desc_rs = descriptive_rows(sample, desc)
    sex_rs = sex_rows(sex)
    wealth_rs = wealth_rows(wealth)

    cs_note = ""
    if not cs.empty:
        eurod1 = pick(cs, "eurod", 1)
        adl1 = pick(cs, "adl", 1)
        if eurod1 is not None and adl1 is not None:
            cs_note = (
                "La implementacion dinamica tipo Callaway-Sant'Anna confirma aumentos "
                f"en EURO-D en t=+1 ({fmt_num(eurod1['coef'])}) y en ADL "
                f"({fmt_num(adl1['coef'])}), aunque varios pretrends son mas exigentes."
            )

    styles = """
    :root { --ink:#192126; --muted:#61707a; --line:#d9e0e4; --soft:#f4f7f8; --accent:#0f6b63; }
    body { margin:0; font-family: Arial, Helvetica, sans-serif; color:var(--ink); background:#fff; line-height:1.55; }
    .page { max-width: 1120px; margin: 0 auto; padding: 42px 26px 70px; }
    header { border-bottom: 2px solid var(--ink); padding-bottom: 22px; margin-bottom: 30px; }
    h1 { font-size: 34px; line-height:1.12; margin:0 0 12px; letter-spacing:0; }
    h2 { font-size: 22px; margin: 34px 0 10px; border-bottom:1px solid var(--line); padding-bottom:6px; }
    h3 { font-size: 17px; margin: 24px 0 8px; }
    p { margin: 9px 0; }
    .subtitle { font-size: 18px; color:var(--muted); max-width: 900px; }
    .meta { display:flex; flex-wrap:wrap; gap:8px; margin-top:18px; }
    .pill { border:1px solid var(--line); background:var(--soft); padding:5px 9px; border-radius:6px; font-size:13px; color:#334047; }
    .abstract { background:var(--soft); border-left:5px solid var(--accent); padding:16px 18px; margin: 20px 0 28px; }
    .comment { border-left:4px solid #c28b10; background:#fff9ed; padding:12px 15px; margin:16px 0; }
    .decision { border-left:4px solid var(--accent); background:#eff8f6; padding:12px 15px; margin:16px 0; }
    table { border-collapse:collapse; width:100%; margin:14px 0 20px; font-size:14px; }
    th, td { border-bottom:1px solid var(--line); padding:8px 9px; text-align:left; vertical-align:top; }
    th { background:#edf2f3; font-weight:700; }
    .grid { display:grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap:18px; margin: 14px 0 24px; }
    figure { margin:0; border:1px solid var(--line); padding:10px; background:#fff; }
    img { max-width:100%; display:block; }
    figcaption { color:var(--muted); font-size:13px; margin-top:7px; }
    .small { color:var(--muted); font-size:13px; }
    ul { padding-left: 22px; }
    li { margin: 5px 0; }
    @media (max-width: 760px) { .page { padding:26px 14px 50px; } h1 { font-size:26px; } .grid { grid-template-columns: 1fr; } table { font-size:12px; } }
    """

    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Transicion a la viudedad: borrador de paper</title>
<style>{styles}</style>
</head>
<body>
<main class="page">
<header>
<h1>Transicion a la viudedad, salud y condiciones materiales en Europa</h1>
<p class="subtitle">Borrador estructurado de paper a partir de SHARE 2004-2022. Version de trabajo con resultados principales, mecanismos, heterogeneidad y decisiones narrativas.</p>
<div class="meta">
<span class="pill">Objeto causal: transicion a la viudedad</span>
<span class="pill">Metodo principal: Sun-Abraham</span>
<span class="pill">Robustez: stacked DiD y Callaway-Sant'Anna</span>
<span class="pill">Controles: FE individuo, FE ano, edad cuadratica</span>
</div>
</header>

<section class="abstract">
<h2>Resumen</h2>
<p>Este estudio estima los efectos dinamicos de la transicion a la viudedad sobre salud mental, calidad de vida, salud funcional y condiciones materiales de las personas mayores en Europa. Usamos SHARE, 2004-2022, y explotamos la variacion en el ano de fallecimiento de la pareja mediante event studies con tratamiento escalonado.</p>
<p>Los resultados apuntan a un shock inmediato en salud mental: EURO-D aumenta con fuerza en el ano de la transicion y permanece elevado al ano siguiente. La calidad de vida cae en el corto plazo, aunque su interpretacion exige cautela por diferencias previas en Sun-Abraham. La renta equivalente del hogar disminuye despues de la transicion, y las limitaciones funcionales aparecen de manera mas retardada. Los controles por renta y riqueza casi no alteran el efecto mental, lo que sugiere que el canal principal no es puramente economico.</p>
</section>

<section>
<h2>1. Pregunta y contribucion</h2>
<p>La viudedad es una de las transiciones mas intensas de la vejez. No es solo un cambio de estado civil: combina duelo, perdida de convivencia, posible desaparicion del principal cuidador informal, reorganizacion del hogar y cambios en los recursos economicos disponibles. En sociedades envejecidas, donde una parte creciente de los hogares mayores esta formada por parejas de edad avanzada, entender esta transicion es central para medir vulnerabilidad en salud, bienestar y condiciones materiales.</p>
<p>La literatura ha documentado efectos negativos de la perdida del conyuge sobre salud mental, bienestar y uso de cuidados. Siflinger (2017) subraya que la anticipacion y la carga de cuidado previa pueden contaminar la interpretacion de la viudedad como shock estrictamente exogeno. Peña-Longobardo, Rodriguez-Sanchez y Oliva-Moreno (2021) muestran para Europa que enviudar afecta bienestar, salud mental y uso de cuidados. Mas recientemente, Bassoli, Eibich y Zai (2025) usan SHARE 2004-2022 y encuentran efectos dinamicos importantes sobre depresion, con adaptacion parcial y heterogeneidad regional.</p>
<p>Este paper se situa en esa frontera, pero desplaza el foco desde un unico resultado mental hacia una interpretacion multidimensional de la transicion: salud mental, calidad de vida, renta equivalente y funcionalidad. La pregunta central es: <strong>que ocurre con la salud y las condiciones materiales cuando una persona mayor transita a la viudedad?</strong> El enfoque es dinamico: no comparamos viudos frente a no viudos en niveles, sino la evolucion alrededor del fallecimiento de la pareja.</p>
<p>La contribucion es triple. Primero, usamos un diseno de event study con adopcion escalonada y estimadores modernos que evitan los problemas de contaminacion de TWFE descritos por Sun y Abraham (2021). Segundo, contrastamos la especificacion principal con stacked DiD y una implementacion dinamica tipo Callaway y Sant'Anna (2021). Tercero, organizamos los mecanismos: si la renta y la riqueza no explican mecanicamente el deterioro mental, la interpretacion debe reconocer canales emocionales, sociales y funcionales ademas del canal economico.</p>
<div class="decision"><strong>Decision narrativa.</strong> El paper debe presentarse como un estudio de transicion, no como un estudio de estado civil. Esto permite discutir pretrends, anticipacion y adaptacion de forma natural.</div>
</section>

<section>
<h2>2. Datos y muestra</h2>
<p>La base combina olas de SHARE entre 2004 y 2022. La unidad de analisis es persona-ola. El tratamiento se define por el primer ano en que se observa el fallecimiento de la pareja y la entrada en viudedad.</p>
{html_table(["Concepto", "Valor"], desc_rs)}
<p class="small">Nota: las cifras proceden de los archivos descriptivos generados desde el panel analitico. Los outcomes principales se mantienen deliberadamente acotados para no sobrecargar el paper.</p>
</section>

<section>
<h2>3. Estrategia empirica</h2>
<p>La especificacion principal es un event study con tratamiento escalonado estimado mediante Sun y Abraham, usando el periodo t=-1 como referencia. La estimacion incluye efectos fijos individuales, efectos fijos de ano y control flexible por edad. La inferencia se agrupa a nivel individual.</p>
<p>La especificacion de robustez principal es stacked DiD, que compara cada cohorte de entrada a la viudedad con controles adecuados dentro de ventanas de evento. Como contraste adicional se reporta una implementacion dinamica tipo Callaway y Sant'Anna.</p>
<div class="comment"><strong>Comentario para el paper.</strong> No conviene incluir como controles principales variables que puedan ser afectadas por la viudedad, como renta contemporanea, riqueza contemporanea o limitaciones funcionales. Es mejor usarlas como mecanismos o heterogeneidad inicial.</div>
</section>

<section>
<h2>4. Resultados principales</h2>
<h3>4.1 Sun-Abraham</h3>
{html_table(["Outcome", "t=0", "EE", "t=+1", "EE", "p pretrend", "Lectura"], sa_rows)}
<div class="grid">
{figure("figure_widowhood_sun-abraham-iw-never-controls_eurod.svg", "EURO-D: evento principal Sun-Abraham")}
{figure("figure_widowhood_sun-abraham-iw-never-controls_log_equiv_household_income.svg", "Renta equivalente: evento principal Sun-Abraham")}
{figure("figure_widowhood_sun-abraham-iw-never-controls_adl.svg", "ADL: evento principal Sun-Abraham")}
{figure("figure_widowhood_sun-abraham-iw-never-controls_casp.svg", "CASP: evento principal Sun-Abraham")}
</div>
<p>La evidencia mas robusta es el aumento de sintomas depresivos medidos por EURO-D. El patron material aparece como una caida de renta equivalente, especialmente en los periodos posteriores. La funcionalidad no muestra un salto contemporaneo claro, pero ADL aumenta al ano siguiente, consistente con un proceso de deterioro o desorganizacion posterior.</p>

<h3>4.2 Robustez stacked DiD</h3>
{html_table(["Outcome", "t=0", "EE", "t=+1", "EE", "p pretrend"], stacked_rs)}
<div class="grid">
{figure("figure_widowhood_stacked_eurod.svg", "EURO-D: stacked DiD")}
{figure("figure_widowhood_stacked_log_equiv_household_income.svg", "Renta equivalente: stacked DiD")}
{figure("figure_widowhood_stacked_adl.svg", "ADL: stacked DiD")}
{figure("figure_widowhood_stacked_iadl.svg", "IADL: stacked DiD")}
</div>
<p>{esc(cs_note)}</p>
</section>

<section>
<h2>5. Mecanismos</h2>
<p>Una forma limpia de presentar mecanismos es comprobar si el efecto mental se reduce al controlar por renta, riqueza y funcionalidad. Esta prueba no debe convertirse en la especificacion principal, sino en evidencia descriptiva sobre canales.</p>
{html_table(["Outcome", "Especificacion", "t=0", "EE"], mech_rs)}
<p>El resultado es importante para la narrativa: el efecto en EURO-D permanece practicamente igual al anadir renta y riqueza. Por tanto, la perdida economica existe, pero no explica mecanicamente el shock de salud mental. Esto refuerza una interpretacion donde duelo, soledad, cuidado previo y reorganizacion social ocupan un lugar central.</p>
</section>

<section>
<h2>6. Heterogeneidad</h2>
<p>La heterogeneidad debe usarse de forma selectiva. Para el cuerpo principal propondria tres bloques, pero presentados de forma compacta: sexo, riqueza inicial y region. Pais y regimen familiar pueden ir al apendice para no fragmentar la narrativa.</p>
{html_table(["Outcome", "Grupo", "t=0", "EE", "p pretrend"], sex_rs)}
<h3>Heterogeneidad regional</h3>
<p>La region entra como extension sustantiva, no como resultado central separado. La forma mas limpia de mostrarla es una unica figura multipanel para EURO-D, con cuatro paneles regionales. Esto permite ver si el shock mental aparece en los distintos contextos europeos sin convertir la seccion en una bateria de tablas.</p>
{figure("figure_widowhood_region_panel_eurod.svg", "EURO-D por region europea: figura multipanel stacked DiD")}
<p class="small">Las figuras multipanel de renta equivalente, ADL y CASP quedan generadas para apendice o material suplementario.</p>
<h3>Heterogeneidad por riqueza inicial</h3>
<p>La riqueza inicial se define antes de la transicion, separando a las personas por debajo o por encima de la mediana de riqueza neta inicial dentro de su pais. Esta decision evita usar riqueza contemporanea como control post-tratamiento y permite interpretar el resultado como vulnerabilidad economica previa.</p>
{html_table(["Outcome", "Grupo", "t=0", "EE", "t=+1", "EE", "p pretrend"], wealth_rs)}
{figure("figure_widowhood_wealth_panel_eurod.svg", "EURO-D por riqueza inicial: stacked DiD")}
<p>La lectura preliminar es que el shock mental aparece tanto entre baja como entre alta riqueza inicial. Por tanto, la viudedad no parece ser solo un shock de pobreza. La riqueza debe usarse para matizar vulnerabilidad y capacidad de absorcion material, no para desplazar el resultado principal de salud mental.</p>
</section>

<section>
<h2>7. Lectura de robustez por outcome</h2>
<ul>
<li><strong>EURO-D:</strong> resultado principal mas fuerte. Magnitud grande, signo estable y robustez razonable en Sun-Abraham y stacked DiD.</li>
<li><strong>CASP:</strong> sustantivamente relevante, pero debe formularse con cautela por pretrends en Sun-Abraham. Puede mantenerse como bienestar/calidad de vida, no como claim causal central unico.</li>
<li><strong>Renta equivalente:</strong> resultado material preferido. Mejor que renta total del hogar porque ajusta por tamano del hogar tras la viudedad.</li>
<li><strong>ADL:</strong> outcome funcional mas defendible: pretrends limpios y efecto retardado.</li>
<li><strong>IADL:</strong> complementa ADL, aunque con diagnostico menos limpio. Mejor en apendice o como resultado secundario.</li>
</ul>
</section>

<section>
<h2>8. Estructura propuesta del paper</h2>
<ol>
<li><strong>Introduccion:</strong> transicion a la viudedad como shock multidimensional en edades avanzadas.</li>
<li><strong>Contexto y literatura:</strong> bereavement, salud mental, recursos del hogar, redes familiares europeas.</li>
<li><strong>Datos:</strong> SHARE, definicion de transicion, outcomes y muestra analitica.</li>
<li><strong>Metodo:</strong> Sun-Abraham principal; stacked DiD y Callaway-Sant'Anna como robustez.</li>
<li><strong>Resultados:</strong> salud mental, bienestar, renta equivalente y funcionalidad.</li>
<li><strong>Mecanismos y heterogeneidad:</strong> renta/riqueza como canales; sexo y riqueza inicial como heterogeneidad preferente.</li>
<li><strong>Discusion:</strong> adaptacion, anticipacion, limitaciones y relevancia para politicas de envejecimiento.</li>
</ol>
</section>

<section>
<h2>9. Pendientes antes de una version Q1</h2>
<ul>
<li>Decidir si CASP va en el cuerpo principal o como resultado secundario por los pretrends.</li>
<li>Anadir efectos fijos pais-ano como especificacion de robustez para el estimador principal si el coste computacional lo permite.</li>
<li>Consolidar una tabla final unica con Sun-Abraham, stacked DiD y Callaway-Sant'Anna.</li>
<li>Mantener region como una figura multipanel, no como una bateria de tablas por outcome.</li>
</ul>
</section>

<section>
<h2>Referencias clave</h2>
<ul>
<li><a href="https://ideas.repec.org/p/iza/izadps/dp18027.html">Bassoli, Eibich y Zai (2025)</a>, <em>The Mental Health Consequences of Spousal Bereavement</em>, IZA Discussion Paper 18027.</li>
<li><a href="https://ideas.repec.org/a/eee/ehbiol/v43y2021ics1570677x21000733.html">Peña-Longobardo, Rodriguez-Sanchez y Oliva-Moreno (2021)</a>, <em>The impact of widowhood on wellbeing, health, and care use: A longitudinal analysis across Europe</em>, Economics & Human Biology.</li>
<li><a href="https://pubmed.ncbi.nlm.nih.gov/27747997/">Siflinger (2017)</a>, <em>The Effect of Widowhood on Mental Health: An Analysis of Anticipation Patterns Surrounding the Death of a Spouse</em>, Health Economics.</li>
<li><a href="https://ideas.repec.org/a/eee/econom/v225y2021i2p175-199.html">Sun y Abraham (2021)</a>, <em>Estimating dynamic treatment effects in event studies with heterogeneous treatment effects</em>, Journal of Econometrics.</li>
<li><a href="https://ideas.repec.org/a/eee/econom/v225y2021i2p200-230.html">Callaway y Sant'Anna (2021)</a>, <em>Difference-in-Differences with multiple time periods</em>, Journal of Econometrics.</li>
</ul>
</section>

<p class="small">Archivos fuente: resultados CSV en <code>viudedad DiD</code>; figuras en <code>docs/figures</code>. Este HTML es un avance de redaccion, no una version final de envio.</p>
</main>
</body>
</html>"""


def main() -> None:
    sa = read_csv("widowhood_sun_abraham_results.csv")
    stacked = read_csv("widowhood_stacked_did_results.csv")
    cs = read_csv("widowhood_callaway_santanna_simple_results.csv")
    mech = read_csv("widowhood_q1_mechanism_results.csv")
    sample = read_csv("widowhood_descriptive_sample_overview.csv")
    desc = read_csv("widowhood_descriptive_outcome_descriptives.csv")
    sex = read_csv("widowhood_stacked_did_by_sex_results.csv")
    wealth = read_csv("widowhood_stacked_wealth_heterogeneity.csv")

    DOCS.mkdir(exist_ok=True)
    MD_OUT.write_text(make_md(sa, stacked, sample, desc), encoding="utf-8")
    HTML_OUT.write_text(make_html(sa, stacked, cs, mech, sample, desc, sex, wealth), encoding="utf-8")
    print(f"Wrote {HTML_OUT}")
    print(f"Wrote {MD_OUT}")


if __name__ == "__main__":
    main()
