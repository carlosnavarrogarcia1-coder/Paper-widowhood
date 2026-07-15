# Legal Retirement Eligibility and Mental Health in Later Life: Evidence from Spain's Pension Reform

## Abstract

This paper studies how reaching statutory retirement eligibility is associated with retirement behaviour and health in later life. The main case is Spain's 2011 pension reform, implemented from 2013, which gradually increased the ordinary retirement age while preserving access at age 65 for workers with sufficiently long contribution histories. Using SHARE data for adults aged 58-67, I construct a monthly measure of legal retirement eligibility based on interview age, calendar year, and a retrospective proxy for long careers from SHARE job episodes. The empirical design is an event-study around the statutory eligibility threshold, complemented by reduced-form estimates and sensitivity analyses. The evidence shows a robust behavioural response: legal eligibility increases reported retirement in Spain by about 23 percentage points under the preferred coding, and the retirement event-study shows a clear rise after the eligibility threshold. For health, the strongest pattern is in depressive symptoms. EURO-D falls after eligibility in the preferred specification, with an effect around 0.30 standard deviations under age fixed effects and 0.35 standard deviations under age-month fixed effects. However, the mental-health result is sensitive to age-control specification and to pre-event dynamics; it becomes small under a cubic age polynomial, and pre-trend tests are not fully clean under the long-career correction. ADL limitations and self-rated health do not show evidence of deterioration. The paper therefore makes a cautious claim: the Spanish evidence is consistent with improved depressive symptoms after statutory eligibility, but the result should be interpreted as a reduced-form eligibility effect rather than as a clean causal effect of retirement itself.

Keywords: retirement eligibility; mental health; pension reform; EURO-D; SHARE; Spain; ageing; event study.

## 1. Introduction

European pension reforms have increasingly delayed statutory retirement ages. These reforms are usually justified by population ageing, fiscal sustainability, and longer life expectancy, but they also change the conditions under which older workers can leave employment. For workers close to retirement, legal eligibility is not just an administrative rule. It marks the point at which pension access becomes available, the cost of leaving work falls, and retirement becomes a feasible option.

This paper asks whether crossing the statutory retirement-eligibility threshold is followed by changes in health, especially mental health. The motivating hypothesis is that access to retirement can improve depressive symptoms by reducing work-related strain, uncertainty, and the financial cost of labour-market exit. At the same time, this hypothesis is empirically difficult to test. Retirement is endogenous: poor health can cause retirement, and healthier workers may remain employed longer. For that reason, the paper focuses on legal eligibility as the institutional event rather than treating retirement itself as the treatment.

The main empirical case is Spain. Spain's 2011 pension reform, implemented from 2013, gradually increased the ordinary retirement age from 65 to 67. At the same time, workers with sufficiently long contribution histories retained access to retirement at age 65. This creates a useful but complex source of variation: eligibility depends on age, calendar year, and career history. I use SHARE data to construct legal eligibility in months and approximate the long-career exception using retrospective job episodes.

The paper contributes in three ways. First, it provides a transparent coding of Spanish statutory retirement eligibility, including the long-career exception. Second, it documents that the eligibility threshold has a strong behavioural first stage: reported retirement rises sharply after legal eligibility. Third, it examines whether health changes around the same threshold. The strongest health result concerns EURO-D depressive symptoms, which decline after eligibility in the preferred specification. However, the revised evidence also shows why the causal claim must be cautious: estimates are sensitive to age controls, and pre-event dynamics are not fully clean.

The paper therefore avoids the stronger claim that retirement itself improves health. The estimand is narrower: changes in retirement and health around a statutory eligibility threshold. This is the relevant policy margin for pension reform, but it is not a clean randomized retirement experiment.

## 2. Related Literature and Contribution

This paper speaks to three literatures.

First, it relates to work on retirement and health. Existing studies have used pension rules, statutory ages, and institutional reforms to address the endogeneity of retirement decisions. Key contributions include work using cross-country eligibility variation, pension-age reforms, and survey data such as SHARE and HRS. This literature shows mixed results: retirement may improve some dimensions of wellbeing and mental health, while effects on physical health are more ambiguous and may depend on prior working conditions. The final manuscript should engage directly with studies such as Coe and Zamarro, Insler, Bloemen et al., and Mazzonna and Peracchi, as well as more recent work on retirement and depression.

Second, the paper contributes to research on statutory retirement eligibility and pension reform. A central insight from this literature is that statutory ages affect retirement timing, but the health consequences of eligibility thresholds are less settled. This paper follows that approach by treating eligibility as an institutional change in the choice set, not simply as observed retirement.

Third, the paper contributes evidence on Spain. Spain is substantively interesting because the reform is gradual and because the age-65 exception for long careers creates institutional heterogeneity. That feature is also a methodological challenge: SHARE provides retrospective work histories, not administrative contribution records. The paper's contribution is therefore partly empirical and partly measurement-oriented: it shows what can and cannot be learned from SHARE when coding Spain's reform.

The paper differs from a standard IV retirement-health design. IV estimates are informative but require the assumption that legal eligibility affects health only through retirement. That exclusion restriction is hard to defend because eligibility may also affect income security, expectations, bargaining power, uncertainty, and subjective relief. The main analysis is therefore reduced-form and event-study based.

## 3. Institutional Context: Spain's Pension Reform

Spain's 2011 reform gradually increased the ordinary retirement age from 65 to 67. The transition began in 2013. The ordinary age reached 66 in 2021 and reaches 67 from 2027 onward. However, the reform preserved retirement at age 65 for workers meeting an annual contribution-history threshold. That threshold also increased over time.

In the empirical coding, the ordinary retirement-age schedule is:

| Calendar year | Ordinary retirement age |
|---:|---:|
| <=2012 | 65 years |
| 2013 | 65 years and 1 month |
| 2014 | 65 years and 2 months |
| 2015 | 65 years and 3 months |
| 2016 | 65 years and 4 months |
| 2017 | 65 years and 5 months |
| 2018 | 65 years and 6 months |
| 2019 | 65 years and 8 months |
| 2020 | 65 years and 10 months |
| 2021 | 66 years |
| 2022 | 66 years and 2 months |
| 2023 | 66 years and 4 months |
| 2024 | 66 years and 6 months |
| 2025 | 66 years and 8 months |
| 2026 | 66 years and 10 months |
| >=2027 | 67 years |

The long-career threshold is coded annually. It rises from 35 years and 3 months in 2013 to 38 years in 2024, 38 years and 3 months in 2025-2026, and 38 years and 6 months from 2027.

The key measurement limitation is that SHARE does not provide administrative contribution histories. I proxy long-career status using years worked before eligibility from the retrospective job episodes panel. This proxy is imperfect: years worked are not the same as contribution years, retrospective histories contain measurement error, and some individuals have missing job-episode information. For that reason, the empirical section reports sensitivity to alternative coding choices: the preferred long-career proxy, an ordinary-age-only coding, a sample restricted to individuals with job-episode information, and a sample excluding cases close to the long-career threshold.

## 4. Data and Measures

The analysis uses SHARE data for adults aged 58-67. The main sample covers Spain, with Germany and France used as external validation cases for the retirement first stage. The analytic cohorts are 1945-1960.

The treatment variable is legal retirement eligibility:

```text
eligible_legal_it = 1[age_months_it >= legal_age_months_it]
```

Age in months is computed from birth month, birth year, interview month, and interview year. Legal age in months is assigned according to statutory rules. For Spain, the preferred coding incorporates the long-career proxy.

The event-time variable is:

```text
months_from_eligibility_it = age_months_it - legal_age_months_it
```

The main behavioural outcome is:

- `retired`: indicator for reporting being retired.

The main mental-health outcome is:

- `eurod`: EURO-D depressive-symptom score. Higher values indicate more depressive symptoms.

The main physical/functional health outcome is:

- `adl`: limitations in activities of daily living. Higher values indicate worse functional health.

Secondary outcomes are:

- `sphus`: self-rated health, where lower values indicate better health in the SHARE coding used here.
- `casp`: quality of life, where higher values indicate better wellbeing.
- `loneliness`: loneliness, where higher values indicate more loneliness.

## 5. Empirical Strategy

The main empirical design is an event-study around the legal eligibility threshold. The event-time bins are:

```text
[-24,-13], [-12,-7], [-6,-1], 0, [1,6], [7,12], [13,24]
```

The reference period is 12 to 7 months before eligibility. The estimating equation is:

```text
Y_it = alpha
       + sum_k beta_k 1[months_from_eligibility_it in bin k]
       + age controls
       + wave fixed effects
       + birth-cohort fixed effects
       + error_it
```

Standard errors are clustered at the individual level.

The baseline uses age fixed effects based on integer age, wave fixed effects, and birth-cohort fixed effects. Because eligibility is mechanically related to age, the age-control specification is central. The robustness section therefore reports alternatives using age-month fixed effects and a cubic polynomial in age. If the result disappears under alternative age controls, it cannot be described as strongly robust.

The paper also estimates a reduced-form model:

```text
Y_it = alpha + beta eligible_legal_it
       + age controls
       + wave fixed effects
       + birth-cohort fixed effects
       + error_it
```

This reduced-form interpretation is deliberate. Legal eligibility may affect health through retirement, expected income security, reduced uncertainty, anticipation, and changes in bargaining power. Therefore, the main estimates should be interpreted as eligibility effects, not as pure retirement effects.

## 6. Main Results

### 6.1 First Stage: Legal Eligibility and Retirement

Legal eligibility strongly predicts reported retirement. In the three-country diagnostic model with age, wave and cohort fixed effects, the coefficient on eligibility is:

| Country | N | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|---:|
| Germany | 5,897 | 0.145 | 0.035 | 4.16 |
| Spain | 5,579 | 0.231 | 0.051 | 4.55 |
| France | 6,413 | 0.238 | 0.028 | 8.67 |

Spain's first stage is 23.1 percentage points under the preferred long-career coding. This confirms that the eligibility measure captures a meaningful shift in retirement behaviour.

The Spanish event-study shows the same behavioural pattern:

| Event-time bin | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|
| 13-24 months before | -0.177 | 0.052 | -3.41 |
| 6-1 months before | 0.102 | 0.046 | 2.22 |
| Month 0 | 0.251 | 0.091 | 2.75 |
| 1-6 months after | 0.348 | 0.070 | 4.99 |
| 7-12 months after | 0.339 | 0.074 | 4.58 |
| 13-24 months after | 0.493 | 0.086 | 5.71 |

The retirement response is strong, but the pre-event coefficients also show movement before eligibility. This is not necessarily fatal, because retirement decisions can anticipate eligibility, but it means the event-study should not be presented as a clean discontinuity.

### 6.2 Mental Health: EURO-D

In the baseline reduced-form specification for Spain, legal eligibility is associated with lower depressive symptoms:

| Outcome | N | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|---:|
| EURO-D | 4,312 | -0.713 | 0.308 | -2.32 |

The outcome standard deviation is approximately 2.374, so the baseline coefficient is about -0.30 standard deviations. With age-month fixed effects, the coefficient is -0.826, about -0.35 standard deviations. These are substantively meaningful magnitudes.

The event-study estimates for EURO-D are:

| Event-time bin | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|
| 13-24 months before | 0.556 | 0.296 | 1.88 |
| 6-1 months before | -0.339 | 0.237 | -1.43 |
| Month 0 | -0.883 | 0.479 | -1.84 |
| 1-6 months after | -1.015 | 0.396 | -2.56 |
| 7-12 months after | -1.078 | 0.432 | -2.49 |
| 13-24 months after | -1.434 | 0.509 | -2.82 |

The post-eligibility pattern is consistent with improved mental health after eligibility. However, the pre-event pattern is not completely flat. A joint pre-trend test for the two pre-event bins rejects equality to zero under the preferred long-career specification. This weakens a strong causal interpretation and motivates the sensitivity analyses below.

### 6.3 Physical and Functional Health

For ADL limitations, the reduced-form estimate is small and imprecise:

| Outcome | N | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|---:|
| ADL | 5,599 | -0.031 | 0.051 | -0.61 |

The ADL event-study does not show deterioration after eligibility:

| Event-time bin | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|
| 1-6 months after | 0.004 | 0.072 | 0.05 |
| 7-12 months after | -0.053 | 0.078 | -0.68 |
| 13-24 months after | -0.178 | 0.106 | -1.69 |

Self-rated health is essentially unchanged in the baseline reduced-form specification, and CASP moves in a favourable but imprecise direction. The main health signal is therefore mental rather than physical or functional.

## 7. Identification Checks and Robustness

### 7.1 Long-Career Coding

The long-career correction strengthens the retirement first stage, but it also relies on a proxy. Table 1 reports sensitivity to alternative coding choices.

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

The retirement first stage is robust across coding choices. EURO-D remains negative across variants, but precision weakens in stricter samples. ADL remains close to zero.

### 7.2 Age Controls

Because eligibility is strongly correlated with age, robustness to age controls is essential. The EURO-D estimate is sensitive:

| Variant | Age control | Coef. | SD EURO-D | Coef./SD |
|---|---|---:|---:|---:|
| Current long-career proxy | age FE | -0.713 | 2.374 | -0.300 |
| Current long-career proxy | age-month FE | -0.826 | 2.374 | -0.348 |
| Current long-career proxy | cubic age polynomial | -0.178 | 2.374 | -0.075 |
| Complete job episodes only | age FE | -0.711 | 2.379 | -0.299 |
| Complete job episodes only | age-month FE | -0.892 | 2.379 | -0.375 |
| Complete job episodes only | cubic age polynomial | -0.167 | 2.379 | -0.070 |

The mental-health result is meaningful under age fixed effects and age-month fixed effects, but it becomes small under a cubic age polynomial. This does not invalidate the descriptive pattern, but it prevents a strong claim of robustness.

### 7.3 Pre-Trend Tests

The joint pre-trend tests use the two pre-event bins, `[-24,-13]` and `[-6,-1]`, with `[-12,-7]` as the reference period.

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

These tests show a tradeoff. The preferred corrected coding gives a stronger first stage and stronger EURO-D decline, but it also has less clean pre-event dynamics. The ordinary-age-only coding has cleaner pre-trends but weaker behavioural and mental-health effects. This is the central identification limitation of the current paper.

### 7.4 Anticipation

Anticipation is plausible. Workers know when they approach statutory eligibility, and both retirement planning and mental health may adjust before the eligibility month. The event-study should therefore not be read as a sharp no-anticipation design. Pre-event movement in retirement is consistent with anticipatory behaviour, especially in a setting where workers can plan exit around known pension rules. For mental health, anticipation could work in either direction: symptoms may improve before eligibility if workers feel relief as retirement becomes imminent, or worsen if uncertainty and administrative planning increase.

### 7.5 Placebo Thresholds

As a falsification exercise, I assign placebo eligibility thresholds 24 months before and 24 months after the true legal threshold. These tests are not perfect placebos because retirement behaviour evolves gradually around retirement ages, but they are useful diagnostics for whether the EURO-D result simply reflects smooth age-related changes.

| Placebo | Control | Outcome | N | Coef. | SE | t |
|---|---|---|---:|---:|---:|---:|
| 24 months before true eligibility | age FE | retired | 3,497 | 0.162 | 0.045 | 3.57 |
| 24 months before true eligibility | age FE | EURO-D | 2,741 | -0.272 | 0.296 | -0.92 |
| 24 months before true eligibility | age FE | ADL | 3,508 | 0.036 | 0.035 | 1.02 |
| 24 months after true eligibility | age FE | retired | 1,395 | 0.231 | 0.053 | 4.37 |
| 24 months after true eligibility | age FE | EURO-D | 1,057 | -0.427 | 0.279 | -1.53 |
| 24 months after true eligibility | age FE | ADL | 1,401 | 0.009 | 0.028 | 0.32 |

The retirement placebo estimates are positive and significant, which reinforces the concern that retirement behaviour is not a sharp discontinuity at a single month. The EURO-D placebo estimates are smaller than the main estimate and statistically imprecise. This does not prove the main mental-health result, but it reduces the concern that any arbitrary threshold around retirement age would generate the same EURO-D pattern.

## 8. Discussion

The evidence supports a cautious interpretation. In Spain, statutory eligibility clearly changes retirement behaviour. Depressive symptoms fall after eligibility in the preferred specification, and the magnitude is economically meaningful under age fixed effects. Physical functioning does not deteriorate.

However, the mental-health result is not yet a clean causal estimate. The identifying variation is closely tied to age; results weaken under a cubic age trend; and the preferred long-career coding has pre-event movement in EURO-D. Placebo thresholds add a mixed but useful diagnostic: fake eligibility thresholds 24 months before and after the true threshold still predict reported retirement, confirming that labour-market exit evolves gradually with age and planning, but they do not reproduce the main EURO-D pattern with statistical precision. The correct reading is therefore not that retirement unambiguously improves mental health. The more defensible reading is that the Spanish evidence is consistent with improved depressive symptoms around legal eligibility, but the estimate should be interpreted as a reduced-form eligibility effect with remaining identification concerns.

This still matters for policy. Pension reforms change access to retirement. If eligibility affects mental health through reduced uncertainty, income security, or labour-market exit, then statutory-age reforms have consequences beyond employment and fiscal balances. But the evidence should be presented with the same caution that a reviewer would demand.

## 9. Conclusion

This paper studies statutory retirement eligibility and health using Spain's pension reform and SHARE data. Legal eligibility has a strong and robust association with reported retirement. Depressive symptoms decline after eligibility in the preferred specification, while physical-health measures show no deterioration. Yet the mental-health result is sensitive to age controls and pre-event dynamics.

The paper's contribution is therefore empirical and methodological: it shows that Spain's reform can be used to study retirement eligibility in SHARE, documents a strong retirement response, and provides suggestive evidence of improved depressive symptoms after eligibility. A stronger causal claim requires additional robustness, better handling of pre-trends, and further validation of the long-career coding.

## Tables and Outputs Used

- `Nueva carpeta/output/retirement_first_stage_de_es_fr_results.csv`
- `Nueva carpeta/output/retirement_health_reduced_form_de_es_fr_results.csv`
- `Nueva carpeta/output/eligibility_month_event_study_results.csv`
- `Nueva carpeta/output/spain_robustness_reduced_form.csv`
- `Nueva carpeta/output/spain_robustness_event_study.csv`
- `Nueva carpeta/output/spain_pretrend_tests.csv`
- `Nueva carpeta/output/spain_effect_sizes.csv`
- `Nueva carpeta/output/retirement_spain_legal_schedule.csv`

## References To Add

- SHARE data citation and release documentation.
- Spanish pension reform legal source.
- Coe and Zamarro.
- Insler.
- Bloemen et al.
- Mazzonna and Peracchi.
- Literature on statutory retirement ages and health.
- Literature on retirement and depressive symptoms.
- Event-study and policy-threshold identification references.
