# Identification robustness memo

## Bottom line

The critique is correct. The project is promising, but the current causal claim must be narrowed and the empirical section needs more identification work before submission.

The safest claim is not:

> Retirement improves health.

The safer claim is:

> Around the Spanish statutory retirement-eligibility threshold, reported retirement rises sharply and depressive symptoms decline. This is consistent with a mental-health benefit of gaining access to retirement, but the evidence must be presented as reduced-form eligibility effects.

## What I added

New script:

- `scripts/spain_identification_robustness.py`

New outputs:

- `Nueva carpeta/output/spain_robustness_reduced_form.csv`
- `Nueva carpeta/output/spain_robustness_event_study.csv`
- `Nueva carpeta/output/spain_pretrend_tests.csv`
- `Nueva carpeta/output/spain_effect_sizes.csv`

New figure:

- `docs/figures/figure_spain_institutional_schedule.svg`

Regenerated:

- `docs/manuscript_retirement_eligibility_mental_health_draft.tex`
- `docs/manuscript_retirement_eligibility_mental_health_latex_style.html`

## Main robustness results

### 1. Long-career coding sensitivity

Baseline reduced-form estimates with age FE, wave FE and cohort FE:

| Variant | Outcome | N | Coef. | SE | t |
|---|---|---:|---:|---:|---:|
| Current long-career proxy | retired | 5,579 | 0.231 | 0.051 | 4.55 |
| Current long-career proxy | EURO-D | 4,312 | -0.713 | 0.308 | -2.32 |
| Current long-career proxy | ADL | 5,599 | -0.031 | 0.051 | -0.61 |
| Ordinary age only | retired | 5,579 | 0.142 | 0.043 | 3.30 |
| Ordinary age only | EURO-D | 4,312 | -0.426 | 0.249 | -1.71 |
| Ordinary age only | ADL | 5,599 | 0.022 | 0.046 | 0.47 |
| Complete job episodes only | retired | 4,875 | 0.306 | 0.054 | 5.71 |
| Complete job episodes only | EURO-D | 3,634 | -0.711 | 0.349 | -2.04 |
| Complete job episodes only | ADL | 4,889 | -0.045 | 0.058 | -0.78 |
| Exclude within 1 year of threshold | retired | 4,616 | 0.313 | 0.054 | 5.78 |
| Exclude within 1 year of threshold | EURO-D | 3,434 | -0.655 | 0.356 | -1.84 |
| Exclude within 1 year of threshold | ADL | 4,629 | -0.037 | 0.059 | -0.63 |

Interpretation:

- The retirement first stage is robust.
- EURO-D remains negative under all long-career variants, but precision weakens in stricter samples.
- ADL does not show deterioration.

### 2. Age-control sensitivity

EURO-D effects in standard-deviation units:

| Variant | Age control | Coef. | SD EURO-D | Coef./SD |
|---|---|---:|---:|---:|
| Current long-career proxy | age floor FE | -0.713 | 2.374 | -0.300 |
| Current long-career proxy | age-month FE | -0.826 | 2.374 | -0.348 |
| Current long-career proxy | age cubic | -0.178 | 2.374 | -0.075 |
| Ordinary age only | age floor FE | -0.426 | 2.374 | -0.179 |
| Ordinary age only | age-month FE | -0.468 | 2.374 | -0.197 |
| Ordinary age only | age cubic | -0.149 | 2.374 | -0.063 |
| Complete job episodes only | age floor FE | -0.711 | 2.379 | -0.299 |
| Complete job episodes only | age-month FE | -0.892 | 2.379 | -0.375 |
| Complete job episodes only | age cubic | -0.167 | 2.379 | -0.070 |

Interpretation:

- The effect is meaningful under age FE and age-month FE: about 0.30-0.35 SD in the baseline corrected coding.
- It becomes small under a cubic age polynomial.
- This means the manuscript cannot simply claim the result is invariant to flexible age controls. It should show the full sensitivity table and explain that the identifying variation is highly age-related.

### 3. Pre-trends

Joint test for pre-event bins `[-24,-13]` and `[-6,-1]`, reference `[-12,-7]`:

| Variant | Outcome | N | Wald | df | p |
|---|---|---:|---:|---:|---:|
| Current long-career proxy | retired | 2,302 | 21.62 | 2 | 0.000 |
| Current long-career proxy | EURO-D | 1,775 | 7.63 | 2 | 0.022 |
| Current long-career proxy | ADL | 2,315 | 0.11 | 2 | 0.945 |
| Ordinary age only | retired | 2,302 | 0.51 | 2 | 0.777 |
| Ordinary age only | EURO-D | 1,786 | 0.30 | 2 | 0.863 |
| Ordinary age only | ADL | 2,315 | 1.11 | 2 | 0.574 |
| Complete job episodes only | retired | 2,041 | 31.94 | 2 | 0.000 |
| Complete job episodes only | EURO-D | 1,523 | 6.20 | 2 | 0.045 |
| Complete job episodes only | ADL | 2,051 | 0.16 | 2 | 0.925 |

Interpretation:

- The corrected Spanish coding creates a stronger behavioural first stage, but also produces uncomfortable pre-event movement.
- EURO-D pre-trends are not clean in the corrected specification.
- The ordinary-age-only coding has cleaner pre-trends but weaker first stage and weaker EURO-D effect.
- This is the core tradeoff and must be handled transparently.

## Manuscript implications

### Claims to downgrade

Avoid:

> Legal eligibility improves mental health.

Use:

> The Spanish evidence is consistent with improved depressive symptoms after legal eligibility, but estimates are sensitive to age-control specification and pre-event dynamics.

### Design language

Avoid calling it a clean discontinuity.

Use:

> an event-study around a statutory eligibility threshold, with extensive sensitivity to age controls and long-career coding.

### Results structure

The revised paper should show:

1. Institutional figure.
2. First stage.
3. Main event-study graphs with CIs.
4. Pre-trend tests.
5. Age-control sensitivity.
6. Long-career coding sensitivity.
7. Effect size in SD units.

Only after these tables should the text discuss the mental-health interpretation.

## Literature section to add

The next manuscript revision needs a real literature section around:

- statutory retirement eligibility and pension reform designs;
- retirement and health;
- retirement and mental health/depression;
- Spain as an institutional case.

Named anchors to verify and cite:

- Coe and Zamarro;
- Insler;
- Bloemen et al.;
- Mazzonna and Peracchi;
- studies using SHARE and pension reforms;
- studies using EURO-D or depressive symptoms around retirement.

## Immediate next step

Revise the manuscript from a "result paper" into a "design and evidence paper":

- make identification concerns explicit;
- add the robustness tables;
- reduce repetition;
- move IV to appendix;
- make Spain the only main case;
- keep France/Germany as external validation only.
