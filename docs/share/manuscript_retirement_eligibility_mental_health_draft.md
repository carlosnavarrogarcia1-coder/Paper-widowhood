# Legal Retirement Eligibility and Mental Health in Later Life: Evidence from Spain's Pension Reform

## Abstract

Population ageing has led many European welfare states to delay statutory retirement ages, yet the health implications of reaching retirement eligibility remain contested. This paper studies whether legal retirement eligibility improves mental health and functional health among older adults. We focus on Spain's 2011 pension reform, implemented from 2013, which gradually increased the ordinary retirement age while preserving access at age 65 for individuals with sufficiently long contribution histories. Using SHARE data for adults aged 58-67, we construct a monthly measure of legal eligibility based on interview age, calendar year, and a retrospective proxy for long careers from SHARE job episodes. The empirical strategy is an event-study around the legal eligibility threshold. We first show that eligibility strongly changes retirement behaviour: in Spain, legal eligibility increases the probability of reporting retirement by 23.1 percentage points, and the event-study shows a marked rise in retirement immediately after the eligibility threshold. We then examine health outcomes. The clearest result is for depressive symptoms: EURO-D falls significantly after legal eligibility, while ADL limitations and self-rated health show no evidence of deterioration. These findings suggest that gaining access to public pension benefits may improve mental health by relaxing the constraint on labour-market exit and reducing work-related strain and uncertainty. Comparative analyses for France and Germany confirm that legal eligibility strongly shifts retirement timing, but the mental-health improvement is most visible in the Spanish case. The results support a cautious causal interpretation: statutory eligibility changes the choice set of older workers and is followed by improved depressive-symptom scores, rather than providing a general claim that retirement always improves health.

Keywords: retirement eligibility; mental health; pension reform; EURO-D; SHARE; Spain; ageing; event study.

## 1. Introduction

European pension systems have been repeatedly reformed in response to population ageing, fiscal pressure, and longer life expectancy. A central feature of these reforms has been the postponement of statutory retirement ages. These institutional changes are usually evaluated in terms of employment, pension expenditure, and fiscal sustainability, but they also alter the conditions under which older workers can leave employment. This raises a directly social and health-related question: what happens to health when older adults become legally eligible to retire?

This paper examines whether legal retirement eligibility improves health in later life, with a particular focus on mental health. The hypothesis is straightforward. Legal retirement eligibility marks the point at which an older worker gains access to public pension benefits without ordinary penalties. Economically, this changes the worker's choice set: it lowers the cost of leaving employment, reduces uncertainty about income after work, and may reduce exposure to work-related strain. If work at older ages is physically demanding, psychologically stressful, or perceived as difficult to continue, the opening of a legally protected exit option may improve mental health and broader wellbeing.

The empirical challenge is that retirement is endogenous. Individuals in worse health may retire earlier, while healthier individuals may work longer. For this reason, estimating the association between retirement and health is unlikely to identify a causal effect. Instead of treating retirement itself as the primary treatment, this paper uses legal retirement eligibility as the central institutional event. The question is not whether retirement in general causes better health, but whether crossing the statutory eligibility threshold changes retirement behaviour and health outcomes.

The main case is Spain. Spain is useful because the 2011 pension reform, effective from 2013, gradually raised the ordinary retirement age from 65 towards 67, while preserving access at age 65 for workers with sufficiently long contribution histories. This creates variation in the timing of legal eligibility across calendar years and work histories. We use SHARE data and construct legal eligibility at the person-wave level, measured in months. For Spain, we approximate the long-career exception using retrospective job episodes. The analysis focuses on adults aged 58-67, the age range in which statutory eligibility is behaviourally relevant.

The paper makes three contributions. First, it provides a transparent institutional coding of legal retirement eligibility in Spain, including the ordinary-age schedule and the long-career exception. Second, it estimates an event-study around the eligibility threshold and shows that legal eligibility strongly increases reported retirement. Third, it examines mental and physical health around the same threshold. The strongest result concerns mental health: depressive symptoms, measured by EURO-D, decline after legal eligibility in Spain. In contrast, physical and functional health measures do not show evidence of deterioration.

The preferred interpretation is cautious. Legal eligibility is not only a mechanical retirement trigger; it is an institutional shift in the options available to older workers. The results therefore speak to the health implications of gaining access to retirement, rather than to an unconditional effect of retirement itself. This distinction matters because instrumental-variable estimates of retirement effects require strong exclusion assumptions. The event-study and reduced-form approach used here makes the causal object clearer: the effect of crossing the legal eligibility threshold.

## 2. Conceptual Framework

Legal retirement eligibility changes the economic environment facing older workers. Before eligibility, leaving work may be impossible, financially costly, or associated with pension penalties. After eligibility, retirement becomes a feasible and protected option. This change can affect health through several channels.

First, eligibility lowers the opportunity cost of retirement. Once public pension access becomes available, the income loss associated with labour-market exit is reduced. Second, eligibility may reduce uncertainty. Workers approaching retirement often face uncertainty about whether they can continue working, whether their health will allow it, and whether they can afford to stop. Third, eligibility may reduce exposure to job strain, especially among workers in physically demanding or low-control occupations. Fourth, eligibility may have psychological value even before actual retirement if it gives workers a credible outside option.

These mechanisms imply the following empirical chain:

```text
Legal retirement eligibility
-> lower cost of labour-market exit
-> higher probability of retirement
-> lower work-related strain and uncertainty
-> improved mental health and wellbeing
```

The main hypothesis is:

> H1. Legal retirement eligibility improves mental health by facilitating labour-market exit at older ages.

We also examine physical and functional health. A mental-health response may appear more quickly than a physical-health response because depressive symptoms and perceived wellbeing can react to reduced strain and uncertainty in the short run, while functional limitations may change more slowly.

> H2. Improvements after eligibility are expected to be clearer for mental health than for short-run physical functioning.

Finally, effects may differ by prior work history and vulnerability. Workers with physically demanding jobs, poor initial health, or fewer resources may benefit more from the opening of an exit option. Because the current heterogeneity results are exploratory, we treat these analyses as secondary.

## 3. Institutional Context: Spain's Pension Reform

Spain's 2011 pension reform introduced a gradual increase in the ordinary retirement age. Before the reform, the ordinary retirement age was 65. From 2013 onward, the ordinary age increased gradually, reaching 66 in 2021 and 67 from 2027. However, the reform preserved retirement at age 65 for individuals with sufficiently long contribution histories. The contribution-history threshold also increased over time.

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

The long-career threshold is coded annually. It rises from 35 years and 3 months in 2013 to 38 years in 2024, 38 years and 3 months in 2025-2026, and 38 years and 6 months from 2027. If an individual is classified as meeting the long-career threshold, the legal retirement age is set to 65.

Because SHARE does not contain administrative contribution records, the long-career exception is proxied using the retrospective `gv_job_episodes_panel`. We count years worked before simple eligibility and compare that measure with the legal contribution threshold in the relevant year. This is a limitation: years worked are not identical to formal contribution histories. However, the proxy improves the institutional coding substantially and avoids treating all Spanish respondents as subject only to the ordinary-age schedule.

## 4. Data and Measures

The analysis uses SHARE data for Germany, Spain, and France, with Spain as the main case. The sample is restricted to individuals aged 58-67 and birth cohorts 1945-1960. These restrictions focus the analysis on ages close to retirement eligibility and cohorts observed around the reform-relevant period.

The key treatment variable is legal eligibility:

```text
eligible_legal_it = 1[age_months_it >= legal_age_months_it]
```

Age in months is computed from year and month of birth and interview year and month. Legal age in months is assigned using the country-specific statutory rules. In Spain, the rule incorporates both the ordinary-age schedule and the long-career exception.

The event-time variable is:

```text
months_from_eligibility_it = age_months_it - legal_age_months_it
```

Negative values indicate months before legal eligibility; positive values indicate months after legal eligibility.

### Outcomes

The first outcome is reported retirement status:

- `retired`: indicator for reporting being retired.

The primary health outcome is:

- `eurod`: EURO-D depressive-symptom scale. Higher values indicate more depressive symptoms and worse mental health.

The main physical/functional health outcome is:

- `adl`: limitations in activities of daily living. Higher values indicate worse functional health.

Secondary outcomes are:

- `sphus`: self-perceived health, where lower values indicate better health under the SHARE scale used here.
- `casp`: quality of life. Higher values indicate better quality of life.
- `loneliness`: loneliness. Higher values indicate greater loneliness.

## 5. Empirical Strategy

The main design is an event-study around legal retirement eligibility. We estimate how outcomes change in bins of months relative to the eligibility threshold. The reference period is 12 to 7 months before eligibility. The event-time bins are:

```text
[-24,-13], [-12,-7], [-6,-1], 0, [1,6], [7,12], [13,24]
```

The estimating equation is:

```text
Y_it = alpha
       + sum_{k != -1} beta_k 1[event_time_it in bin k]
       + FE_age
       + FE_wave
       + FE_birth_cohort
       + error_it
```

Standard errors are clustered at the individual level. The same structure is estimated for retirement and health outcomes. The retirement event-study validates that the legal threshold changes behaviour. The health event-study then examines whether mental and physical health change around the same institutional threshold.

We also report a reduced-form specification:

```text
Y_it = alpha + beta eligible_legal_it
       + FE_age + FE_wave + FE_birth_cohort + error_it
```

The preferred causal interpretation is reduced-form and institutional: the coefficients capture changes associated with crossing legal retirement eligibility. We do not treat the estimates as a pure causal effect of retirement itself. IV estimates using eligibility as an instrument for retirement are relegated to supplementary analysis because the exclusion restriction is stronger: eligibility may affect health through retirement, income security, reduced uncertainty, expectations, or bargaining power.

## 6. Results

### 6.1 Legal Eligibility Strongly Predicts Retirement

Table 1 reports the first-stage relationship between legal eligibility and reported retirement.

| Country | N | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|---:|
| Germany | 5,897 | 0.145 | 0.035 | 4.16 |
| Spain | 5,579 | 0.231 | 0.051 | 4.55 |
| France | 6,413 | 0.238 | 0.028 | 8.67 |

In Spain, becoming legally eligible increases the probability of reporting retirement by 23.1 percentage points. This confirms that the legal threshold is behaviourally meaningful. Germany and France show similarly clear first-stage responses, though Germany's estimate is smaller.

### 6.2 Event-Study Evidence for Retirement in Spain

The Spanish event-study shows a clear rise in retirement after legal eligibility. Relative to 12 to 7 months before eligibility, the retirement coefficients are:

| Event-time bin | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|
| 13-24 months before | -0.177 | 0.052 | -3.41 |
| 6-1 months before | 0.102 | 0.046 | 2.22 |
| Month 0 | 0.251 | 0.091 | 2.75 |
| 1-6 months after | 0.348 | 0.070 | 4.99 |
| 7-12 months after | 0.339 | 0.074 | 4.58 |
| 13-24 months after | 0.493 | 0.086 | 5.71 |

The pattern is consistent with the legal threshold opening a retirement option. The increase begins around the eligibility month and remains large after the threshold.

### 6.3 Mental Health: EURO-D Falls After Eligibility in Spain

The main health result concerns depressive symptoms. In the reduced-form specification, legal eligibility in Spain is associated with a 0.713 point reduction in EURO-D:

| Outcome | N | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|---:|
| EURO-D | 4,312 | -0.713 | 0.308 | -2.32 |

Because higher EURO-D indicates more depressive symptoms, the negative coefficient indicates improved mental health.

The event-study supports the same interpretation:

| Event-time bin | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|
| 13-24 months before | 0.556 | 0.296 | 1.88 |
| 6-1 months before | -0.339 | 0.237 | -1.43 |
| Month 0 | -0.883 | 0.479 | -1.84 |
| 1-6 months after | -1.015 | 0.396 | -2.56 |
| 7-12 months after | -1.078 | 0.432 | -2.49 |
| 13-24 months after | -1.434 | 0.509 | -2.82 |

The decline in depressive symptoms appears after eligibility and becomes larger over the following two years. This is consistent with the hypothesis that gaining legal access to retirement improves mental health by reducing work-related strain and uncertainty.

### 6.4 Physical and General Health

The evidence for physical health is more muted. For ADL limitations, the reduced-form estimate is small and statistically imprecise:

| Outcome | N | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|---:|
| ADL | 5,599 | -0.031 | 0.051 | -0.61 |

The Spanish event-study for ADL does not indicate deterioration after eligibility. The coefficient 13-24 months after eligibility is negative, although only marginally precise:

| Event-time bin | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|
| 1-6 months after | 0.004 | 0.072 | 0.05 |
| 7-12 months after | -0.053 | 0.078 | -0.68 |
| 13-24 months after | -0.178 | 0.106 | -1.69 |

Self-rated health is essentially unchanged in the reduced-form model:

| Outcome | N | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|---:|
| Self-rated health (`sphus`) | 5,601 | 0.000 | 0.108 | 0.00 |

Quality of life moves in a favourable direction, but the estimate is imprecise:

| Outcome | N | Coefficient | Clustered SE | t-statistic |
|---|---:|---:|---:|---:|
| CASP | 5,311 | 0.694 | 0.638 | 1.09 |

Overall, the evidence suggests that the clearest short-run health response is mental health, while physical and functional health do not deteriorate.

### 6.5 Comparative Evidence: Germany and France

Germany and France provide external validation that legal eligibility strongly shifts retirement timing. The first-stage estimates are positive and statistically clear in both countries. Event-study estimates also show increases in retirement after eligibility:

| Country | Retired coefficient 13-24 months after eligibility | Clustered SE | t-statistic |
|---|---:|---:|---:|
| Germany | 0.286 | 0.077 | 3.72 |
| Spain | 0.493 | 0.086 | 5.71 |
| France | 0.322 | 0.107 | 3.00 |

The mental-health pattern is most pronounced in Spain. This may reflect institutional features of the Spanish reform, labour-market conditions, or sample composition. The comparative evidence is therefore used mainly to establish that the eligibility measure captures meaningful retirement incentives across settings, while Spain remains the main case for the mental-health argument.

## 7. Robustness and Sensitivity Analyses

The current version includes several robustness checks and planned extensions.

First, the Spanish eligibility rule incorporates the long-career exception. In the analytic sample, 2,303 of 2,912 Spanish individuals are matched to job-episode information; 1,315 are classified as long-career, 988 as non-long-career, and 609 have insufficient information. The long-career proxy is based on years worked, not administrative contribution records, so sensitivity analyses should compare results with and without the correction.

Second, the event-study is estimated locally around the eligibility threshold, reducing reliance on comparisons far from retirement age. The dynamic event-study by survey wave is not used as main evidence because it is numerically unstable.

Third, IV estimates using legal eligibility as an instrument for retirement are treated as supplementary. They confirm a strong first stage but impose a stronger exclusion restriction than the event-study design. The main text therefore focuses on reduced-form eligibility effects.

Fourth, heterogeneity analyses should be streamlined around three theoretically motivated dimensions: socioeconomic resources, prior health, and physically demanding work histories.

## 8. Discussion

The findings support the hypothesis that legal retirement eligibility can improve mental health in later life. In Spain, crossing the statutory eligibility threshold strongly increases retirement and is followed by a reduction in depressive symptoms. The pattern is consistent with an economic interpretation in which eligibility relaxes the constraint on leaving work, reduces uncertainty, and lowers exposure to work-related strain.

The results do not imply that retirement universally improves health. They identify changes around a specific institutional threshold. This distinction is important. Retirement decisions are endogenous, and workers' health influences retirement timing. By focusing on legal eligibility, the paper studies a policy-relevant event: the moment at which the welfare state opens access to pension benefits.

The absence of deterioration in physical health is also informative. Delaying retirement is often justified by increased longevity and fiscal need, while critics worry about health costs for older workers. The Spanish evidence suggests that eligibility is associated with improved depressive symptoms and no short-run deterioration in ADL limitations or self-rated health. The benefits appear more psychological than functional in the short run.

For policy, the results imply that pension reforms should not be evaluated only through employment and fiscal outcomes. Legal access to retirement may have mental-health consequences, especially when it provides relief from uncertainty or demanding work at older ages. Future work should examine which groups benefit most from eligibility and whether reforms that delay access impose larger mental-health costs on workers with poor health or physically demanding careers.

## 9. Conclusion

This paper studies the health implications of legal retirement eligibility using SHARE data and Spain's gradual pension reform. The main empirical finding is that eligibility substantially increases retirement and is followed by lower depressive symptoms. Physical-health measures show no evidence of deterioration. The results are consistent with the view that legal eligibility improves mental health by changing the choice set of older workers and making labour-market exit financially feasible.

The paper's causal claim is intentionally focused. Rather than estimating the general effect of retirement on health, it estimates changes around statutory eligibility. This is the relevant policy margin for pension reform: when access to retirement is delayed or granted, older workers' options change. In Spain, gaining that option appears to improve mental health.

## Tables and Outputs Used

- `Nueva carpeta/output/retirement_first_stage_de_es_fr_results.csv`
- `Nueva carpeta/output/retirement_health_reduced_form_de_es_fr_results.csv`
- `Nueva carpeta/output/retirement_first_stage_de_es_fr_event_bins.csv`
- `Nueva carpeta/output/eligibility_month_event_study_results.csv`
- `Nueva carpeta/output/retirement_spain_legal_schedule.csv`
- `Nueva carpeta/output/job_episode_reform_diagnostics.csv`

## References To Add

- SHARE data citation and release documentation.
- Spanish pension reform legal source.
- Literature on retirement and mental health.
- Literature on pension reforms, statutory eligibility, and health.
- Methodological references on event-study designs around policy thresholds.
