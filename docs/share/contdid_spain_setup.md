# contdid setup for Spain

This project can be translated into the continuous-treatment DiD framework implemented in `contdid`.

## Mapping

- `id` = person id (`mergeid`)
- `time` = survey year
- `G` = first calendar year in which the person is exposed to the reform regime
- `D` = reform intensity assigned to that person, measured as the statutory delay in years

## Construction

For each Spanish person:

- if the cohort turns 65 before 2013, set `G = 0` and `D = 0`
- otherwise set `G = birth_year + 65`
- set `D` equal to the statutory delay in that calendar year, in years

This makes `D` time-invariant by person, which is the requirement of `contdid`.

## Main estimation

The main estimand is a dose-response slope:

```r
cont_did(
  yname = "eurod",
  dname = "D",
  gname = "G",
  tname = "time",
  idname = "id",
  target_parameter = "slope",
  aggregation = "dose",
  treatment_type = "continuous",
  control_group = "notyettreated",
  allow_unbalanced_panel = TRUE,
  weightsname = "dw"
)
```

## Event-study version

For the dynamic figure:

```r
cont_did(
  yname = "eurod",
  dname = "D",
  gname = "G",
  tname = "time",
  idname = "id",
  target_parameter = "level",
  aggregation = "eventstudy",
  treatment_type = "continuous",
  control_group = "notyettreated",
  allow_unbalanced_panel = TRUE,
  weightsname = "dw"
)
```

## Important limitation

`contdid` currently does **not** support `xformula`, so the model is unadjusted beyond the design structure itself.

That is fine as a robustness / alternative estimator, but it should not replace the flexible FE specifications already in the paper.
