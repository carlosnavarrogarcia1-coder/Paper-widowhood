# Robustez en primeras diferencias: jubilacion y salud en SHARE

## Idea

En lugar de usar el nivel de `retired`, se trabaja con cambios entre olas consecutivas:

```text
ΔHealth_it = beta * ΔRetired_it + controls + error_it
```

La lógica es eliminar el fijo individual de forma directa y mirar si cuando una persona pasa a jubilada, cambian sus outcomes en la siguiente comparación observada.

## Resultado resumido

Este chequeo es solo de robustez y no sustituye al 2SLS principal.

### Primer estadio en diferencias

La variación en elegibilidad sigue siendo muy fuerte:

- Alemania: F ≈ 1897
- España: F ≈ 782
- Francia: F ≈ 1183

Eso refleja que, en cambios entre olas, `eligible_legal` sigue moviendo con fuerza el cambio en jubilación.

### Efectos en salud

El patrón no cambia de signo de forma radical respecto al 2SLS principal:

- `ADL` e `IADL` siguen sin mostrar deterioro claro.
- `CASP` continúa positivo en los tres países.
- `EURO-D` y `loneliness` son más inestables y dependen del país.

## Lectura

La robustez en primeras diferencias no apunta a una historia de empeoramiento medio de salud al pasar a jubilación inducida por elegibilidad legal.

## Limitación

La estimación en primeras diferencias todavía es una versión diagnóstica:

- no tiene todavía una inferencia clusterizada completa;
- usa diferencias entre olas observadas, no un calendario armonizado de transición;
- sirve para comprobar estabilidad de signo, no para cerrar el paper.

## Uso en el paper

Debe entrar como robustez, no como especificación principal.
