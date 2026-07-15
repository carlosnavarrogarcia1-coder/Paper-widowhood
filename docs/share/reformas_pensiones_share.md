# Reformas de pensiones explotables con SHARE

## Objetivo

Este memo convierte la idea de reformas heterogeneas en una estrategia empirica manejable. La unidad no debe ser "pais tratado", sino una regla asignable a individuos:

```text
eligible_age_it = f(pais, fecha_nacimiento, sexo, historia contributiva aproximada, ano)
```

La base operativa esta en `docs/reformas_pensiones_share_screening.csv`. Es una tabla de cribado, no todavia una base legal definitiva.

## Fuentes marco

Fuentes comparadas que conviene usar como columna vertebral:

- European Commission, PENSREF: base para rastrear reformas legisladas de pensiones en Estados miembros. Requiere EU Login, pero es la fuente natural para la codificacion final.
- European Commission / Social Protection Committee, Pension Adequacy Report 2024, volumen II: perfiles pais con descripcion institucional.
- OECD, Pensions at a Glance 2023/2025: reglas comparables de edad normal, edad anticipada y reformas recientes.
- MISSOC: tablas comparadas de proteccion social europeas.
- Social Security Programs Throughout the World: contraste historico cuando falte detalle nacional.
- Legislacion o administraciones nacionales para validar fechas de nacimiento, meses de transicion y excepciones.

## Paises detectados en el panel local

En `Nueva carpeta/output/share_panel_interviewed.csv` aparecen estos codigos SHARE:

11 Austria, 12 Alemania, 13 Suecia, 14 Paises Bajos, 15 Espana, 16 Italia, 17 Francia, 18 Dinamarca, 19 Grecia, 20 Suiza, 23 Belgica, 25 Israel, 28 Republica Checa, 29 Polonia, 30 Irlanda, 31 Luxemburgo, 32 Hungria, 33 Portugal, 34 Eslovenia, 35 Estonia, 47 Croacia, 48 Lituania, 51 Bulgaria, 53 Chipre, 55 Finlandia, 57 Letonia, 59 Malta, 61 Eslovaquia y 63 Rumania.

Los codigos 61 y 63 quedan marcados para validacion de mapeo antes de usarlos en estimaciones.

## Priorizacion inicial

### Candidatos de primer nivel

Estos son los mas prometedores para un paper causal fuerte:

1. Alemania: aumento de edad normal 65 a 67, cohortes 1947-1963.
2. Francia: reforma 2010, aumento de edad minima 60 a 62 y tasa plena 65 a 67, cohortes 1951-1955.
3. Espana: reforma 2011 efectiva desde 2013, aumento gradual 65 a 67 y endurecimiento de anticipada.
4. Italia: reforma Fornero 2011, shock fuerte y rapido sobre elegibilidad.
5. Polonia: aumento gradual a 67 y reversa de 2017 a 60 mujeres / 65 hombres.
6. Paises Bajos: aumento de edad AOW 65 a 67 y vinculo con esperanza de vida.
7. Finlandia: reforma 2017, aumento gradual de la edad minima por cohorte.

### Candidatos de segundo nivel

Utiles, pero requieren mas codificacion o tienen menos poder:

- Austria y Suiza: reformas de edad femenina, probablemente mejores para futuras olas o submuestras de mujeres.
- Dinamarca: interesante por vinculacion con esperanza de vida y edad publica, pero exige codificar `efterlon`.
- Hungria, Republica Checa, Estonia, Letonia, Lituania, Bulgaria y Croacia: mucha variacion de cohortes y genero, pero con reglas transicionales mas finas y muestras mas tardias en SHARE.
- Belgica: la edad legal cambia fuerte en 2025/2030; para rel9 sirve mas la jubilacion anticipada que la edad estatutaria.
- Grecia y Portugal: institucionalmente relevantes, pero Grecia esta muy contaminada por la crisis macro y Portugal tiene cobertura irregular en olas regulares.

## Diseno recomendado

La primera especificacion deberia construirse como `eligibility IV/event study`:

```text
Retired_it = alpha_i + delta_country_age_year + beta Eligible_it + X_it + e_it
Y_it       = alpha_i + delta_country_age_year + gamma Retired_hat_it + X_it + u_it
```

Donde `Eligible_it` se calcula con reglas legales, no con la edad observada de retiro. La primera etapa mide si la reforma desplaza jubilacion/empleo; la segunda estima efectos sobre salud, renta, bienestar, cuidados y apoyo familiar.

Para el paper principal conviene no mezclar todo. La opcion mas limpia es un diseno apilado:

```text
stack = pais-reforma
comparar cohortes cercanas afectadas/no afectadas dentro de cada pais-reforma
incluir efectos fijos persona, pais x ola, edad flexible y cohorte local
agregar por stack con ponderacion transparente
```

## Variables SHARE necesarias

Ya hay panel base y analitico para cuidados familiares. Para reformas de pensiones faltaria anadir:

- fecha o ano/mes de nacimiento si esta disponible;
- edad exacta en entrevista;
- sexo;
- pais;
- situacion laboral;
- jubilado / recibe pension;
- fecha/edad de jubilacion si existe en `ep` o variables generadas;
- job episodes para aproximar anos cotizados;
- educacion, ocupacion y trabajo fisico/cognitivo si se busca heterogeneidad;
- salud: `sphus`, ADL, IADL, enfermedades cronicas, EURO-D;
- renta/riqueza/pensiones si los modulos economicos estan incorporados.

## Siguiente paso tecnico

1. Validar el mapeo de paises y olas reales por pais, sin limitar a las primeras filas del CSV.
2. Extraer del panel variables de edad, sexo, empleo y jubilacion.
3. Crear un archivo `retirement_rules_country_cohort.csv` solo para 3-5 reformas piloto.
4. Empezar por Alemania, Francia, Espana, Polonia y Paises Bajos.
5. Estimar primeras etapas simples: elegibilidad legal -> retiro/empleo.

Archivos auxiliares ya generados:

- `Nueva carpeta/output/share_country_wave_counts.csv`: entrevistas por pais y ola.
- `Nueva carpeta/output/share_retirement_reform_age_window_counts.csv`: conteos en edades 55-70 y 58-67 para paises piloto.

## Nota de cautela

El CSV actual etiqueta prioridades, no identifica todavia causalidad. La identificacion fuerte aparecera solo donde podamos asignar tratamiento por fecha de nacimiento, sexo y reglas transitorias verificadas. Las reformas basadas en historial contributivo son potentes, pero solo si SHARE permite aproximar razonablemente anos cotizados.
