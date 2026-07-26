# Widowhood Research

This repository contains two clearly separated empirical studies on widowhood and ageing:

## Study 1: SHARE

**Data source:** Survey of Health, Ageing and Retirement in Europe (SHARE), 2004-2022.

**Research focus:** Widowhood transitions in ageing Europe, with outcomes for mental health, quality of life, functional health, household resources, and heterogeneity by family context, region, wealth, sex, and prior spouse health.

**Main empirical designs:** Sun-Abraham event study, stacked difference-in-differences, and related robustness checks.

**Key locations:**

- `code/share/`: SHARE data construction, estimation, robustness, and paper-building scripts.
- `docs/share/`: SHARE manuscript drafts, summaries, heterogeneity notes, and methodological documentation.
- `docs/share/widowhood_paper_draft_es.md`: compact SHARE widowhood paper draft.
- `docs/share/widowhood_master_paper_summary_es.html`: master summary of accumulated SHARE widowhood results.
- `docs/share/widowhood_avance_paper_stacked_es.html`: stacked DiD paper advance.

## Study 2: SOEP

**Data source:** German Socio-Economic Panel (SOEP).

**Research focus:** Widowhood transitions in Germany, linking surviving respondents to deceased spouses and studying wellbeing, affect, self-rated health, household income, pensions, and heterogeneity by spouse pre-death health.

**Main empirical designs:** Event-study specifications, Sun-Abraham estimators with never-treated controls, paired pre/post changes, and diagnostic audits.

**Key locations:**

- `code/soep/`: SOEP panel construction, estimation, diagnostics, and heterogeneity scripts.
- `docs/soep/`: SOEP manuscript drafts, diagnostics, audits, and heterogeneity notes.
- `docs/soep/soep_widowhood_paper_draft.html`: SOEP widowhood paper draft.
- `docs/soep/soep_widowhood_first_audit.md`: first SOEP event-study audit.
- `docs/soep/soep_sa_never_treated_results.md`: Sun-Abraham results with never-treated controls.
- `docs/soep/soep_spouse_predeath_health_enhanced_heterogeneity.md`: heterogeneity by spouse pre-death health.

## Repository Structure

- `code/share/`: SHARE-specific analysis code.
- `code/soep/`: SOEP-specific analysis code.
- `code/python/`: legacy/shared scripts, mostly presentation and synthesis utilities.
- `data/`: raw and processed data kept local and ignored by Git.
- `docs/share/`: SHARE documentation and drafts.
- `docs/soep/`: SOEP documentation and drafts.
- `docs/`: shared notes and study-level document folders.
- `outputs/`: generated figures, tables, and presentations.
- `references/`: external papers and supporting reference material.

The `data/` folder is excluded in `.gitignore` so restricted datasets are not uploaded to GitHub.
