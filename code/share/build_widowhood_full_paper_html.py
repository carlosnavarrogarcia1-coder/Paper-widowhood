from __future__ import annotations

import html
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "viudedad DiD"
SALIDAS = OUT / "salidas_paper"
TABLES = SALIDAS / "tables"
HTML_DIR = SALIDAS / "html"

HTML_OUT = HTML_DIR / "widowhood_paper_completo_es.html"

LABELS = {
    "eurod": "EURO-D",
    "casp": "CASP-12",
    "log_equiv_household_income": "Log renta equivalente",
    "adl": "Limitaciones ADL",
    "iadl": "Limitaciones IADL",
}

PRIMARY = ["eurod", "log_equiv_household_income", "adl", "casp"]


def read_table(name: str) -> pd.DataFrame:
    path = TABLES / name
    if path.exists():
        return pd.read_csv(path)
    path = OUT / name
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def esc(x: object) -> str:
    return html.escape(str(x), quote=True)


def fmt(x: object, digits: int = 3) -> str:
    if pd.isna(x):
        return ""
    try:
        return f"{float(x):.{digits}f}"
    except Exception:
        return str(x)


def fmt_int(x: object) -> str:
    if pd.isna(x):
        return ""
    try:
        return f"{int(round(float(x))):,}".replace(",", ".")
    except Exception:
        return str(x)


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


def pval(p: object) -> str:
    if pd.isna(p):
        return ""
    p = float(p)
    if p < 0.001:
        return "<0,001"
    return f"{p:.3f}".replace(".", ",")


def html_table(headers: list[str], rows: list[list[object]], klass: str = "") -> str:
    cls = f' class="{klass}"' if klass else ""
    head = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = []
    for row in rows:
        body.append("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>")
    return f"<table{cls}><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def figure(filename: str, caption: str, wide: bool = False) -> str:
    klass = " wide" if wide else ""
    return (
        f'<figure class="{klass}"><img src="../figures/{esc(filename)}" alt="{esc(caption)}">'
        f"<figcaption>{esc(caption)}</figcaption></figure>"
    )


def sample_rows(sample: pd.DataFrame, desc: pd.DataFrame) -> list[list[str]]:
    rows = []
    labels = {
        "unique_persons": "Personas",
        "panel_rows": "Persona-olas",
        "ever_widowed_persons": "Transiciones observadas a viudedad",
        "countries": "Paises",
        "waves": "Olas SHARE",
        "min_survey_year": "Primer ano",
        "max_survey_year": "Ultimo ano",
    }
    for key, label in labels.items():
        x = sample[sample["metric"].eq(key)] if not sample.empty else pd.DataFrame()
        if not x.empty:
            rows.append([label, fmt_int(x.iloc[0]["value"])])
    if not desc.empty:
        for outcome in PRIMARY:
            x = desc[desc["outcome"].eq(outcome)]
            if not x.empty:
                r = x.iloc[0]
                rows.append([f"{LABELS[outcome]}: media (DE)", f"{fmt(r['mean'])} ({fmt(r['sd'])})"])
    return rows


def wide_rows(wide: pd.DataFrame) -> list[list[str]]:
    rows = []
    for outcome in PRIMARY + ["iadl"]:
        x = wide[wide["outcome"].eq(outcome)].copy()
        if x.empty:
            continue
        row = [LABELS[outcome]]
        for event in [-1, 0, 1, 2, 3, 5]:
            r = x[x["event_time"].eq(event)]
            if r.empty:
                row.append("")
                continue
            rr = r.iloc[0]
            row.append(f"{fmt(rr['coef'])}{sig(rr['t_stat'])}")
        row.append(pval(x.iloc[0]["pretrend_p"]))
        row.append(fmt_int(x.iloc[0]["n_persons"]))
        rows.append(row)
    return rows


def sa_main_rows(sa: pd.DataFrame) -> list[list[str]]:
    rows = []
    if sa.empty:
        return rows
    for outcome in PRIMARY + ["iadl"]:
        x = sa[sa["outcome"].eq(outcome)].copy()
        if x.empty:
            continue
        row = [LABELS[outcome]]
        for event in [-3, -2, -1, 0, 1, 2, 3]:
            if event == -1:
                row.append("0.000 ref.")
                continue
            r = x[x["event_time"].eq(event)]
            if r.empty:
                row.append("")
                continue
            rr = r.iloc[0]
            row.append(f"{fmt(rr['coef'])}{sig(rr['t_stat'])}")
        row.append(pval(x.iloc[0]["pretrend_p"]))
        row.append(fmt_int(x.iloc[0]["n_persons"]))
        rows.append(row)
    return rows


def wealth_rows(wealth: pd.DataFrame) -> list[list[str]]:
    if wealth.empty:
        return []
    group_labels = {
        "low_initial_wealth": "Baja riqueza inicial",
        "high_initial_wealth": "Alta riqueza inicial",
    }
    rows = []
    for outcome in ["eurod", "log_equiv_household_income", "adl", "casp"]:
        for group in ["low_initial_wealth", "high_initial_wealth"]:
            x0 = wealth[
                wealth["outcome"].eq(outcome)
                & wealth["group_value"].eq(group)
                & wealth["event_time"].eq(0)
            ]
            x1 = wealth[
                wealth["outcome"].eq(outcome)
                & wealth["group_value"].eq(group)
                & wealth["event_time"].eq(1)
            ]
            if x0.empty:
                continue
            r0 = x0.iloc[0]
            r1 = x1.iloc[0] if not x1.empty else None
            rows.append(
                [
                    LABELS[outcome],
                    group_labels[group],
                    f"{fmt(r0['coef'])}{sig(r0['t_stat'])}",
                    f"{fmt(r1['coef'])}{sig(r1['t_stat'])}" if r1 is not None else "",
                    pval(r0["pretrend_p"]),
                ]
            )
    return rows


def sex_rows(sex: pd.DataFrame) -> list[list[str]]:
    if sex.empty:
        return []
    rows = []
    for outcome in ["eurod", "log_equiv_household_income", "adl", "casp"]:
        for group in ["female", "male"]:
            x0 = sex[
                sex["outcome"].eq(outcome)
                & sex["sex"].eq(group)
                & sex["event_time"].eq(0)
            ]
            x1 = sex[
                sex["outcome"].eq(outcome)
                & sex["sex"].eq(group)
                & sex["event_time"].eq(1)
            ]
            if x0.empty:
                continue
            r0 = x0.iloc[0]
            r1 = x1.iloc[0] if not x1.empty else None
            rows.append(
                [
                    LABELS[outcome],
                    "Mujeres" if group == "female" else "Hombres",
                    f"{fmt(r0['coef'])}{sig(r0['t_stat'])}",
                    f"{fmt(r1['coef'])}{sig(r1['t_stat'])}" if r1 is not None else "",
                    pval(r0["pretrend_p"]),
                ]
            )
    return rows


def robustness_rows(sa: pd.DataFrame, stacked: pd.DataFrame, cs: pd.DataFrame) -> list[list[str]]:
    rows = []
    for outcome in PRIMARY:
        vals = []
        for df in [sa, stacked, cs]:
            if df.empty:
                vals.append("")
                continue
            event_col = "event_time" if "event_time" in df.columns else "event_bin"
            # CS output has no event 0 in the current simple implementation; use +1.
            target_event = 0 if not (df is cs) else 1
            x = df[df["outcome"].eq(outcome) & df[event_col].eq(target_event)]
            if x.empty:
                vals.append("")
                continue
            r = x.iloc[0]
            vals.append(f"{fmt(r['coef'])}{sig(r['t_stat'])}")
        rows.append([LABELS[outcome]] + vals)
    return rows


def robustness_test_rows(wide: pd.DataFrame, sa: pd.DataFrame, stacked: pd.DataFrame, cs: pd.DataFrame) -> list[list[str]]:
    rows = []
    for outcome in ["eurod", "log_equiv_household_income", "adl", "casp"]:
        w0 = wide[wide["outcome"].eq(outcome) & wide["event_time"].eq(0)]
        w1 = wide[wide["outcome"].eq(outcome) & wide["event_time"].eq(1)]
        wp = wide[wide["outcome"].eq(outcome)]
        s0 = sa[sa["outcome"].eq(outcome) & sa["event_time"].eq(0)] if not sa.empty else pd.DataFrame()
        st0 = stacked[stacked["outcome"].eq(outcome) & stacked["event_time"].eq(0)] if not stacked.empty else pd.DataFrame()
        cs1 = cs[cs["outcome"].eq(outcome) & cs["event_time"].eq(1)] if not cs.empty else pd.DataFrame()

        s0_main = sa[sa["outcome"].eq(outcome) & sa["event_time"].eq(0)] if not sa.empty else pd.DataFrame()
        s1_main = sa[sa["outcome"].eq(outcome) & sa["event_time"].eq(1)] if not sa.empty else pd.DataFrame()
        main = ""
        if not s0_main.empty and not s1_main.empty:
            main = f"SA t=0 {fmt(s0_main.iloc[0]['coef'])}{sig(s0_main.iloc[0]['t_stat'])}; t=+1 {fmt(s1_main.iloc[0]['coef'])}{sig(s1_main.iloc[0]['t_stat'])}"
        alt = []
        if not w0.empty and not w1.empty:
            alt.append(f"stacked amplio t=0 {fmt(w0.iloc[0]['coef'])}{sig(w0.iloc[0]['t_stat'])}; t=+1 {fmt(w1.iloc[0]['coef'])}{sig(w1.iloc[0]['t_stat'])}")
        if not st0.empty:
            alt.append(f"stacked corto t=0 {fmt(st0.iloc[0]['coef'])}{sig(st0.iloc[0]['t_stat'])}")
        if not cs1.empty:
            alt.append(f"CS t=+1 {fmt(cs1.iloc[0]['coef'])}{sig(cs1.iloc[0]['t_stat'])}")
        sp = sa[sa["outcome"].eq(outcome)] if not sa.empty else pd.DataFrame()
        pre = pval(sp.iloc[0]["pretrend_p"]) if not sp.empty else ""
        if outcome == "eurod":
            verdict = "Muy robusto: signo, magnitud y adaptacion son coherentes."
        elif outcome == "log_equiv_household_income":
            verdict = "Robustez media: efecto material claro, pero pretrends sensibles."
        elif outcome == "adl":
            verdict = "Robustez moderada: ADL es mas debil en ventana amplia; IADL apoya deterioro funcional."
        else:
            verdict = "Complementario: patron de bienestar, no claim causal central."
        rows.append([LABELS[outcome], main, "; ".join(alt), pre, verdict])
    return rows


def css() -> str:
    return """
    :root{--ink:#172026;--muted:#5d6b73;--line:#d7e0e3;--soft:#f4f7f8;--accent:#0f6b63;--warn:#9a6a00}
    body{margin:0;font-family:Arial,Helvetica,sans-serif;color:var(--ink);background:white;line-height:1.55}
    .page{max-width:1160px;margin:0 auto;padding:42px 28px 76px}
    header{border-bottom:2px solid var(--ink);padding-bottom:22px;margin-bottom:26px}
    h1{font-size:34px;line-height:1.12;margin:0 0 12px;letter-spacing:0}
    h2{font-size:22px;margin:34px 0 10px;border-bottom:1px solid var(--line);padding-bottom:7px}
    h3{font-size:17px;margin:24px 0 8px}
    p{margin:9px 0}.subtitle{font-size:18px;color:var(--muted);max-width:920px}
    .meta{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}.pill{border:1px solid var(--line);background:var(--soft);padding:5px 9px;border-radius:6px;font-size:13px;color:#334047}
    .box{background:var(--soft);border-left:5px solid var(--accent);padding:14px 16px;margin:16px 0}.warn{background:#fff9ed;border-left-color:var(--warn)}
    table{border-collapse:collapse;width:100%;margin:13px 0 20px;font-size:13px}th,td{border-bottom:1px solid var(--line);padding:8px 9px;text-align:left;vertical-align:top}th{background:#edf2f3;font-weight:700}
    .grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin:14px 0 24px}.grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
    figure{margin:0;border:1px solid var(--line);padding:10px;background:white}.wide{grid-column:1/-1}img{max-width:100%;display:block}figcaption{font-size:13px;color:var(--muted);margin-top:7px}
    ul,ol{padding-left:22px}li{margin:5px 0}.small{font-size:13px;color:var(--muted)}
    a{color:#0b5c87;text-decoration:none}a:hover{text-decoration:underline}
    @media(max-width:780px){.page{padding:26px 14px 50px}h1{font-size:27px}.grid,.grid3{grid-template-columns:1fr}table{font-size:12px}}
    """


def render() -> str:
    sample = read_table("widowhood_descriptive_sample_overview.csv")
    desc = read_table("widowhood_descriptive_outcome_descriptives.csv")
    wide = read_table("widowhood_stacked_did_ref_m2_wide_results.csv")
    wealth = read_table("widowhood_stacked_wealth_heterogeneity.csv")
    sex = read_table("widowhood_stacked_did_by_sex_results.csv")
    sa = read_table("widowhood_sun_abraham_results.csv")
    stacked = read_table("widowhood_stacked_did_results.csv")
    cs = read_table("widowhood_callaway_santanna_simple_results.csv")

    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Transicion a la viudedad, salud y condiciones materiales</title><style>{css()}</style></head>
<body><main class="page">
<header>
<h1>Transicion a la viudedad, salud y condiciones materiales en Europa</h1>
<p class="subtitle">Avance de paper con estructura, introduccion, resultados principales, mecanismos, heterogeneidad y robustez. SHARE 2004-2022.</p>
<div class="meta">
<span class="pill">Objeto: transicion a la viudedad</span>
<span class="pill">Modelo principal: Sun-Abraham</span>
<span class="pill">Principal: ventana -3 a +3</span>
<span class="pill">Robustez: stacked DiD y Callaway-Sant'Anna</span>
</div>
</header>

<section class="box">
<h2>Resumen Ejecutivo</h2>
<p>El paper estudia como cambia la salud mental, la calidad de vida, la situacion funcional y las condiciones materiales cuando una persona mayor transita a la viudedad. El resultado central es un deterioro claro de salud mental en el ano de la muerte de la pareja y el ano posterior. La renta equivalente cae en torno a la transicion y los resultados funcionales apuntan a deterioros mas retardados.</p>
<p>La especificacion principal es <strong>Sun-Abraham</strong>, porque es el estimador que queremos defender para un tratamiento escalonado con efectos dinamicos heterogeneos. El stacked DiD con ventana de cinco anos y referencia t=-2 se mantiene como robustez y como salida comparable al paper de referencia.</p>
</section>

<section>
<h2>1. Introduccion</h2>
<p>La viudedad es una de las transiciones mas intensas y frecuentes de la vejez. No representa solamente un cambio de estado civil: concentra duelo, perdida de convivencia, posible desaparicion del cuidador informal principal, reorganizacion del hogar y cambios en los recursos economicos disponibles. En sociedades europeas envejecidas, donde una parte creciente de la poblacion alcanza edades avanzadas viviendo en pareja, entender las consecuencias de esta transicion es central para medir vulnerabilidad en salud y bienestar.</p>
<p>La literatura muestra que la perdida del conyuge afecta negativamente la salud mental y el bienestar de las personas mayores. Siflinger (2017) enfatiza que la anticipacion de la muerte y los cuidados previos pueden generar cambios en salud mental antes del fallecimiento. Peña-Longobardo, Rodriguez-Sanchez y Oliva-Moreno (2021) documentan para Europa efectos sobre bienestar, salud y uso de cuidados. Mas recientemente, Bassoli, Eibich y Zai (2025) analizan SHARE 2004-2022 y muestran efectos dinamicos relevantes de la perdida del conyuge sobre depresion, con adaptacion parcial y heterogeneidad regional.</p>
<p>Este estudio se apoya en esa literatura, pero amplia el foco. En lugar de estudiar solo depresion, analiza una transicion multidimensional: salud mental, calidad de vida, renta equivalente y funcionalidad. La pregunta empirica es: <strong>que ocurre con la salud y las condiciones materiales cuando una persona mayor transita a la viudedad?</strong></p>
<p>La contribucion es triple. Primero, el paper adopta una estrategia dinamica de event study alrededor del ano de fallecimiento de la pareja, lo que permite distinguir anticipacion, impacto inmediato y adaptacion. Segundo, usa Sun-Abraham como especificacion principal y contrasta los resultados con stacked DiD y Callaway-Sant'Anna. Tercero, organiza mecanismos y heterogeneidad sin sobrecargar el argumento: renta equivalente y riqueza inicial permiten evaluar vulnerabilidad material, mientras sexo y region muestran si el shock mental es generalizable o concentrado en grupos concretos.</p>
</section>

<section>
<h2>2. Estructura Pensada del Paper</h2>
<ol>
<li><strong>Introduccion:</strong> viudedad como shock multidimensional de vejez; contribucion frente a literatura de salud mental.</li>
<li><strong>Literatura:</strong> bereavement, anticipacion, salud mental, consecuencias economicas y redes familiares europeas.</li>
<li><strong>Datos:</strong> SHARE 2004-2022; definicion de transicion; muestra y outcomes.</li>
<li><strong>Estrategia empirica:</strong> event study; Sun-Abraham principal; stacked DiD y Callaway-Sant'Anna como robustez.</li>
<li><strong>Resultados principales:</strong> EURO-D, renta equivalente, ADL; CASP como bienestar complementario.</li>
<li><strong>Mecanismos:</strong> renta/riqueza no explican mecanicamente el shock mental; funcionalidad como deterioro posterior.</li>
<li><strong>Heterogeneidad:</strong> sexo, region y riqueza inicial, presentadas de forma compacta.</li>
<li><strong>Robustez y discusion:</strong> pretrends, ventanas, estimadores alternativos, limitaciones.</li>
</ol>
</section>

<section>
<h2>3. Que Presentar y Que Dejar en Apendice</h2>
{html_table(["Bloque", "Cuerpo principal", "Apendice / suplemento"], [
["Outcomes", "EURO-D, renta equivalente, ADL; CASP con cautela", "IADL, salud autopercibida, renta total, dificultad material, cuidados formales"],
["Metodo", "Sun-Abraham como especificacion principal", "Stacked DiD ventana -5,+5 con referencia t=-2; Callaway-Sant'Anna; TWFE si se incluye"],
["Heterogeneidad", "Sexo, region en figura multipanel, riqueza inicial", "Pais, family ties detallado, edad x sexo si se necesita"],
["Figuras", "EURO-D, renta equivalente, ADL, region EURO-D, riqueza EURO-D", "Resto de outcomes por region/riqueza"],
])}
<div class="box warn"><strong>Decision editorial.</strong> El paper no debe venderse como una bateria de outcomes. El claim principal es salud mental; renta y funcionalidad explican la naturaleza multidimensional del shock.</div>
</section>

<section>
<h2>4. Datos y Muestra</h2>
<p>La base combina olas de SHARE entre 2004 y 2022. La unidad de analisis es persona-ola. La transicion a la viudedad se define a partir del primer ano observado de fallecimiento de la pareja. La muestra conserva la estructura longitudinal para estimar cambios dentro de persona alrededor del evento.</p>
{html_table(["Concepto", "Valor"], sample_rows(sample, desc))}
</section>

<section>
<h2>5. Estrategia Empirica</h2>
<p>La especificacion principal es Sun-Abraham interaction-weighted con controles nunca tratados. Esta eleccion evita que los efectos dinamicos se contaminen por comparaciones inadecuadas entre cohortes tratadas en distintos momentos, un problema conocido de los TWFE con tratamiento escalonado.</p>
<p>La especificacion principal usa la ventana -3 a +3 y toma t=-1 como periodo de referencia normalizado a cero. La linea vertical de las figuras marca t=0, el ano de transicion a la viudedad. Como robustez y comparabilidad con el paper de referencia, tambien reportamos stacked DiD con ventana -5 a +5 y referencia t=-2, lo que permite estimar explicitamente t=-1.</p>
</section>

<section>
<h2>6. Resultados Principales</h2>
<h3>6.1 Tabla Sintetica: Sun-Abraham</h3>
{html_table(["Outcome", "t=-3", "t=-2", "t=-1", "t=0", "t=+1", "t=+2", "t=+3", "p pretrend", "Personas"], sa_main_rows(sa))}
<p>EURO-D aumenta con fuerza en t=0 y t=+1, consistente con un shock mental agudo alrededor de la transicion a la viudedad. La renta equivalente cae despues de la transicion. ADL muestra un efecto mas retardado y CASP captura una caida de calidad de vida, aunque debe interpretarse con cautela por los diagnosticos de pretrend.</p>
<div class="grid">
{figure("figure_widowhood_sun-abraham-iw-never-controls_eurod.svg", "EURO-D: Sun-Abraham")}
{figure("figure_widowhood_sun-abraham-iw-never-controls_log_equiv_household_income.svg", "Renta equivalente: Sun-Abraham")}
{figure("figure_widowhood_sun-abraham-iw-never-controls_adl.svg", "ADL: Sun-Abraham")}
{figure("figure_widowhood_sun-abraham-iw-never-controls_casp.svg", "CASP: Sun-Abraham")}
</div>
</section>

<section>
<h2>7. Mecanismos e Interpretacion</h2>
<p>La evidencia sugiere tres piezas. Primero, la viudedad produce un shock mental intenso y rapido. Segundo, hay una dimension material: la renta equivalente cae alrededor de la transicion. Tercero, el deterioro funcional parece mas retardado y menos inmediato que el deterioro mental.</p>
<p>Los ejercicios previos con controles de renta y riqueza muestran que el coeficiente de EURO-D cambia muy poco al anadir renta, riqueza y funcionalidad. Por tanto, el deterioro mental no puede interpretarse como una consecuencia puramente economica. La historia mas defendible combina duelo, perdida de convivencia, soledad, reorganizacion del hogar y vulnerabilidad material.</p>
</section>

<section>
<h2>8. Heterogeneidad</h2>
<h3>8.1 Sexo</h3>
<p>La heterogeneidad por sexo se presenta de forma compacta. Los resultados no sugieren que el shock mental sea exclusivo de hombres o mujeres: EURO-D aumenta en ambos grupos. La diferencia mas relevante es de precision y dinamica, no de signo.</p>
{html_table(["Outcome", "Grupo", "t=0", "t=+1", "p pretrend"], sex_rows(sex))}
<div class="grid">
{figure("figure_widowhood_stacked_eurod_female.svg", "EURO-D: mujeres")}
{figure("figure_widowhood_stacked_eurod_male.svg", "EURO-D: hombres")}
</div>
<h3>8.1 Region</h3>
<p>La heterogeneidad regional se presenta como una figura multipanel para EURO-D. Es suficiente para mostrar que la dimension institucional y cultural importa sin convertir el paper en una comparacion exhaustiva de regiones.</p>
{figure("figure_widowhood_region_panel_eurod.svg", "EURO-D por region europea", True)}
<h3>8.3 Riqueza Inicial</h3>
<p>La riqueza se define antes de la transicion, dividiendo a las personas por debajo o por encima de la mediana de riqueza neta inicial dentro de pais. Esta es una heterogeneidad pretratamiento, no un control potencialmente afectado por la viudedad.</p>
{html_table(["Outcome", "Grupo", "t=0", "t=+1", "p pretrend"], wealth_rows(wealth))}
{figure("figure_widowhood_wealth_panel_eurod.svg", "EURO-D por riqueza inicial", True)}
<p>La lectura es clara: el shock mental aparece tanto entre baja como entre alta riqueza inicial. Esto es sustantivamente importante porque indica que la viudedad no es solo un shock de pobreza. La riqueza ayuda a matizar vulnerabilidad material y capacidad de absorcion, pero no desplaza el mecanismo emocional/social.</p>
</section>

<section>
<h2>9. Robustez</h2>
<h3>9.1 Tests de Robustez</h3>
{html_table(["Outcome", "Modelo principal Sun-Abraham", "Estimadores alternativos", "p pretrend SA", "Veredicto"], robustness_test_rows(wide, sa, stacked, cs))}
<h3>9.2 Comparacion de Estimadores</h3>
{html_table(["Outcome", "Sun-Abraham t=0", "Stacked corto t=0", "Callaway-Sant'Anna t=+1"], robustness_rows(sa, stacked, cs))}
<h3>9.3 Robustez comparable al paper de referencia: stacked DiD, t=-2</h3>
{html_table(["Outcome", "t=-1", "t=0", "t=+1", "t=+2", "t=+3", "t=+5", "p pretrend", "Personas"], wide_rows(wide))}
<div class="grid">
{figure("figure_widowhood_stacked_ref_m2_wide_eurod.svg", "EURO-D: stacked DiD ventana -5,+5, referencia t=-2")}
{figure("figure_widowhood_stacked_ref_m2_wide_log_equiv_household_income.svg", "Renta equivalente: stacked DiD ventana -5,+5, referencia t=-2")}
</div>
<p>La robustez es mas fuerte para EURO-D. Renta equivalente y funcionalidad apoyan la historia multidimensional, aunque requieren una presentacion prudente por sensibilidad a ventana, referencia y pretrends. CASP debe tratarse como bienestar complementario, no como unico resultado central.</p>
<div class="box warn"><strong>Robustez pendiente opcional.</strong> Si queremos cerrar completamente la simetria con el paper de referencia, el siguiente test seria reestimar heterogeneidad por sexo tambien con ventana -5,+5 y referencia t=-2. No es imprescindible para el cuerpo principal si presentamos sexo como heterogeneidad secundaria.</div>
</section>

<section>
<h2>10. Lectura Final para Version Q1</h2>
<ul>
<li><strong>Claim principal:</strong> la transicion a la viudedad deteriora de forma clara la salud mental de las personas mayores.</li>
<li><strong>Claim secundario:</strong> el shock no es puramente emocional ni puramente economico; afecta tambien renta equivalente y funcionalidad.</li>
<li><strong>Claim de heterogeneidad:</strong> el shock mental no se limita a personas con baja riqueza; la region y los recursos iniciales modulan la trayectoria, pero no eliminan el efecto.</li>
<li><strong>Riesgo a gestionar:</strong> no sobrecargar el paper con demasiados outcomes. IADL, salud autopercibida y family ties detallado deben ir al apendice.</li>
</ul>
</section>

<section>
<h2>Referencias Clave</h2>
<ul>
<li><a href="https://ideas.repec.org/p/iza/izadps/dp18027.html">Bassoli, Eibich y Zai (2025)</a>, <em>The Mental Health Consequences of Spousal Bereavement</em>, IZA Discussion Paper 18027.</li>
<li><a href="https://ideas.repec.org/a/eee/ehbiol/v43y2021ics1570677x21000733.html">Peña-Longobardo, Rodriguez-Sanchez y Oliva-Moreno (2021)</a>, <em>The impact of widowhood on wellbeing, health, and care use: A longitudinal analysis across Europe</em>, Economics & Human Biology.</li>
<li><a href="https://pubmed.ncbi.nlm.nih.gov/27747997/">Siflinger (2017)</a>, <em>The Effect of Widowhood on Mental Health</em>, Health Economics.</li>
<li><a href="https://ideas.repec.org/a/eee/econom/v225y2021i2p175-199.html">Sun y Abraham (2021)</a>, <em>Estimating dynamic treatment effects in event studies with heterogeneous treatment effects</em>, Journal of Econometrics.</li>
<li><a href="https://ideas.repec.org/a/eee/econom/v225y2021i2p200-230.html">Callaway y Sant'Anna (2021)</a>, <em>Difference-in-Differences with multiple time periods</em>, Journal of Econometrics.</li>
</ul>
</section>

<p class="small">Archivo generado automaticamente desde las salidas en <code>viudedad DiD/salidas_paper</code>. Convencion grafica: linea vertical en t=0. En Sun-Abraham, t=-1 es la referencia; en la robustez stacked amplia, t=-2 es la referencia para comparabilidad con el paper de referencia.</p>
</main></body></html>"""


def main() -> None:
    HTML_DIR.mkdir(parents=True, exist_ok=True)
    HTML_OUT.write_text(render(), encoding="utf-8")
    print(f"Wrote {HTML_OUT}")


if __name__ == "__main__":
    main()
