# SHARE Code

Scripts for the SHARE-based widowhood study.

## Main Workflow

- `consolidar_share_panel.py`: consolidates the SHARE panel.
- `construir_panel_analitico_share.py`: builds the analytic panel.
- `widowhood_event_study_share.py`: estimates the main widowhood event-study models.
- `widowhood_stacked_did.py`: runs stacked difference-in-differences specifications.
- `widowhood_sa_cs_estimators.py`: runs Sun-Abraham and related staggered-adoption estimators.
- `build_widowhood_paper_draft.py`: builds the compact paper draft.
- `build_widowhood_full_paper_html.py`: builds the fuller paper-style HTML document.

## Heterogeneity and Extensions

- `widowhood_region_heterogeneity.py`: regional and family-context heterogeneity.
- `widowhood_wealth_heterogeneity.py`: wealth heterogeneity.
- `widowhood_children_heterogeneity.py`: children and family-network heterogeneity.
- `widowhood_partner_health_heterogeneity.py`: heterogeneity by prior spouse health.
- `build_widowhood_anticipability_table.py`: table for anticipability/prior-spouse-health classification.

## Notes

This folder is specific to SHARE. SOEP scripts are kept separately in `../soep/`.
