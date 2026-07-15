# Primera etapa: reformas de jubilacion en Alemania, Espana y Francia

## Archivos

Script reproducible:

- `scripts/retirement_first_stage_share.py`

Outputs:

- `Nueva carpeta/output/retirement_first_stage_de_es_fr_panel.csv`
- `Nueva carpeta/output/retirement_first_stage_de_es_fr_results.csv`
- `Nueva carpeta/output/retirement_health_reduced_form_de_es_fr_results.csv`
- `Nueva carpeta/output/retirement_heterogeneity_de_es_fr_results.csv`
- `Nueva carpeta/output/retirement_first_stage_de_es_fr_event_bins.csv`
- `Nueva carpeta/output/retirement_spain_legal_schedule.csv`
- `Nueva carpeta/output/eligibility_month_event_study_results.csv`
- `Nueva carpeta/output/job_episode_reform_person_summary.csv`
- `Nueva carpeta/output/job_episode_reform_diagnostics.csv`
- `Nueva carpeta/output/job_episode_spain_worked_year_bins.csv`

## Muestra

Primera version restringida a:

- Alemania (`country == 12`), Espana (`country == 15`) y Francia (`country == 17`).
- Olas regulares disponibles: `w1`, `w2`, `w4`, `w6`, `w7`, `w8`, `w9`.
- Edades 58-67.
- Cohortes 1945-1960.

El objetivo no es todavia estimar el paper final, sino comprobar si una variable de elegibilidad legal mueve outcomes laborales en SHARE.

## Reglas legales codificadas

Alemania:

- Edad normal 65 para cohortes hasta 1946.
- Aumento gradual para cohortes 1947-1963.
- Edad normal 67 para cohortes 1964+.

Francia:

- Reforma 2010 de edad minima de jubilacion.
- 60 para cohortes hasta junio de 1951.
- 60 y 4 meses para nacidos desde julio de 1951.
- 60 y 9 meses para 1952.
- 61 y 2 meses para 1953.
- 61 y 7 meses para 1954.
- 62 para 1955+.

Espana:

- Reforma 2011, efectiva desde 2013.
- Codificacion de la edad ordinaria por ano calendario:
  - 65 antes de 2013.
  - 65 y 1 mes en 2013, aumentando gradualmente.
  - 66 en 2021.
  - 66 y 4 meses en 2023.
  - 67 desde 2027.
- La excepcion de carrera larga se aproxima desde `gv_job_episodes_panel`. Si los anos trabajados antes de la elegibilidad simple superan el umbral anual de cotizacion, se asigna edad legal 65.
- El umbral de cotizacion se codifica con la tabla anual exacta: 35 anos y 3 meses en 2013, aumentando de 3 en 3 meses hasta 38 anos en 2024; 38 anos y 3 meses en 2025-2026; 38 anos y 6 meses desde 2027.
- Esta correccion aumenta la primera etapa espanola, lo que sugiere que la regla institucional esta mejor capturada.

La tabla usada queda exportada en `retirement_spain_legal_schedule.csv`.

## Resultados principales

Modelo diagnostico:

```text
outcome = elegibilidad legal + FE edad + FE ola + FE cohorte nacimiento
```

Errores clusterizados a nivel persona.

| Pais | Outcome | N | Coef. elegibilidad | EE cluster persona | t |
|---|---:|---:|---:|---:|---:|
| Alemania | jubilado | 5.897 | 0,145 | 0,035 | 4,16 |
| Alemania | empleado | 5.897 | -0,020 | 0,031 | -0,64 |
| Alemania | trabajo remunerado ultimas 4 semanas | 3.011 | -0,104 | 0,049 | -2,12 |
| Espana | jubilado | 5.579 | 0,231 | 0,051 | 4,55 |
| Espana | empleado | 5.579 | -0,026 | 0,037 | -0,70 |
| Espana | trabajo remunerado ultimas 4 semanas | 3.155 | 0,158 | 0,046 | 3,43 |
| Francia | jubilado | 6.413 | 0,238 | 0,028 | 8,67 |
| Francia | empleado | 6.413 | -0,070 | 0,028 | -2,53 |
| Francia | trabajo remunerado ultimas 4 semanas | 4.388 | 0,006 | 0,041 | 0,15 |

## Lectura

La primera etapa existe. La elegibilidad legal aumenta de forma clara la probabilidad de declararse jubilado:

- Alemania: +14,5 puntos porcentuales.
- Espana: +23,1 puntos porcentuales tras corregir por carrera larga.
- Francia: +23,8 puntos porcentuales.

El margen de empleo es mas debil que el de jubilacion, especialmente en Alemania y Espana. Esto no invalida la estrategia, pero sugiere que el primer outcome laboral debe ser `retired` y no solo `employed`.

El indicador `paid_work_last4w` no parece suficientemente comparable como outcome principal en Francia. Puede estar condicionado por el flujo del cuestionario y conviene tratarlo como secundario.

## Event bins alrededor de elegibilidad

Los descriptivos alrededor del umbral son coherentes:

- En Alemania, la tasa de jubilacion pasa aproximadamente de 53% entre 13-24 meses antes de elegibilidad a 92% entre 13-24 meses despues.
- En Espana, pasa aproximadamente de 32% entre 13-24 meses antes a 72% entre 13-24 meses despues.
- En Francia, pasa aproximadamente de 25% entre 13-24 meses antes a 76% entre 13-24 meses despues.

Esto confirma que SHARE capta bien el salto institucional en el comportamiento declarado de jubilacion.

El event-study mensual con FE de edad, ola y cohorte confirma el mismo patron. Usando como referencia el intervalo de 12 a 7 meses antes de elegibilidad, el coeficiente sobre `retired` entre 13 y 24 meses despues de elegibilidad es:

- Alemania: +0,286.
- Espana: +0,493.
- Francia: +0,322.

El event-study dinamico por ola se mantiene solo como exploracion porque queda numericamente mal condicionado.

## Decision empirica

La idea queda aterrizada:

> Usar reformas de edad legal como instrumento/evento para estudiar efectos de la jubilacion sobre salud, bienestar e ingresos, empezando por Francia, Alemania y Espana.

## Primer paso natural: salud y bienestar

Se anadieron outcomes del panel analitico:

- `sphus`: salud autopercibida, donde valores mas bajos indican mejor salud si se mantiene la escala SHARE habitual.
- `adl`: limitaciones ADL.
- `iadl`: limitaciones IADL.
- `eurod`: sintomas depresivos.
- `casp`: calidad de vida.
- `loneliness`: soledad.

Modelo diagnostico:

```text
salud = elegibilidad legal + FE edad + FE ola + FE cohorte nacimiento
```

Resultados de efectos reducidos seleccionados:

| Pais | Outcome | N | Coef. elegibilidad | EE cluster persona | t |
|---|---:|---:|---:|---:|---:|
| Alemania | salud autopercibida | 5.925 | -0,112 | 0,078 | -1,43 |
| Alemania | ADL | 5.894 | -0,101 | 0,047 | -2,13 |
| Alemania | CASP | 5.711 | 0,834 | 0,421 | 1,98 |
| Espana | salud autopercibida | 5.601 | 0,000 | 0,108 | 0,00 |
| Espana | EURO-D | 4.312 | -0,713 | 0,308 | -2,32 |
| Espana | soledad | 2.980 | -0,096 | 0,144 | -0,67 |
| Francia | salud autopercibida | 6.431 | -0,053 | 0,060 | -0,89 |
| Francia | ADL | 6.419 | -0,045 | 0,031 | -1,45 |
| Francia | CASP | 5.977 | 0,467 | 0,347 | 1,35 |

Lectura provisional:

- No aparece evidencia inicial de deterioro medio de salud al cruzar la elegibilidad legal.
- Los signos tienden a ser neutrales o favorables: menos ADL/Euro-D/soledad o mas CASP, segun pais.
- Esto puede reflejar beneficios de jubilarse, seleccion, o que el margen inducido por elegibilidad no es el de trabajadores mas vulnerables.
- El siguiente paso no debe ser vender un efecto medio negativo, sino estudiar heterogeneidad: baja educacion, mala salud previa y trabajo fisico.

La siguiente fase debe ser:

1. Validar legalmente las tablas de elegibilidad por cohorte.
2. Incorporar outcomes de salud y renta al mismo panel.
3. Incorporar educacion, riqueza/renta y ocupacion.
4. Estimar IV simple: elegibilidad legal -> jubilacion -> salud.
5. Anadir heterogeneidad por educacion, salud previa y trabajo fisico.

## Heterogeneidad inicial

Se construyeron subgrupos a partir de `gv_imputations`, salud inicial y modulo laboral:

- `low_education`: ISCED inicial <= 2.
- `low_years_education`: anos de educacion por debajo de la mediana del pais.
- `low_wealth`: riqueza neta inicial por debajo de la mediana del pais.
- `poor_initial_health`: salud autopercibida inicial igual o peor que la mediana del pais.
- `initial_adl_any`: alguna limitacion ADL inicial.
- `initial_iadl_any`: alguna limitacion IADL inicial.
- `ever_physical_job`: alguna observacion con trabajo fisicamente exigente.
- `manual_pre_jobepisodes`: ocupacion manual pre-elegibilidad desde ISCO en `gv_job_episodes_panel`.
- `physical_industry_pre`: sectores fisicamente exigentes pre-elegibilidad.
- `unstable_career_pre`: algun ano de desempleo pre-elegibilidad.
- `long_career_pre`: anos trabajados pre-elegibilidad por encima de la mediana del pais.
- `spain_long_career_proxy`: para Espana, proxy de carrera suficiente para mantener edad legal 65.

### Calidad del panel de episodios laborales

En toda la base de job episodes, muchos individuos tienen pocos episodios utiles. Pero en la muestra analitica de edades 58-67 y cohortes 1945-1960 la cobertura mejora:

- Alemania: 2.053 de 2.881 personas tienen job episodes emparejados; mediana de anos trabajados pre-elegibilidad 38.
- Espana: 2.303 de 2.912; mediana 39.
- Francia: 2.137 de 3.149; mediana 38.

Para Espana, en la muestra analitica tras usar la tabla anual exacta:

- 1.315 personas quedan clasificadas como carrera larga.
- 988 como no carrera larga.
- 609 sin informacion suficiente.

Esto permite una correccion razonable de la regla espanola, aunque sigue siendo proxy de anos trabajados, no cotizacion administrativa.

Modelo:

```text
outcome = elegibilidad legal + elegibilidad legal x subgrupo + subgrupo
          + FE edad + FE ola + FE cohorte nacimiento
```

### Senales principales

Primera etapa sobre `retired`:

- Baja educacion no tiene una primera etapa mas fuerte; en Alemania y Espana la interaccion es negativa.
- Baja riqueza tiene una primera etapa algo mas fuerte solo en Francia.
- Mala salud inicial tiene una primera etapa mas fuerte en Francia, pero no en Alemania/Espana.
- Trabajo fisico no muestra una primera etapa consistentemente mas fuerte; en Francia incluso es menor.
- Con job episodes, ocupacion manual pre-elegibilidad no muestra deterioro de salud; en Espana incluso aparece una interaccion positiva sobre CASP.

Salud:

- No aparece un patron robusto de deterioro concentrado en baja educacion, baja riqueza o trabajo fisico.
- En `poor_initial_health`, la interaccion sobre salud autopercibida es negativa en los tres paises, es decir, aparentemente mejora mas entre quienes partian peor. Esto debe interpretarse con cautela porque puede reflejar mean reversion o cambios mecanicos de escala.
- En Espana, trabajo fisico interactua con una mejora en salud autopercibida, no con deterioro.

Lectura:

> La hipotesis de costes ocultos para grupos vulnerables no aparece todavia en los resultados medios simples. La contribucion mas defendible, por ahora, es que la elegibilidad legal induce jubilacion y no muestra deterioros medios de salud; la heterogeneidad debe explorarse con mejores medidas de carrera laboral y salud pre-reforma antes de afirmar desigualdad causal.

## Reenfoque recomendado

La formulacion mas solida tras estos diagnosticos seria:

> Las reformas que retrasan la edad de jubilacion modifican claramente el timing de retiro. En Francia, Alemania y Espana, la elegibilidad legal induce jubilacion, pero los efectos medios sobre salud y bienestar no son negativos en el corto plazo. La pregunta de desigualdad debe centrarse en si esos efectos difieren por trayectorias laborales y salud previa, usando medidas mas finas de carrera, cotizacion y ocupacion.

Esto es mas fuerte que forzar una historia de dano distributivo. El paper puede venderse como evidencia causal sobre el margen salud-jubilacion en Europa, con heterogeneidad como componente central pero empiricamente abierto.

## Decision tras incorporar job episodes

Espana pasa a ser tan atractiva como Francia para el primer borrador, porque:

- La primera etapa corregida es fuerte: +23,1 puntos.
- La regla de carrera larga se puede aproximar con datos retrospectivos.
- El caso español conecta directamente con reformas graduales y desigualdad laboral.

La arquitectura recomendada del paper queda:

1. Francia: reforma rapida por cohortes, caso principal limpio.
2. Espana: reforma gradual con carrera larga, caso institucionalmente rico.
3. Alemania: replicacion externa con calendario gradual.

## Recomendacion

Para un primer paper o nota fuerte, empezaria con Francia como caso principal, y usaria Alemania y Espana como replicaciones. Francia tiene una primera etapa mas intensa y una reforma mas rapida por cohortes. Alemania aporta robustez externa y un calendario mas gradual. Espana es atractiva por proximidad institucional y por SHARE, pero necesita una segunda version que incorpore carreras largas con variables de historial laboral.
