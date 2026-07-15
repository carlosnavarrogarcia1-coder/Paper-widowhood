# Resultados de exploracion inicial

## Archivos

Las tablas estan en:

- `Nueva carpeta/output/exploracion/sample_by_wave.csv`
- `Nueva carpeta/output/exploracion/proximity_distribution.csv`
- `Nueva carpeta/output/exploracion/event_counts_by_country_regime.csv`
- `Nueva carpeta/output/exploracion/interval_change_summary.csv`
- `Nueva carpeta/output/exploracion/interval_balance_prev_close_child.csv`
- `Nueva carpeta/output/exploracion/twfe_loss_close_child.csv`

El script reproducible es:

- `scripts/explorar_share.py`

## Cobertura y outcomes

El outcome de cuidados formales en casa (`formal_home_care`) es comparable sobre todo desde `w6`:

- `w6`: 8,3%
- `w8`: 8,3%
- `w9`: 7,6%

En `w4`, el panel analitico no tiene una medida comparable de home care formal; solo se observa bien residencia/nursing home. Por eso, el evento `w4->w6` no debe usarse como si tuviera una medicion previa comparable del outcome principal.

## Tratamiento de proximidad familiar

La variable de proximidad a hijos funciona razonablemente en `w4`, `w6`, `w8` y `w9`.

Definicion usada:

- Hijo cercano: al menos un hijo a 25 km o menos.
- Evento: pasar de tener al menos un hijo cercano a no tener ninguno.

Eventos detectados:

- `w6`: 1.292
- `w8`: 193
- `w9`: 1.809

El evento de `w8` es pequeno. La mayor parte de la variacion util viene de `w6` y `w9`, pero `w6` tiene el problema de no tener pre-outcome comparable en home care.

## Cambios entre olas comparables

Para intervalos con outcome comparable:

- `w6->w8`
- `w8->w9`

Entre quienes pierden un hijo cercano:

- `w6->w8`: el uso de home care sube aproximadamente 3,5 puntos porcentuales.
- `w8->w9`: el uso de home care sube aproximadamente 2,1 puntos porcentuales.

Pero quienes mantienen hijo cercano tambien aumentan:

- `w6->w8`: +3,7 puntos.
- `w8->w9`: +1,5 puntos.

Conclusion: descriptivamente no aparece un salto claro de cuidados formales justo al perder proximidad familiar.

## Balance previo

Entre personas que tenian un hijo cercano en la ola anterior, quienes luego lo pierden parten de:

- menor uso previo de cuidados formales;
- menor ADL/IADL previo;
- menor edad media;
- mayor probabilidad de convivir con pareja.

Ejemplo `w8->w9`:

- Home care previo:
  - mantienen hijo cercano: 6,8%
  - pierden hijo cercano: 4,5%
- ADL previo:
  - mantienen hijo cercano: 0,21
  - pierden hijo cercano: 0,15
- Edad previa:
  - mantienen hijo cercano: 69,0
  - pierden hijo cercano: 66,8

Esto sugiere seleccion: la perdida de proximidad familiar no esta ocurriendo en una poblacion inicialmente mas dependiente, sino en una relativamente menos vulnerable.

## Primera estimacion TWFE

Modelo:

```text
outcome_it = persona_FE + ola_FE + post_perdida_hijo_cercano_it + controles_it + error_it
```

Controles:

- edad
- tamano del hogar
- pareja en el hogar
- ADL
- IADL

Resultado usando todos los eventos:

- `formal_home_care`: +0,76 puntos porcentuales.
- `any_formal_care`: +0,68 puntos porcentuales.

Resultado restringiendo a eventos con pre-outcome comparable (`w8` y `w9`, excluyendo eventos iniciales en `w6`):

- `formal_home_care`: -2,55 puntos porcentuales.
- `any_formal_care`: -2,66 puntos porcentuales.

Conclusion: el resultado positivo inicial no es robusto. Parece depender de incluir eventos de `w6`, donde falta una medicion previa comparable del outcome principal.

## Implicacion para la estrategia

La idea de investigacion sigue siendo viable, pero el tratamiento "perdida de hijo cercano" no debe ser la unica estrategia sin depuracion adicional.

Siguientes pasos recomendados:

1. Probar umbrales alternativos de proximidad:
   - perder hijo en el hogar;
   - perder hijo a menos de 5 km;
   - pasar a que el hijo mas cercano viva a mas de 100 km.
2. Explorar el margen de apoyo informal recibido desde hijos, no solo distancia geografica.
3. Separar cambios por mudanza del hijo vs cambios por mudanza del entrevistado si SHARE permite identificarlo.
4. Considerar como outcome principal `nursing_home_12m` o `any_formal_care`, pero cuidando comparabilidad entre olas.
5. Montar una especificacion de cambios (`Delta Y`) entre olas comparables antes de volver al event study dinamico.

## Exploracion de tratamientos alternativos

Se probaron cuatro definiciones entre olas comparables (`w6->w8` y `w8->w9`):

- `lost_same_household`: el entrevistado tenia un hijo en el hogar y deja de tenerlo.
- `lost_close_5km`: pasa de tener algun hijo a menos de 5 km a no tener ninguno.
- `lost_close_25km`: pasa de tener algun hijo a menos de 25 km a no tener ninguno.
- `nearest_moves_100km_plus`: pasa de tener el hijo mas cercano a menos de 100 km a tenerlo a 100 km o mas.

Tabla producida:

- `Nueva carpeta/output/exploracion/alternative_treatment_change_summary.csv`

La definicion mas prometedora es `lost_same_household`.

Efecto descriptivo en cambios de home care frente al grupo que mantiene hijo conviviente:

- `w6->w8`: +0,81 puntos porcentuales.
- `w8->w9`: +0,29 puntos porcentuales.

Las definiciones de perdida de proximidad a 5 km o 25 km no muestran una senal estable. La transicion a 100 km o mas tampoco es robusta y tiene menor tamano muestral.

## Heterogeneidad institucional inicial

Para `lost_same_household`, se genero:

- `Nueva carpeta/output/exploracion/lost_same_household_by_regime.csv`

El patron por regimen de bienestar es mas coherente con la hipotesis:

- Continental:
  - `w6->w8`: +1,78 puntos.
  - `w8->w9`: +1,25 puntos.
- Mediterraneo:
  - `w6->w8`: +1,25 puntos.
  - `w8->w9`: +4,63 puntos.
- Nordico:
  - `w6->w8`: -2,57 puntos.
  - `w8->w9`: -5,03 puntos.
- Oriental:
  - `w6->w8`: -0,14 puntos.
  - `w8->w9`: -0,67 puntos.

Lectura provisional:

La sustitucion familia-Estado parece mas visible cuando se pierde convivencia con un hijo, especialmente en paises continentales y mediterraneos. En los nordicos no aparece la misma sustitucion; esto puede ser consistente con un sistema donde el acceso a cuidados formales depende menos de la disponibilidad familiar inmediata. Hay que tratar esta lectura con cautela porque aun no controla por composicion ni por shocks simultaneos de salud.

Nueva direccion recomendada:

> Usar como tratamiento principal la perdida de convivencia con hijos, y mantener la perdida de proximidad geografica como analisis secundario o mecanismo.

