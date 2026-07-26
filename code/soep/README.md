# SOEP Code

Scripts for the SOEP-based widowhood study.

## Main Workflow

- `soep_widowhood_event_study.py`: builds the SOEP widowhood panel and estimates the first event-study specifications.
- `soep_sun_abraham_never_treated.py`: runs Sun-Abraham estimators with never-treated controls.
- `plot_event_time_wellbeing.py`: builds event-time and paired-change wellbeing figures.

## Diagnostics and Audits

- `soep_audit_diagnostics.py`: raw event-time means and coverage diagnostics.
- `soep_se_diagnostics.py`: standard-error diagnostics.
- `soep_health_periodicity_sensitivity.py`: sensitivity audit for non-annual SF-12 health measures.
- `soep_mental_health_variable_scan.py`: scan of candidate mental-health variables.
- `soep_spouse_health_variable_audit.py`: audit of spouse pre-death health variables.

## Heterogeneity

- `soep_spouse_prior_health_heterogeneity.py`: heterogeneity by spouse prior health.
- `soep_spouse_predeath_health_enhanced_heterogeneity.py`: enhanced heterogeneity using self-rated and SF-12 spouse health measures.

## Notes

This folder is specific to SOEP. SHARE scripts are kept separately in `../share/`.
