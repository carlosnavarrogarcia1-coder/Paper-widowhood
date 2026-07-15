# Pitch de paper

## Titulo provisional

**Retirement-age reforms, eligibility, and ageing outcomes in Europe: causal evidence from SHARE**

## Pregunta

Que ocurre con la jubilacion, la salud y el bienestar cuando las reformas legales retrasan la edad de elegibilidad para retirarse?

## Idea central

Las reformas de pensiones no solo cambian normas abstractas. Cambian el momento en que una persona pasa a ser elegible para jubilarse. SHARE permite explotar esa variacion legal entre paises, cohortes y anos de entrevista.

La version final del proyecto usa tres casos principales:

- Francia
- Espana
- Alemania

Espana requiere una codificacion adicional porque la reforma tiene una excepcion por carrera larga. Esa excepcion se aproxima con `gv_job_episodes_panel`.

## Identificacion

La variable clave es `eligible_legal`, construida por:

- pais
- cohorte de nacimiento
- sexo cuando aplica
- ano de entrevista
- y, en Espana, carrera laboral aproximada

La estrategia principal es:

```text
eligible_legal -> retired -> health / wellbeing
```

Se estiman tres capas:

1. Primera etapa: `eligible_legal` sobre `retired`.
2. Efectos reducidos: `eligible_legal` sobre salud y bienestar.
3. IV como respaldo: `retired` instrumentado por `eligible_legal`.

## Resultados ya observados

Hasta ahora, la evidencia preliminar es:

- la elegibilidad legal mueve la jubilacion con fuerza en los tres paises;
- Francia y Espana tienen primera etapa especialmente fuerte;
- Alemania tambien responde, aunque algo menos;
- los efectos medios sobre salud no muestran un deterioro claro y robusto;
- la heterogeneidad por trayectoria laboral sigue siendo la pregunta abierta.

## Contribucion

El aporte no es decir que las reformas “hacen daño” o “no hacen daño” en promedio.

El aporte es:

> las reformas de edad legal cambian de forma clara el retiro, pero los efectos medios sobre salud y bienestar son pequenos; la parte sustantiva esta en entender que trayectorias laborales absorben mejor o peor el cambio institucional.

## Por que importa

Esto conecta tres cosas que suelen ir separadas:

- instituciones de pensiones;
- envejecimiento y salud;
- desigualdad por trayectoria laboral.

## Muestra y outcomes

Muestra de trabajo:

- personas de 58 a 67 anos;
- olas regulares SHARE disponibles;
- Francia, Espana y Alemania como casos centrales.

Outcomes principales:

- `retired`
- `sphus`
- `adl`
- `iadl`
- `eurod`
- `casp`
- `loneliness`

## Estructura final del paper

1. Contexto institucional y reformas.
2. Construccion de elegibilidad legal.
3. Primera etapa sobre jubilacion.
4. Efectos reducidos sobre salud y bienestar.
5. Espana con correccion por carrera larga.
6. Heterogeneidad por educacion, salud previa y carrera laboral.
7. Robustez.

## Mensaje para conferencia

El mensaje defendible es simple:

> Las reformas de edad legal retrasan la jubilacion con fuerza, pero no generan un deterioro medio claro de salud en el corto plazo en Francia, Espana y Alemania. El margen relevante para la politica publica esta en la heterogeneidad.
