# ¿Cómo afecta el aumento gradual de la edad legal de jubilación a la salud mental y funcional en España?

## Resumen
Este borrador estudia la reforma gradual de las pensiones en España como fuente de exposición institucional, no como un simple umbral de elegibilidad. La reforma eleva la edad legal de jubilación mes a mes y preserva la exención por carrera larga. Uso SHARE para construir una medida de intensidad de tratamiento, `reform_delay_years`, definida como la edad legal de jubilación en la entrevista relativa a la edad de referencia pre-reforma. La especificación principal es un modelo de panel con efectos fijos de edad, ola y cohorte; además, compruebo robustez con efectos fijos de edad en meses, tendencias específicas por cohorte y controles predeterminados.

La inferencia central no descansa en una comparación binaria entre personas con y sin exención por carrera larga. Ese gráfico queda como diagnóstico exploratorio. Tampoco conviene mezclar el first stage con el modelo de exposición continua: son objetos distintos. El first stage valida que la elegibilidad legal mueve el retiro; la especificación continua estima el efecto medio de una mayor exposición al retraso legal. La lectura más sólida está en `EURO-D` ajustado, donde los pre-trends se aplastan bastante y el post sigue negativo. El encuadre correcto ya no es “salud en abstracto”, sino retraso institucional, expectativas de retiro y bienestar mental.

## 1. Pregunta de investigación
¿El aumento gradual de la edad legal de jubilación en España afecta a la salud y al bienestar en edades avanzadas?

## 2. Estrategia de identificación
La reforma no introduce una ruptura brusca en una edad concreta. Introduce un retraso institucional gradual en el acceso legal a la jubilación, de modo que la exposición al tratamiento es la intensidad de reforma. El estimando principal no es un salto limpio en un umbral, sino el efecto marginal de una mayor exposición al retraso legal.

Supuesto identificador:

Condicional en edad, ola, cohorte y controles predeterminados, la variación residual en el retraso legal no está correlacionada con shocks no observados de salud.

Defino:

`reform_delay_years = edad legal de jubilación en la entrevista - edad base pre-reforma`

Para España, la edad base es 65 años. La reforma eleva esa edad gradualmente por año de entrevista, al tiempo que mantiene la exención por carrera larga.

Especificación principal para España:

`Y_it = alpha + beta * reform_delay_years_it + FE edad + FE ola + FE cohorte + error_it`

Robustez:
- efectos fijos de edad en meses
- tendencias específicas por cohorte
- event study por bins de intensidad de reforma
- controles predeterminados

Chequeo visual:
- tendencias residuales por exposición
- diagnóstico exploratorio de parallel trends, no prueba principal del diseño

Especificación conjunta:

`Y_ict = alpha + beta * reform_delay_years_ict + FE edad + FE ola + FE cohorte + FE país + error_ict`

## 3. Datos y resultados
Uso SHARE España como muestra principal y Alemania y Francia como robustez / validez externa.

Resultados:
- `retired`
- `eurod`
- `adl`
- `iadl`
- `sphus`
- `casp`
- `loneliness`

## 4. Resultados principales
### España
Un año adicional de retraso legal se asocia con:

| Resultado | Coef. | EE |
|---|---:|---:|
| retired | -0.305 | 0.030 |
| eurod | 1.106 | 0.179 |
| adl | 0.104 | 0.035 |
| iadl | 0.297 | 0.067 |
| sphus | 0.287 | 0.074 |
| casp | -2.177 | 0.453 |
| loneliness | 0.234 | 0.090 |

### Muestra conjunta
Un año adicional de retraso legal se asocia con:

| Resultado | Coef. | EE |
|---|---:|---:|
| retired | -0.095 | 0.009 |
| eurod | 0.151 | 0.060 |
| adl | 0.024 | 0.012 |
| iadl | 0.047 | 0.017 |
| sphus | 0.043 | 0.026 |
| casp | -0.457 | 0.154 |
| loneliness | 0.006 | 0.035 |

## 5. Interpretación
El patrón es consistente con un retraso en la edad legal de jubilación:

1. cae la jubilación,
2. empeoran los síntomas depresivos,
3. empeora la limitación funcional,
4. cae CASP,
5. la soledad es comparativamente débil.

La comparación de signos debe hacerse con cuidado:

- `eligibility -> retired` es el first stage y debe ser positivo.
- `reform_delay_years -> retired` es una exposición continua y debe ser negativo.
- `reform_delay_years -> eurod` es el estimando principal.
- el event study ajustado de `EURO-D` es la evidencia más creíble.

España sola ofrece la señal más clara, por lo que debe ser el caso principal. Alemania y Francia funcionan mejor como apoyo de validez externa y robustez.

## 6. Robustez metodológica
Las comprobaciones más informativas son:

- robustez a `FE edad` frente a `FE edad en meses`
- tendencias específicas por cohorte
- controles predeterminados: sexo, riqueza, educación, historial ocupacional
- comparación de España sola frente a la muestra conjunta
- event study por bins de intensidad de reforma
- diagnóstico exploratorio de tendencias paralelas, sin convertirlo en la pieza central de la identificación

## 6.1 Balance por exposici?n
Comparo personas nunca expuestas al retraso legal frente a personas alguna vez expuestas. La comparaci?n es descriptiva y usa la primera observaci?n por persona en Espa?a.

## 6.2 Placebos y pretrends
Los placebos desplazan 24 meses el umbral verdadero. Sirven para leer la sensibilidad del resultado al punto de corte; no sustituyen la especificaci?n principal de exposici?n continua.

El mensaje importante es doble:
- el retiro sigue respondiendo a placebos, lo que confirma que la transici?n laboral alrededor de la jubilaci?n es gradual;
- EURO-D es m?s inestable bajo placebos y gana credibilidad cuando se ajusta por controles predeterminados.


## 6.3 Lectura de las comprobaciones
Estas comprobaciones no destruyen el dise?o, pero s? descartan una lectura demasiado fuerte como si hubiera un corte limpio. El balance muestra desbalances moderados en edad y sexo, pero diferencias peque?as en educaci?n, renta y riqueza. Los placebos confirman que el retiro responde de forma gradual alrededor de la jubilaci?n, lo que es coherente con planificaci?n y no con un umbral sharp. Los pretrends de EURO-D se aten?an de forma clara cuando se a?aden controles predeterminados, por lo que la versi?n ajustada debe llevar el peso principal de la inferencia.

Conclusi?n pr?ctica: el paper se mantiene si se presenta como exposici?n gradual a la reforma, con EURO-D ajustado como evidencia principal y los resultados funcionales como secundarios. Lo que no se sostiene es una narrativa de discontinuidad perfecta o parallel trends limpios en todas las especificaciones.


## 6.4 Heterogeneidad por sexo
La composici?n por sexo es suficientemente distinta como para tratarla como heterogeneidad sustantiva, no como una nota al pie. En Espa?a, la exposici?n continua al retraso legal se asocia con una ca?da m?s fuerte en el retiro entre mujeres, mientras que la se?al mental de EURO-D es m?s clara entre hombres. Esto refuerza la idea de que el mecanismo no es uniforme y que el promedio oculta trayectorias distintas por g?nero. La interpretaci?n m?s razonable es que la reforma reordena expectativas y m?rgenes de salida de forma distinta seg?n trayectoria laboral y rol de g?nero.
La conclusión metodológica es que el paper se apoya mejor en una exposición gradual a la reforma que en una separación binaria entre grupos con y sin exención por carrera larga.

## 7. Orden del manuscrito
1. Introducción
2. Contexto institucional y calendario de reforma
3. Datos
4. Estrategia empírica
5. Resultados
6. Robustez y heterogeneidad
7. Conclusión

## 8. Figuras y tablas
Figuras principales:
- calendario de la reforma española
- event study de la intensidad de reforma en España
- bins de exposición para la salud en España

Tablas principales:
- descripción de la muestra
- regresiones principales para España
- robustez con controles de edad
- robustez conjunta
- heterogeneidad por país en apéndice
