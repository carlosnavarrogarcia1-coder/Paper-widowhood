# Version de conferencia: que presentar y que no

## Punto de partida

El resultado mas defendible no es el 2SLS final que intentamos primero, sino una historia en dos capas:

1. Las reformas de edad legal mueven jubilacion de forma fuerte.
2. Los efectos reducidos sobre salud y bienestar son pequenos o mixtos.

Eso es mucho mas facil de defender ante peers que una segunda etapa IV con varianza inestable.

## Escalas de salud

Conviene fijar la direccion antes de hablar de signos:

- `sphus`: salud autopercibida, valores mas bajos indican mejor salud.
- `adl` e `iadl`: mas alto = mas limitaciones, peor salud funcional.
- `eurod`: mas alto = mas depresion.
- `casp`: mas alto = mejor calidad de vida.
- `loneliness`: mas alto = mas soledad.

## Que si presentaria

### 1. Primera etapa

Usaria la tabla de [resultados de primera etapa](</C:/Users/carlo/Desktop/estudio vejez-cambios sociales/Nueva carpeta/output/retirement_first_stage_de_es_fr_results.csv>) como figura o tabla principal:

- Alemania: `eligible_legal -> retired = 0.145`
- Espana: `0.231` tras corregir carrera larga
- Francia: `0.238`

Mensaje:

> La elegibilidad legal tiene efecto real sobre el momento de jubilacion.

### 2. Efectos reducidos

Usaria [retirement_health_reduced_form_de_es_fr_results.csv](</C:/Users/carlo/Desktop/estudio vejez-cambios sociales/Nueva carpeta/output/retirement_health_reduced_form_de_es_fr_results.csv>).

Mensaje:

> No aparece un deterioro medio robusto de salud al cruzar la elegibilidad legal.

### 3. Espana con carrera larga

Este es un punto clave de credibilidad institucional:

- sin job episodes, Espana queda demasiado tosca;
- con job episodes y tabla anual exacta, la primera etapa espanola queda fuerte: 0,231.

Mensaje:

> La regla espanola requiere historial laboral aproximado para no subestimar el tratamiento.

### 4. Event-study mensual

Usaria [eligibility_month_event_study_results.csv](</C:/Users/carlo/Desktop/estudio vejez-cambios sociales/Nueva carpeta/output/eligibility_month_event_study_results.csv>) como validacion grafica.

Con referencia en 12 a 7 meses antes de elegibilidad, el coeficiente sobre `retired` entre 13 y 24 meses despues es:

- Alemania: +0,286.
- Espana: +0,493.
- Francia: +0,322.

## Que dejaria fuera del main talk

### 1. El event study dinamico por ola

El intento de event study alrededor de la primera elegibilidad genera coeficientes numericamente inestables. No lo llevaria a conferencia tal como esta.

### 2. La segunda etapa IV actual como resultado central

La segunda etapa cambia de escala y signo por pais de forma demasiado desigual y la inferencia no esta suficientemente cerrada. Puede ir al apendice o como exploracion, no como argumento principal.

### 3. Las interacciones demasiado granulares

No llevaria 10 heterogeneidades distintas. En conferencia, mejor dos o tres:

- baja educacion;
- carrera manual o fisica;
- mala salud inicial.

## Narrativa recomendada

La frase central deberia ser:

> Las reformas que retrasan la jubilacion cambian con fuerza el momento de salida del mercado laboral, pero no vemos un deterioro medio claro de salud en el corto plazo en Francia, Espana y Alemania. La heterogeneidad por trayectoria laboral sigue siendo la pregunta abierta.

## Estructura de slides

1. Contexto institucional y pregunta.
2. Construccion de elegibilidad legal.
3. Primera etapa.
4. Event-study mensual alrededor de elegibilidad.
5. Efectos reducidos sobre salud.
6. Espana: correccion por carrera larga.
7. Heterogeneidad simple.
8. Que queda para la siguiente iteracion.
