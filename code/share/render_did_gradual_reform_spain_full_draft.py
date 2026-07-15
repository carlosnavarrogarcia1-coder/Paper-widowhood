from __future__ import annotations

import html
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
DOCS = PROJECT_ROOT / "docs"
FIGS = DOCS / "figures"
TARGET = DOCS / "did_gradual_reform_spain_full_draft.html"


def esc(text: object) -> str:
    return html.escape("" if text is None else str(text))


def table_html(df: pd.DataFrame, decimals: int = 3) -> str:
    cols = list(df.columns)
    head = "".join(f"<th>{esc(c)}</th>" for c in cols)
    rows = []
    for _, row in df.iterrows():
        cells = []
        for c in cols:
            v = row[c]
            if isinstance(v, float):
                cells.append(f"<td>{v:.{decimals}f}</td>")
            else:
                cells.append(f"<td>{esc(v)}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")
    return "<table><thead><tr>" + head + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table>"


def fig(path: str, caption: str) -> str:
    return f"""
    <figure class="figure">
      <img src="{esc(path)}" alt="{esc(caption)}">
      <figcaption>{esc(caption)}</figcaption>
    </figure>
    """


def main() -> None:
    pooled = pd.read_csv(OUT / "did_gradual_reform_health_pooled.csv")
    exposure = pd.read_csv(OUT / "did_gradual_reform_exposure_bins_spain.csv")
    first_stage = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_results.csv")
    eurod_base = pd.read_csv(OUT / "eligibility_month_event_study_results.csv")
    eurod_adj = pd.read_csv(OUT / "eligibility_month_event_study_results_adjusted.csv")
    placebo = pd.read_csv(OUT / "spain_placebo_thresholds.csv")
    pretrend = pd.read_csv(OUT / "spain_pretrend_tests.csv")
    balance = pd.read_csv(OUT / "spain_exposure_balance.csv")
    sex_het = pd.read_csv(OUT / "spain_exposure_by_sex.csv")

    spain_first = first_stage[first_stage["country"].eq("Spain")].copy()
    spain_first = spain_first[["outcome", "n", "coef", "se_cluster_person", "t_stat"]].rename(
        columns={"se_cluster_person": "se"}
    )

    pooled_main = pooled[pooled["spec"].eq("age_month_fe")][["outcome", "coef", "se", "n"]].copy()

    spain_dose = exposure[exposure["control_spec"].eq("age_month_fe")][["outcome", "delay_bin", "coef", "se"]].copy()
    spain_dose = spain_dose[spain_dose["outcome"].isin(["retired", "eurod", "adl", "iadl", "casp", "loneliness"])]

    eurod_base = eurod_base[eurod_base["country"].eq("Spain") & eurod_base["outcome"].eq("eurod")][
        ["event_bin", "coef", "se_cluster_person", "t_stat", "n"]
    ].rename(columns={"se_cluster_person": "se"})
    eurod_adj = eurod_adj[eurod_adj["outcome"].eq("eurod")][["event_bin", "coef", "se", "t_stat", "n"]]

    balance = balance[[
        "var",
        "never_exposed_mean",
        "ever_exposed_mean",
        "diff",
        "std_diff",
        "n",
    ]].copy()
    placebo_focus = placebo[
        placebo["control_spec"].eq("age_month_fe") & placebo["outcome"].isin(["retired", "eurod", "adl"])
    ][["placebo", "outcome", "n", "coef", "se", "t"]].copy()
    pretrend_focus = pretrend[
        pretrend["control_spec"].isin(["age_floor_fe", "age_month_fe"]) & pretrend["outcome"].isin(["retired", "eurod", "adl"])
    ][["variant", "control_spec", "outcome", "n", "pretrend_wald", "pretrend_p"]].copy()
    sex_het = sex_het[sex_het["outcome"].isin(["retired", "eurod", "adl", "iadl", "sphus", "casp", "loneliness"])][
        ["group", "outcome", "n", "coef", "se", "t"]
    ].copy()

    first_stage_note = """
    <div class="callout">
      <p><strong>Aclaración de estimandos.</strong> El primer stage <code>eligibility → retired</code> no es el mismo objeto que la especificación de exposición continua <code>reform_delay_years</code>. El primero valida que la edad legal mueva el retiro; el segundo estima el efecto medio de una mayor exposición al retraso legal. No deben compararse sus signos como si fueran la misma regresión.</p>
    </div>
    """

    identification_block = """
    <ul>
      <li><strong>Supuesto identificador.</strong> Condicional en edad, ola, cohorte y controles predeterminados, la variación residual en el retraso legal no está correlacionada con shocks no observados de salud.</li>
      <li><strong>Qué protege el diseño.</strong> La reforma viene dada por calendario institucional; no la elige el individuo.</li>
      <li><strong>Qué sigue siendo vulnerable.</strong> Anticipación, composición por cohortes y tendencias suaves de edad. Por eso la especificación ajustada de EURO-D es la principal, no la base.</li>
      <li><strong>Qué queda como diagnóstico.</strong> El gráfico binario por exención de carrera larga ayuda a leer trayectorias, pero no es la base causal.</li>
    </ul>
    """

    mechanisms_block = """
    <ol>
      <li>El retraso legal reduce la salida del mercado laboral.</li>
      <li>La salud mental puede cambiar antes que la física porque responde a estrés, incertidumbre y control percibido.</li>
      <li>La salud funcional es más lenta y por eso aquí aparece más débil.</li>
    </ol>
    """

    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Borrador - Reforma gradual de pensiones y salud en España</title>
<style>
  :root {{
    color: #1f2933;
    background: #f6f7f9;
    font-family: "Segoe UI", Arial, sans-serif;
    line-height: 1.55;
  }}
  body {{ margin: 0; }}
  main {{
    max-width: 1080px;
    margin: 0 auto;
    padding: 48px 28px 72px;
    background: #fff;
    min-height: 100vh;
  }}
  h1 {{ font-size: 2.05rem; line-height: 1.2; margin: 0 0 10px; color: #111827; }}
  .subtitle {{ color: #56616d; margin: 0 0 20px; font-size: 1.02rem; }}
  h2 {{ font-size: 1.4rem; margin: 34px 0 12px; color: #111827; border-top: 1px solid #e5e7eb; padding-top: 22px; }}
  h3 {{ font-size: 1.08rem; margin: 22px 0 8px; color: #111827; }}
  p {{ margin: 0 0 14px; }}
  ul, ol {{ margin: 0 0 16px 24px; padding: 0; }}
  li {{ margin: 4px 0; }}
  .callout {{
    background: #f3f7fb;
    border-left: 4px solid #4f7fa8;
    padding: 12px 16px;
    margin: 16px 0 20px;
  }}
  .figure {{
    margin: 18px 0 26px;
    padding: 14px;
    border: 1px solid #e2e8f0;
    background: #fbfcfd;
  }}
  .figure img {{
    width: 100%;
    height: auto;
    display: block;
  }}
  .figure figcaption {{
    margin-top: 10px;
    color: #4b5563;
    font-size: 0.93rem;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 16px 0 24px;
    font-size: 0.94rem;
  }}
  th, td {{
    border: 1px solid #d7dde3;
    padding: 8px 10px;
    text-align: left;
    vertical-align: top;
  }}
  th {{ background: #edf1f5; font-weight: 600; }}
  tr:nth-child(even) td {{ background: #fafbfc; }}
  code {{
    font-family: Consolas, "Courier New", monospace;
    background: #eef2f5;
    padding: 1px 4px;
    border-radius: 4px;
  }}
  .grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
  }}
  .small {{
    font-size: 0.92rem;
    color: #4b5563;
  }}
  @media (max-width: 900px) {{
    .grid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<main>
  <h1>¿Cómo afecta el aumento gradual de la edad legal de jubilación a la salud en España?</h1>
  <p class="subtitle">Borrador de trabajo. Diseño principal: retraso institucional de la jubilación, panel FE, event studies por bins de exposición y heterogeneidad por sexo.</p>

  <div class="callout">
    <p><strong>Idea central.</strong> La reforma española no cambia la jubilación de golpe: retrasa la edad legal mes a mes. Eso altera el horizonte esperado de retiro, la planificación y la transición vital. El papel explota esa intensidad institucional, no una división binaria simple entre “tratados” y “controles”.</p>
  </div>

  <h2>1. Pregunta e identificación</h2>
  <p>La pregunta es si la subida gradual de la edad legal de jubilación altera el retiro, las expectativas de retiro y el bienestar mental. El tratamiento no es jubilarse o no jubilarse. El tratamiento es la <em>exposición al retraso legal</em>, medida como <code>reform_delay_years</code>.</p>
  <p>La especificación principal es un panel con efectos fijos y tratamiento continuo:</p>
  <div class="callout"><p><code>Y_it = α + β·reform_delay_years_it + FE_edad + FE_ola + FE_cohorte + ε_it</code></p></div>
  <p>En la muestra conjunta se añade <code>FE_pais</code>. Como robustez se usan efectos fijos de edad en meses, tendencias específicas por cohorte y controles predeterminados.</p>
  {first_stage_note}
  <h3>Supuesto identificador</h3>
  {identification_block}

  <h2>2. Datos y outcomes</h2>
  <p>La muestra principal es SHARE España. Alemania y Francia sirven como soporte de validez externa. Los outcomes principales son retiro, salud mental, salud funcional y bienestar:</p>
  <ul>
    <li><code>retired</code></li>
    <li><code>eurod</code></li>
    <li><code>adl</code></li>
    <li><code>iadl</code></li>
    <li><code>sphus</code></li>
    <li><code>casp</code></li>
    <li><code>loneliness</code></li>
  </ul>

  <h2>3. Resultados principales</h2>
  <div class="grid">
    <div>
      <h3>España-only: first stage y validación institucional</h3>
      {table_html(spain_first, decimals=3)}
    </div>
    <div>
      <h3>Muestra conjunta: exposición continua</h3>
      {table_html(pooled_main, decimals=3)}
    </div>
  </div>
  <p class="small">Lectura: el primer stage muestra que la elegibilidad legal mueve el retiro; la especificación de exposición continua muestra que más retraso legal reduce el retiro y empeora sobre todo <code>eurod</code>. No son el mismo estimando y no deben leerse como si lo fueran.</p>

  <h2>4. Figuras principales</h2>
  {fig('figures/figure_spain_retired_event_study.svg', 'Event study del retiro en España alrededor de la elegibilidad legal.')}
  {fig('figures/figure_spain_eurod_event_study_adjusted.svg', 'EURO-D en España: especificación base y ajustada con covariables predeterminadas.')}
  {fig('figures/figure_spain_monthly_health_event_study_mental.svg', 'Event study mensual de salud mental en España: EURO-D, CASP y soledad.')}
  {fig('figures/figure_spain_monthly_health_event_study_functional.svg', 'Event study mensual de salud funcional en España: ADL, IADL y salud percibida.')}
  {fig('figures/figure_did_gradual_reform_exposure_bins_spain.svg', 'Dosis-respuesta por intensidad de retraso legal en España.')}

  <h2>5. Qué muestran los resultados</h2>
  <ol>
    <li>La elegibilidad legal mueve el retiro: ese es el primer stage y sirve como validación institucional.</li>
    <li>La exposición continua al retraso legal reduce el retiro y empeora sobre todo <code>EURO-D</code>.</li>
    <li>La especificación ajustada de <code>EURO-D</code> es la más creíble: aplana mucho el pre-trend y mantiene la caída post.</li>
    <li>La salud funcional cambia menos y con más ruido; debe leerse como resultado secundario.</li>
    <li>El gráfico binario por exención de carrera larga es exploratorio y no sostiene la identificación principal.</li>
  </ol>

  <h2>6. Robustez</h2>
  <ul>
    <li>Controles de edad flexibles: FE de edad y FE de edad en meses.</li>
    <li>Tendencias específicas por cohorte.</li>
    <li>Controles predeterminados: sexo, riqueza, educación, historial ocupacional.</li>
    <li>Comparación España-only vs muestra conjunta.</li>
    <li>Event study por bins de exposición.</li>
  </ul>
  <p>El gráfico de tendencias paralelas con exención por carrera larga queda como diagnóstico exploratorio, no como soporte principal de identificación. La inferencia causal descansa en la especificación ajustada y en la exposición gradual, no en un parallel trends perfecto.</p>
  {fig('figures/figure_spain_parallel_trends_long_career_es.svg', 'Diagnóstico exploratorio de trayectorias pre-reforma por exención de carrera larga.')}

  <h3>Balance por exposici?n</h3>
  <p class="small">Comparaci?n entre personas nunca expuestas al retraso legal y personas alguna vez expuestas. La comparaci?n es descriptiva y usa la primera observaci?n por persona en Espa?a.</p>
  {table_html(balance, decimals=3)}

  <h3>Placebos y pretrends</h3>
  <p class="small">Los placebos desplazan 24 meses el umbral verdadero. Sirven para leer la sensibilidad del resultado al punto de corte; no sustituyen la especificaci?n principal de exposici?n continua.</p>
  <div class="grid">
    <div>
      <h4>Placebos</h4>
      {table_html(placebo_focus, decimals=3)}
    </div>
    <div>
      <h4>Pretrends</h4>
      {table_html(pretrend_focus, decimals=3)}
    </div>
  </div>

  <h3>Lectura de las comprobaciones</h3>
  <p class="small">Estas comprobaciones no destruyen el diseño, pero sí descartan una lectura demasiado fuerte como si hubiera un corte limpio. El balance muestra desbalances moderados en edad y sexo, pero diferencias pequeñas en educación, renta y riqueza. Los placebos confirman que el retiro responde de forma gradual alrededor de la jubilación, lo que es coherente con planificación y no con un umbral sharp. Los pretrends de EURO-D se atenúan de forma clara cuando se añaden controles predeterminados, por lo que la versión ajustada debe llevar el peso principal de la inferencia.</p>
  <p class="small">Conclusión práctica: el paper se mantiene si se presenta como exposición gradual a la reforma, con EURO-D ajustado como evidencia principal y los resultados funcionales como secundarios. Lo que no se sostiene es una narrativa de discontinuidad perfecta o parallel trends limpios en todas las especificaciones.</p>

  <h3>Heterogeneidad por sexo</h3>
  <p class="small">La composición por sexo es suficientemente distinta como para tratarla como heterogeneidad sustantiva, no como una nota al pie. En España, la exposición continua al retraso legal se asocia con una caída más fuerte en el retiro entre mujeres, mientras que la señal mental de EURO-D es más clara entre hombres. Esto refuerza la idea de que el mecanismo no es uniforme y que el promedio oculta trayectorias distintas por género. La interpretación más razonable es que la reforma reordena expectativas y márgenes de salida de forma distinta según trayectoria laboral y rol de género.</p>
  {table_html(sex_het, decimals=3)}

  <h2>7. Lectura metodológica</h2>
  <p>La forma más honesta de leer el diseño es como un estudio observacional de dosis-respuesta con una fuente institucional clara. No es un experimento, pero tampoco una asociación suelta: la reforma cambia exógenamente el horizonte legal de retiro, y esa exposición varía por cohorte y calendario. La lectura más fuerte es institucional: la reforma altera expectativas y planificación del retiro, y eso puede traducirse en bienestar mental antes que en cambios físicos.</p>
  <p>El mecanismo plausible es psicológico: más retraso legal implica menos control sobre la transición al retiro, más estrés e incertidumbre, y peor salud mental. La parte física no tiene por qué responder con la misma velocidad. Pero el paper debe venderse como un efecto sobre bienestar y expectativas, no como un efecto uniforme sobre salud en general.</p>
  <h3>Mecanismo</h3>
  {mechanisms_block}

  <h2>8. Nota técnica</h2>
  <p class="small">Se probó la traducción a <code>contdid</code> para tratamiento continuo, pero el panel individual español no está balanceado y el paquete no lo acepta en esta forma. Por eso el estimador principal se queda en FE panel continuo + event study por bins.</p>

  <h2>9. Tabla de bins de salud mental</h2>
  <div class="grid">
    <div>
      <h3>EURO-D: base</h3>
      {table_html(eurod_base, decimals=3)}
    </div>
    <div>
      <h3>EURO-D: ajustado</h3>
      {table_html(eurod_adj, decimals=3)}
    </div>
  </div>

  <h2>10. Dosis-respuesta por bins</h2>
  <p>Esta tabla resume el estimando principal de exposición continua. El signo sobre <code>EURO-D</code> no debe compararse mecánicamente con el first stage, porque aquí el tratamiento es el retraso legal y no la elegibilidad puntual.</p>
  {table_html(spain_dose.head(18), decimals=3)}

</main>
</body>
</html>
"""
    TARGET.write_text(html_doc, encoding="utf-8")
    print(TARGET)


if __name__ == "__main__":
    main()
