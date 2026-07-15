# European Journal of Ageing: plan de paper

## Titulo provisional

Legal retirement-age reforms and health in later life: evidence from SHARE in Spain, France and Germany

## Encaje

European Journal of Ageing encaja porque el paper combina:

- politicas publicas de envejecimiento;
- salida del mercado laboral;
- salud y bienestar en edades avanzadas;
- comparacion europea con SHARE;
- heterogeneidad por carrera laboral y salud previa.

La contribucion debe formularse como evidencia sobre timing de retiro y bienestar bajo reformas de pensiones, no como un paper tecnico de economia de pensiones.

## Tesis defendible

Las reformas de edad legal desplazan con claridad el momento de jubilacion declarado. En el corto plazo, cruzar la elegibilidad legal no se asocia con un deterioro medio robusto de salud o bienestar en Alemania, Espana y Francia. La pregunta sustantiva pasa a ser si ese ajuste institucional se absorbe de forma distinta segun carrera laboral, salud previa y recursos.

## Piezas empiricas actuales

### 1. Codificacion institucional

- Alemania: aumento gradual de edad normal por cohorte.
- Francia: reforma de edad minima de 2010, con salto por cohortes 1951-1955.
- Espana: reforma gradual desde 2013, con excepcion por carrera larga.

La tabla espanola se reforzo con el calendario anual exacto de cotizacion:

- 35 anos y 3 meses en 2013.
- Aumento de 3 meses por ano hasta 38 anos en 2024.
- 38 anos y 3 meses en 2025-2026.
- 38 anos y 6 meses desde 2027.

Output: `Nueva carpeta/output/retirement_spain_legal_schedule.csv`.

### 2. Primera etapa

Modelo:

```text
retired_it = alpha + pi * eligible_legal_it + FE_edad + FE_ola + FE_cohorte + u_it
```

Resultados:

| Pais | N | Coef. | EE | t |
|---|---:|---:|---:|---:|
| Alemania | 5.897 | 0,145 | 0,035 | 4,16 |
| Espana | 5.579 | 0,231 | 0,051 | 4,55 |
| Francia | 6.413 | 0,238 | 0,028 | 8,67 |

### 3. Event-study mensual

El event-study mensual usa bins de meses alrededor de elegibilidad, con referencia en 12 a 7 meses antes de elegibilidad y FE de edad, ola y cohorte.

Coeficiente sobre `retired` entre 13 y 24 meses despues de elegibilidad:

| Pais | Coef. | EE | t |
|---|---:|---:|---:|
| Alemania | 0,286 | 0,077 | 3,72 |
| Espana | 0,493 | 0,086 | 5,71 |
| Francia | 0,322 | 0,107 | 3,00 |

Output: `Nueva carpeta/output/eligibility_month_event_study_results.csv`.

El event-study dinamico por ola queda fuera del argumento principal porque esta mal condicionado numericamente.

### 4. Reduced form de salud y bienestar

Modelo:

```text
health_it = alpha + beta * eligible_legal_it + FE_edad + FE_ola + FE_cohorte + e_it
```

Resultados seleccionados:

| Pais | Outcome | Coef. | EE | t |
|---|---|---:|---:|---:|
| Alemania | `sphus` | -0,112 | 0,078 | -1,43 |
| Alemania | `adl` | -0,101 | 0,047 | -2,13 |
| Alemania | `casp` | 0,834 | 0,421 | 1,98 |
| Espana | `sphus` | 0,000 | 0,108 | 0,00 |
| Espana | `eurod` | -0,713 | 0,308 | -2,32 |
| Espana | `casp` | 0,694 | 0,638 | 1,09 |
| Francia | `sphus` | -0,053 | 0,060 | -0,89 |
| Francia | `adl` | -0,045 | 0,031 | -1,45 |
| Francia | `casp` | 0,467 | 0,347 | 1,35 |

No vender como "la jubilacion mejora la salud"; vender como ausencia de deterioro medio robusto en el corto plazo.

### 5. Heterogeneidad

Subgrupos ya construidos:

- baja educacion;
- baja riqueza;
- mala salud inicial;
- trabajo fisico;
- ocupacion manual pre-elegibilidad;
- industria fisica pre-elegibilidad;
- carrera inestable;
- carrera larga en Espana.

Para el paper principal conviene reducir a tres familias:

1. recursos socioeconomicos;
2. salud previa;
3. trayectoria laboral fisica/manual.

## Figuras y tablas candidatas

1. Tabla institucional de reformas y codificacion.
2. Tabla de primera etapa.
3. Figura event-study mensual de `retired`.
4. Tabla reduced form de salud/bienestar.
5. Tabla breve de heterogeneidad por tres subgrupos.
6. Apendice: IV, bootstrap, reglas legales completas y sensibilidad sin correccion de carrera larga.

## Riesgos

- La carrera larga espanola es proxy de anos trabajados, no cotizacion administrativa.
- El 2SLS actual debe ir como respaldo, no como resultado central.
- `paid_work_last4w` no debe ser outcome laboral principal.
- La inferencia causal sobre salud debe presentarse con cautela: el argumento fuerte es timing de jubilacion y ausencia de deterioro medio robusto.
