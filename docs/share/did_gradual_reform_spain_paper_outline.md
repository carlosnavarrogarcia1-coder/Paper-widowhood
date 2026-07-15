# Draft outline: gradual pension reform and health in Spain

## Working title
How Does the Gradual Increase in Statutory Retirement Age Affect Mental and Functional Health in Spain?

## Research question
Does the gradual Spanish pension reform, which raises the statutory retirement age month by month and preserves a long-career exemption, affect later-life health and wellbeing?

## Core idea
The reform is not a sharp cut at one age. It is a gradual institutional delay in retirement eligibility.
That makes reform exposure a treatment intensity:

- more months of statutory delay
- longer exposure to the higher legal age
- stronger treatment for cohorts interviewed later in the phase-in

## Data
- SHARE Spain as the main sample
- Germany and France as pooled robustness / external validity
- Ages roughly 58-67
- Outcomes:
  - `retired`
  - `eurod`
  - `adl`
  - `iadl`
  - `sphus`
  - `casp`
  - `loneliness`

## Main treatment variable
`reform_delay_years`

Defined as:

`statutory retirement age at interview - pre-reform baseline age`

For Spain:
- baseline age = 65 years
- treatment increases gradually by interview year
- long-career exemption preserved

For the pooled sample:
- Spain baseline = 65
- Germany baseline = 65
- France baseline = 60

## Main model
Spain main specification:

`Y_it = alpha + beta * reform_delay_years_it + age FE + wave FE + cohort FE + error_it`

Robustness:
- age-month fixed effects
- cohort-specific age trends

Pooled specification:

`Y_ict = alpha + beta * reform_delay_years_ict + age FE + wave FE + cohort FE + country FE + error_ict`

## Main empirical findings so far
### Spain-only
One additional year of statutory delay is associated with:

- `retired`: `-0.305`
- `eurod`: `+1.106`
- `adl`: `+0.104`
- `iadl`: `+0.297`
- `sphus`: `+0.287`
- `casp`: `-2.177`
- `loneliness`: `+0.234`

These are stable across age controls.

### Pooled sample
One additional year of statutory delay is associated with:

- `retired`: `-0.094`
- `eurod`: `+0.157`
- `adl`: `+0.026`
- `iadl`: `+0.048`
- `sphus`: `+0.046`
- `casp`: `-0.474`
- `loneliness`: `+0.012`

The pooled pattern has the same sign as Spain and is more conservative in magnitude.

## Interpretation
The reform delay appears to:

1. reduce retirement,
2. worsen depressive symptoms,
3. worsen functional limitations,
4. reduce CASP,
5. leave loneliness comparatively weak.

This is more credible than the earlier threshold design because it uses reform intensity rather than a sharp eligibility cutoff.

## Preferred empirical order
1. Spain-only main analysis
2. Spain event-study by delay bins
3. Pooled Europe as robustness
4. Country-split appendix

## Proposed figure order
1. Spain pension reform schedule
2. Spain event study of reform exposure
3. Spain-only health exposure bins
4. Pooled health exposure bins

## Proposed table order
1. Sample description
2. Main Spain regressions
3. Robustness to age controls
4. Pooled robustness
5. Country heterogeneity

## Paper logic
The paper should say:

The gradual increase in statutory retirement age changes the institutional horizon of older workers. In Spain, this reduction in retirement access is associated with lower retirement and worse mental/functional health. The pattern is robust to flexible age controls and is strongest in Spain, with Germany and France used as supporting evidence.

