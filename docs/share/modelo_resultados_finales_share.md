# Modelo y resultados finales: reformas de jubilacion en SHARE

## Objetivo del paper

Estimar como los cambios en la edad legal de jubilacion afectan el retiro y, a traves de este canal, salud y bienestar en edades avanzadas.

La version que mejor aguanta una defensa ante pares usa tres paises:

- Alemania
- Espana
- Francia

La razon es empirica e institucional: en los tres casos la elegibilidad legal cambia de forma clara por cohorte, y SHARE permite observar retiro, salud y bienestar en panel.

## Variable central

La variable clave es `eligible_legal`, una medida de elegibilidad legal a jubilacion construida a partir de:

- pais
- cohorte de nacimiento
- sexo cuando aplica
- ano de entrevista
- y, en Espana, una correccion por carrera larga usando `gv_job_episodes_panel`

## Modelo principal

### Primera etapa

```text
retired_it = alpha + pi * eligible_legal_it + FE_edad + FE_ola + FE_cohorte + u_it
```

Este es el modelo base para comprobar si el cambio institucional mueve el retiro declarado.

### Efectos reducidos

```text
health_it = alpha + beta * eligible_legal_it + FE_edad + FE_ola + FE_cohorte + e_it
```

Aqui se miran resultados de salud y bienestar sin forzar aun la interpretacion IV.

### IV / 2SLS

```text
retired_it = alpha + pi * eligible_legal_it + FE_edad + FE_ola + FE_cohorte + u_it
health_it  = alpha + delta * retired_hat_it + FE_edad + FE_ola + FE_cohorte + e_it
```

Esta es la version causal mas cercana al argumento final, pero la conferencia debe apoyarse sobre todo en primera etapa y reduced form. El 2SLS es respaldo, no el unico pilar.

## Especificacion de muestra

- edades 58 a 67
- cohortes 1945 a 1960
- olas regulares SHARE disponibles
- paises: Alemania, Espana, Francia

## Que se ha encontrado

### 1. La elegibilidad legal mueve el retiro

La primera etapa es fuerte y consistente:

| Pais | Coeficiente `eligible_legal -> retired` | EE cluster persona | t |
|---|---:|---:|---:|
| Alemania | 0.145 | 0.035 | 4.16 |
| Espana | 0.231 | 0.051 | 4.55 |
| Francia | 0.238 | 0.028 | 8.67 |

Lectura:

- la regla legal si cambia comportamiento;
- Francia es el caso mas fuerte;
- Espana queda muy cerca de Francia cuando se corrige la excepcion por carrera larga;
- Alemania responde algo menos, pero sigue siendo relevante.

### 2. Los efectos reducidos sobre salud no son negativos en promedio

Resultados de reduced form seleccionados:

| Pais | Outcome | Coeficiente `eligible_legal` |
|---|---|---:|
| Alemania | `sphus` | -0.112 |
| Alemania | `adl` | -0.101 |
| Alemania | `casp` | 0.834 |
| Espana | `sphus` | 0.000 |
| Espana | `eurod` | -0.713 |
| Espana | `casp` | 0.694 |
| Francia | `sphus` | -0.053 |
| Francia | `adl` | -0.045 |
| Francia | `casp` | 0.467 |

Lectura prudente:

- no aparece deterioro medio claro de salud al cruzar la elegibilidad;
- varios signos van hacia menor depresion, menos limitaciones o mas calidad de vida;
- esto no prueba que jubilarse sea bueno para todos, pero si que el shock legal no produce un dano medio visible en el corto plazo.

### 3. El IV es usable, pero debe presentarse con cautela

El 2SLS lineal produce una historia coherente con la reduced form: el retiro inducido por elegibilidad no genera un deterioro medio robusto de salud.

El primer estadio es:

| Pais | `eligible_legal -> retired` | F |
|---|---:|---:|
| Alemania | 0.149 | 18.2 |
| Espana | 0.233 | 21.1 |
| Francia | 0.250 | 83.0 |

La segunda etapa, por outcome, no muestra una caida clara de salud. En general:

- `adl` e `iadl` tienden a mejorar o a moverse hacia menos limitaciones;
- `eurod` mejora en Alemania y Espana, pero no de forma uniforme en Francia;
- `casp` sube con fuerza en Alemania y Espana;
- `loneliness` es mas inestable.

## Interpretacion econometrica

La lectura correcta no es:

> "las reformas de jubilacion mejoran o empeoran la salud media"

La lectura correcta es:

> "las reformas de edad legal cambian el timing del retiro con claridad; el efecto medio sobre salud y bienestar es pequeno o nulo en el corto plazo; la pregunta relevante es quien absorbe mejor el cambio institucional"

Eso deja la heterogeneidad laboral como el centro sustantivo del paper.

## Papel de Espana

Espana no se trata como una simple replica. Hay una particularidad institucional importante:

- existe una transicion gradual de la edad ordinaria;
- ademas, hay una excepcion por carrera larga;
- si no se aproxima esa excepcion con `gv_job_episodes_panel`, se subestima la exposicion real a la reforma.

La correccion por carrera larga mantiene una primera etapa espanola fuerte, alrededor de 0.231, y hace que Espana siga siendo un caso central, no secundario.

## Robustez y limites

### Lo que ya es robusto

- la primera etapa en los tres paises;
- la mejora de Espana cuando se corrige por carrera larga;
- la ausencia de un deterioro medio fuerte en reduced form;
- la coherencia general entre reduced form y IV.

### Lo que no debe ir al centro del paper

- el event study dinamico por ola alrededor de elegibilidad: numericamente inestable;
- el event-study mensual en bins: usable como validacion grafica del salto en jubilacion;
- el within-person 2SLS: no tiene una inferencia limpia todavia;
- el outcome `paid_work_last4w` como variable principal: depende demasiado del flujo de cuestionario.

### Lo que sigue abierto

- heterogeneidad por trayectoria laboral;
- heterogeneidad por educacion y salud previa;
- mejor codificacion legal de las reformas, especialmente en Espana.

## Conclusion operativa

La version defendible del proyecto es esta:

1. la elegibilidad legal a jubilacion si mueve el retiro;
2. el efecto medio de ese cambio sobre salud y bienestar no es claramente negativo;
3. la contribucion de fondo esta en entender la heterogeneidad por trayectoria laboral, no en forzar una narrativa de dano medio.

Ese es el producto final mas solido para una conferencia y, con una buena capa de robustez adicional, tambien para un paper de revista fuerte.
