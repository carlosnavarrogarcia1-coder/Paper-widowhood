# IV de jubilacion sobre salud en SHARE

## Especificacion

Se estimo un 2SLS lineal con:

```text
Retired_it = pi * EligibleLegal_it + FE edad + FE ola + FE cohorte + u_it
Health_it  = beta * Retired_hat_it + FE edad + FE ola + FE cohorte + e_it
```

El instrumento es `eligible_legal`, construido por pais y cohorte. La variable endogena es `retired`.

## Muestra

Paises:

- Alemania
- Espana
- Francia

Edades:

- 58 a 67.

Outcomes:

- `sphus`
- `adl`
- `iadl`
- `eurod`
- `casp`
- `loneliness`

## Primer estadio

La elegibilidad legal sigue siendo fuerte:

| Pais | Coef. `eligible_legal -> retired` | EE | F |
|---|---:|---:|---:|
| Alemania | 0,149 | 0,035 | 18,2 |
| Espana | 0,245 | 0,051 | 23,2 |
| Francia | 0,250 | 0,027 | 83,0 |

Interpretacion:

- El instrumento es relevante en los tres paises.
- Francia sigue siendo el caso mas fuerte.
- España, ya corregida por carrera larga, tiene un primer estadio comparable al frances.

## 2SLS: salud y bienestar

Efectos de `retired` instrumentado por elegibilidad legal:

### Alemania

- `sphus`: -0,195
- `adl`: -0,625
- `iadl`: -0,678
- `eurod`: -1,471
- `casp`: 9,969
- `loneliness`: 0,828

### Espana

- `sphus`: 0,576
- `adl`: -0,131
- `iadl`: -0,390
- `eurod`: -1,980
- `casp`: 6,170
- `loneliness`: 0,349

### Francia

- `sphus`: 0,444
- `adl`: -0,166
- `iadl`: -0,044
- `eurod`: 0,161
- `casp`: 2,062
- `loneliness`: 0,056

## Lectura prudente

No aparece un deterioro claro y robusto de salud al instrumentar jubilacion por elegibilidad legal. Los signos son mixtos:

- `ADL` e `IADL` tienden a mejorar o bajar.
- `EURO-D` mejora en Alemania y Espana, pero no claramente en Francia.
- `CASP` sube bastante en Alemania y Espana, y positivamente en Francia.

Esto no debe leerse como efecto causal final definitivo. Es un resultado preliminar con:

- regresion lineal;
- FE de edad, ola y cohorte;
- sin un modelo todavía más refinado por países o transiciones exactas.

## Qué aporta este paso

1. El diseño IV ya funciona técnicamente.
2. La elegibilidad legal es un instrumento fuerte.
3. El paso siguiente lógico es heterogeneidad en el 2SLS:
   - baja educación;
   - carrera manual;
   - mala salud previa;
   - baja riqueza.

## Conclusión provisional

La historia empírica hasta ahora es:

> Las reformas de edad legal mueven jubilacion con fuerza en Francia, Espana y Alemania. Cuando se instrumenta jubilacion por elegibilidad legal, no se observa un deterioro medio claro de salud en el corto plazo.

La pregunta relevante ya no es si el instrumento funciona, sino si el efecto de la jubilacion cambia por tipo de carrera laboral y salud previa.
