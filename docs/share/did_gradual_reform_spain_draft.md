# How Does the Gradual Increase in Statutory Retirement Age Affect Mental and Functional Health in Spain?

## Abstract
This draft studies Spain's gradual pension reform as a source of reform exposure rather than a sharp eligibility cutoff. The reform raises the statutory retirement age month by month and preserves a long-career exemption. I use SHARE to build a treatment intensity measure, `reform_delay_years`, defined as the statutory retirement age at interview relative to the pre-reform baseline. The main specification is a panel model with age, wave, and cohort fixed effects; I also check age-month fixed effects and cohort-specific age trends. In Spain, one additional year of statutory delay is associated with a lower probability of retirement and worse mental and functional health. The pooled Germany-Spain-France sample shows the same sign pattern, but with smaller magnitudes. The reform-delay design is more credible than the earlier threshold design because it exploits gradual institutional exposure rather than a single cutoff.

The binary comparison between people with and without the long-career exemption is not the source of identification in this paper. That graph is only an exploratory diagnostic of pre-reform trajectories. The central identifying variation is exposure intensity to the delayed statutory age, interpreted as a dose-response / staggered DiD design.

## 1. Research Question
Does the gradual Spanish pension reform, which raises the statutory retirement age month by month and preserves a long-career exemption, affect later-life health and wellbeing?

## 2. Identification Strategy
The reform is not a sharp break at a single age. It is a gradual institutional delay in retirement eligibility, so treatment is reform exposure intensity. The main estimand is not a clean threshold jump, but the marginal effect of greater exposure to the statutory delay.

I define:

`reform_delay_years = statutory retirement age at interview - pre-reform baseline age`

For Spain, the baseline age is 65 years. The reform increases this statutory age gradually by interview year, while preserving the long-career exemption.

Main Spain specification:

`Y_it = alpha + beta * reform_delay_years_it + age FE + wave FE + cohort FE + error_it`

Robustness:
- age-month fixed effects
- cohort-specific age trends
- event study by reform-intensity bins

Visual check:
- residual trends by exposure
- exploratory parallel-trends diagnostic, not the main identification argument

Pooled specification:

`Y_ict = alpha + beta * reform_delay_years_ict + age FE + wave FE + cohort FE + country FE + error_ict`

## 3. Data and Outcomes
I use SHARE Spain as the main sample and Germany and France as pooled robustness / external validity.

Outcomes:
- `retired`
- `eurod`
- `adl`
- `iadl`
- `sphus`
- `casp`
- `loneliness`

## 4. Main Results
### Spain only
One additional year of statutory delay is associated with:

| Outcome | Coef. | SE |
|---|---:|---:|
| retired | -0.305 | 0.030 |
| eurod | 1.106 | 0.179 |
| adl | 0.104 | 0.035 |
| iadl | 0.297 | 0.067 |
| sphus | 0.287 | 0.074 |
| casp | -2.177 | 0.453 |
| loneliness | 0.234 | 0.090 |

### Pooled sample
One additional year of statutory delay is associated with:

| Outcome | Coef. | SE |
|---|---:|---:|
| retired | -0.095 | 0.009 |
| eurod | 0.151 | 0.060 |
| adl | 0.024 | 0.012 |
| iadl | 0.047 | 0.017 |
| sphus | 0.043 | 0.026 |
| casp | -0.457 | 0.154 |
| loneliness | 0.006 | 0.035 |

## 5. Interpretation
The pattern is consistent with a delayed statutory retirement age:

1. retirement falls,
2. depressive symptoms rise,
3. functional limitations rise,
4. CASP declines,
5. loneliness is comparatively weak.

The Spain-only estimates are larger and more decisive, so Spain should be the main case. Germany and France are best treated as external-validity support and robustness.

## 6. Methodological Robustness
The most informative checks are:

- robustness to age FE versus age-month FE
- cohort-specific age trends
- Spain-only versus pooled comparison
- event study by reform-intensity bins
- exploratory parallel-trends diagnostics, without making them the core identification claim

The methodological conclusion is that the paper rests more convincingly on gradual exposure to the reform than on a binary split between groups with and without the long-career exemption.

## 7. Paper Structure
1. Introduction
2. Institutional setting and reform timing
3. Data
4. Empirical strategy
5. Results
6. Robustness and heterogeneity
7. Conclusion

## 8. Figures and Tables
Planned main figures:
- Spain pension reform schedule
- Spain exposure event study
- Spain exposure bins for health outcomes

Planned main tables:
- sample description
- Spain main regressions
- robustness to age controls
- pooled robustness
- country comparison appendix
