# Transicion a la viudedad, salud y condiciones materiales en Europa

## Resumen

Este borrador estudia como la transicion a la viudedad afecta la salud mental, la calidad de vida, la situacion funcional y las condiciones materiales de las personas mayores en Europa. Usamos SHARE 2004-2022 y explotamos la variacion en el momento de fallecimiento de la pareja mediante un diseno de event study con adopcion escalonada. La especificacion principal usa Sun y Abraham con controles nunca tratados; los resultados se contrastan con stacked DiD y una implementacion dinamica tipo Callaway y Sant'Anna.

El resultado central es claro: la viudedad produce un deterioro inmediato y grande de salud mental, una caida de bienestar subjetivo y una perdida material visible alrededor del primer ano tras la transicion. Los efectos funcionales son menos instantaneos, pero aparecen de forma retardada en ADL/IADL. Los controles por renta y riqueza apenas modifican el efecto en salud mental, lo que sugiere que el canal emocional y de reorganizacion social no queda explicado mecanicamente por la perdida de recursos economicos.

## Tabla 1. Muestra y descriptivos

| Concepto | Valor |
| --- | --- |
| Personas | 158.860 |
| Persona-olas | 477.612 |
| Transiciones a viudedad | 13.164 |
| Paises | 29 |
| Olas | 8 |
| EURO-D: media (DE) | 2.435 (2.274) |
| CASP-12: media (DE) | 37.271 (6.325) |
| Log renta equivalente del hogar: media (DE) | 8.062 (3.537) |
| Limitaciones ADL: media (DE) | 0.265 (0.920) |
| Limitaciones IADL: media (DE) | 0.513 (1.463) |

## Tabla 2. Resultados principales: Sun-Abraham

| Outcome | t=0 | EE | t=+1 | EE | p pretrend | Lectura |
| --- | --- | --- | --- | --- | --- | --- |
| EURO-D | 1.088*** | 0.065 | 1.316*** | 0.058 | 0,170 | Alta |
| CASP-12 | -1.243*** | 0.131 | -0.743*** | 0.115 | <0,001 | Media: sensibilidad en pretrends |
| Log renta equivalente del hogar | -0.257*** | 0.059 | -0.220*** | 0.054 | 0,062 | Media-alta |
| Limitaciones ADL | 0.005 | 0.024 | 0.054** | 0.022 | 0,951 | Alta, efecto retardado |
| Limitaciones IADL | 0.007 | 0.035 | 0.119*** | 0.035 | 0,011 | Media |

## Tabla 3. Robustez: stacked DiD

| Outcome | t=0 | EE | t=+1 | EE | p pretrend |
| --- | --- | --- | --- | --- | --- |
| EURO-D | 0.861*** | 0.117 | 1.100*** | 0.077 | 0,062 |
| CASP-12 | -0.984*** | 0.210 | -0.375** | 0.146 | 0,285 |
| Log renta equivalente del hogar | -0.126 | 0.112 | -0.225*** | 0.073 | 0,122 |
| Limitaciones ADL | 0.050 | 0.036 | 0.068*** | 0.026 | 0,133 |
| Limitaciones IADL | 0.053 | 0.057 | 0.148*** | 0.039 | 0,260 |

## Comentario de interpretacion

La evidencia mas fuerte para el paper esta en EURO-D, renta equivalente y ADL retardado. CASP es sustantivamente relevante, pero debe narrarse con cautela porque Sun-Abraham detecta diferencias previas; stacked DiD mejora el diagnostico. IADL apoya la historia funcional, aunque conviene tratarlo como resultado complementario hasta terminar la seleccion final de outcomes.

## Siguiente paso metodologico

El siguiente bloque que falta cerrar es heterogeneidad por riqueza inicial. La especificacion recomendada es dividir a las personas segun riqueza neta inicial por debajo o por encima de la mediana de su pais, evitando usar riqueza contemporanea como control post-tratamiento.
