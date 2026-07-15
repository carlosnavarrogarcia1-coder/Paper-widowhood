# Plan empirico SHARE

## Pregunta principal

La pregunta debe quedar estrecha y estimable:

> La perdida de disponibilidad de apoyo familiar cercano aumenta el uso de cuidados formales entre personas mayores en Europa?

La dimension institucional entra como heterogeneidad:

> El efecto es menor en paises con sistemas publicos de cuidados mas desarrollados y mayor en contextos familistas?

## Muestra de trabajo

Archivo base actual:

- `Nueva carpeta/output/share_panel_interviewed.parquet`
- Clave: `mergeid` + `wave`
- Observaciones entrevistadas: 616.415 persona-ola
- Olas disponibles en los ZIP: 1, 2, 3, 4, 6, 7, 8 y 9
- Olas COVID (`w8ca`, `w9ca`) existen en el panel CV global, pero no hay ZIP especifico en la carpeta para anadir modulos sustantivos.

Muestra recomendada para el primer analisis:

- Personas de 50+ entrevistadas en al menos dos olas.
- Olas regulares, excluyendo `w8ca` y `w9ca` en la especificacion principal.
- Personas con al menos un hijo observado en SHARE.
- Mantener paises con informacion suficiente en el modulo de hijos y cuidados.

## Tratamiento

Tratamiento principal recomendado:

> Aumento de distancia geografica respecto a los hijos, medido como perdida de hijos cercanos o transicion a que ningun hijo viva cerca.

Motivo: es mas estructural que la frecuencia de contacto y menos directamente determinado por la salud inmediata del entrevistado que el uso de ayuda.

Definicion operativa inicial:

- Construir, por persona-ola, indicadores desde `gv_children` o modulo `ch`:
  - numero de hijos vivos
  - numero de hijos que viven en el hogar
  - numero de hijos que viven cerca
  - distancia minima a un hijo
  - frecuencia maxima de contacto
- Evento principal:
  - `event_i,t = 1` si la persona pasa de tener al menos un hijo cercano en `t-1` a no tener ningun hijo cercano en `t`.
- Tiempo relativo:
  - `event_time = wave_order - wave_order_event`
  - Ventana inicial: `[-3, +3]`, agrupando colas.

Definiciones alternativas para robustez:

- Aumento de distancia minima al hijo mas cercano.
- Reduccion fuerte de frecuencia de contacto con hijos.
- Viudedad combinada con ausencia de hijos cercanos.
- Vivir solo y no tener hijos cercanos.

## Outcomes

Outcome principal:

- Uso de cuidados formales:
  - ayuda domiciliaria formal
  - asistencia remunerada
  - cuidados institucionales/residenciales si aparece en el modulo

Outcomes secundarios:

- Salud y dependencia:
  - salud autopercibida
  - limitaciones ADL/IADL
  - movilidad
  - enfermedades cronicas
- Bienestar:
  - EURO-D o sintomas depresivos
  - soledad
  - satisfaccion vital

La prioridad es tener un outcome principal binario claro. El resto debe entrar despues, no competir con la pregunta central.

## Modelo base

Especificacion tipo event study:

```text
Y_it = alpha_i + delta_t + sum_{k != -1} beta_k 1[event_time_it = k] + X_it theta + epsilon_it
```

Efectos fijos:

- Persona (`mergeid`)
- Ola o ano de encuesta (`wave` o `survey_year`)
- En extensiones: pais por ola si hay suficiente variacion dentro de pais.

Controles variables en el tiempo:

- edad o grupos de edad
- estado civil / pareja en el hogar
- tamano del hogar
- salud inicial o salud rezagada
- ingresos/riqueza si se incorporan modulos economicos

Errores estandar:

- Cluster a nivel persona.
- Robustez con cluster pais o pais-ola si el tamano lo permite.

## Identificacion

El supuesto clave no es que la mudanza de los hijos sea aleatoria. El supuesto defendible es mas modesto:

> Condicional a efectos fijos individuales, efectos de tiempo y controles, no habia una trayectoria diferencial previa en uso de cuidados formales entre quienes pierden proximidad familiar y el grupo de comparacion.

Pruebas necesarias:

- Graficar coeficientes pre-evento.
- Mostrar balance antes del evento.
- Excluir eventos que ocurren alrededor de viudedad, hospitalizacion o deterioro fuerte de salud.
- Estimar placebo con eventos futuros.

## Heterogeneidad

Primera capa:

- genero
- vive solo antes del evento
- salud inicial alta/baja
- educacion o renta

Segunda capa:

- regimen de bienestar:
  - nordico
  - continental
  - mediterraneo/familista
  - oriental

Esta clasificacion conviene documentarla en una tabla separada y tratarla como aproximacion institucional.

## Tablas y figuras minimas

1. Tabla descriptiva de muestra por ola y pais.
2. Tabla descriptiva tratados vs no tratados antes del evento.
3. Grafico event study para cuidados formales.
4. Tabla de modelo principal.
5. Grafico o tabla de heterogeneidad por regimen de bienestar.
6. Robustez con definiciones alternativas de tratamiento.

## Orden de trabajo

1. Inventariar variables candidatas en `ch`, `gv_children`, `hc`, `ph`, `mh`, `gv_health` y `sn`.
2. Construir un panel analitico persona-ola con las variables minimas.
3. Definir tratamiento principal y revisar cuantos eventos hay.
4. Producir descriptivos por ola/pais.
5. Estimar primer event study.
6. Revisar pre-trends y ajustar muestra/definicion.

## Decision metodologica inicial

Para la primera version empirica, conviene evitar mezclar todos los eventos familiares. La version mas limpia es:

- Tratamiento: perdida de proximidad geografica a hijos.
- Outcome: cuidados formales.
- Muestra: personas 50+ con hijos, olas regulares.
- Heterogeneidad: regimen de bienestar y vivir solo.

## Archivos producidos

Scripts:

- `scripts/inventario_variables_share.py`: genera el inventario de variables candidatas por modulo y ola.
- `scripts/construir_panel_analitico_share.py`: construye el primer panel analitico persona-ola.

Outputs:

- `Nueva carpeta/output/inventario_variables_candidatas.csv`
- `Nueva carpeta/output/share_panel_analitico.parquet`
- `Nueva carpeta/output/share_panel_analitico.csv`
- `Nueva carpeta/output/diagnostico_panel_analitico.csv`

## Codificacion inicial del panel analitico

Tratamiento:

- `has_child_close_25km`: al menos un hijo a 25 km o menos, usando `ch_proximity_1` a `ch_proximity_20`.
- `loss_close_child_event`: transicion desde tener al menos un hijo cercano a no tener ningun hijo cercano.
- `event_time_loss_close_child`: tiempo relativo al primer evento.

Por comparabilidad del modulo de hijos, el evento se define solo en:

- `w4`
- `w6`
- `w8`
- `w9`

La ola `w7` se conserva para outcomes de cuidados y salud cuando existan, pero no se usa para definir el evento principal de proximidad familiar porque su cobertura de `gv_children` es distinta.

Outcomes:

- `formal_home_care`: ayuda formal en casa, combinando variables antiguas `hc032d*` y variables nuevas `hc127d*`.
- `nursing_home_12m`: estancia temporal o permanente en residencia/nursing home durante los ultimos 12 meses.
- `any_formal_care`: union de ayuda formal en casa y residencia/nursing home.

Controles/salud:

- `adl`, `iadl`
- `eurod`, `eurodcat`
- `loneliness`
- `sphus`
- `casp`

Diagnostico actual:

- Personas con primer evento de perdida de hijo cercano: 3.264.
- El outcome `formal_home_care` no esta disponible de forma comparable en `w4`; en esa ola el indicador queda practicamente en cero salvo residencia. Esto debe tratarse en la primera especificacion, probablemente usando `w6`, `w8` y `w9` para el outcome principal de cuidados formales en casa.
