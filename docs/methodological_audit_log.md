# SOEP Widowhood Study - Methodological Audit Log

Date: 2026-07-05

## Scope

This folder stores the new SOEP-based widowhood study. The source SOEP files remain in `C:\Users\carlo\Desktop\older workers paper\SOEP V41\extracted\CSV\soepdata`; this project folder stores only scripts, derived tables, figures, and documentation.

## Event Construction

The survivor is linked to the partner observed before death using `pgen.pgpartnr`. The partner's death year is taken from `ppathl.todjahr`. The survivor is then followed in all available person-years from `pgen`.

Current sample restriction: age 50-95.

## Variable Audit Corrections

The first exploratory run contained two variable-mapping errors. These have been corrected in `SOEP/scripts/soep_widowhood_event_study.py`.

1. Household income:
   - Incorrect exploratory variable: `pequiv.d11101`.
   - SOEP label: age of individual.
   - Corrected variable: `pequiv.i11102`, HH Post-Government Income.

2. Self-rated health:
   - Incorrect exploratory variable: `pl.plh0173`.
   - SOEP label: satisfaction with work.
   - Corrected variable: `pl.ple0008`, Current Health.
   - Coding: 1 very good, 2 good, 3 satisfactory, 4 poor, 5 bad; `self_rated_health_good=1` for values 1-2.

Negative SOEP missing codes are now set to missing for the constructed outcomes.

Variable mapping is stored in `SOEP/tables/soep_widowhood_variable_audit.csv`.

## Current Support

SOEP provides substantially stronger event-time support than SHARE for annual outcomes:

```
t=-1: 2703 persons
t= 0: 2087 persons
t=+1: 1963 persons
t=+2: 1792 persons
t=+3: 1616 persons
```

This resolves the main SHARE vulnerability around interpreting `t=+1` and `t=+2` as event time in a nonannual panel, at least for outcomes observed annually.

## Outcome Periodicity

SF-12 health outcomes are not annual across the full panel. They are observed in 14 years between 2002 and 2024:

`2002 2004 2006 2008 2010 2012 2014 2016 2017 2018 2020 2022 2023 2024`

Therefore, using `t=-1` as the reference for SF-12 is not reliable for all contrasts. In paired comparisons, `t=-1` to `t=0` has only 3 persons for SF-12. The correct diagnostic approach is to use periodicity-compatible comparisons such as `t=-2` to `t=0/+2/+4` and `t=-1` to `t=+1/+3/+5`.

Sensitivity output: `SOEP/tables/soep_widowhood_health_periodicity_sensitivity.csv`.

## Current Substantive Signals

These are not yet final paper estimates, but the corrected diagnostics suggest:

- Widow/orphan pension strongly validates the event construction: about +45 pp at `t=0`, +72 pp at `t=+1/+2`.
- Household post-government income falls sharply at widowhood: about -0.59 log points at `t=0`, partially recovering to about -0.32 log points at `t=+1/+2`.
- Health satisfaction falls modestly at `t=0`, then mostly recovers.
- Self-rated good health changes little.
- SF-12 mental health falls sharply in the event year in the `t=-2` to `t=0` paired comparison, but largely recovers by `t=+2`.
- SF-12 physical health/functioning should not be interpreted from the first FE event-study output; periodicity-compatible paired comparisons suggest gradual deterioration after widowhood.

## Methodological Status

The SOEP design is promising, but the study is not yet ready for paper-level claims. Annual outcomes can be handled cleanly with `t=-1` as reference. SF-12 outcomes need a separate design or explicitly biennial-compatible event-time specification.

Immediate next steps:

1. Split outcomes into annual and nonannual modules.
2. Estimate annual outcomes with the current event-study design.
3. Re-estimate SF-12 outcomes with a periodicity-compatible reference/event-time design.
4. Add formal pretrend tests separately by module.
5. Decide whether the paper's main contribution should be economic adaptation, health satisfaction, mental health dynamics, or a multidomain widowhood profile.
