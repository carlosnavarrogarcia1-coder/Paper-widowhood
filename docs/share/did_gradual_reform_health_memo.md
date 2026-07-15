# Gradual retirement-age reform and health in SHARE

## Question
How does the gradual increase in statutory retirement age affect mental and functional health in later life?

## Design
I estimate a pooled panel model on SHARE for Germany, Spain, and France using the reform-induced increase in statutory retirement age as a continuous exposure:

`reform_delay_years = statutory retirement age - pre-reform baseline age`

Baseline ages:
- Germany: 65
- Spain: 65
- France: 60

The preferred specifications include:
- age fixed effects,
- wave fixed effects,
- cohort fixed effects,
- country fixed effects,
- and person-clustered standard errors.

I also check robustness with:
- completed-month age fixed effects,
- cohort-specific age trends.

## Main pooled results
One additional year of statutory delay is associated with:

- **retirement**: `-0.094`
- **EURO-D**: `+0.157`
- **ADL**: `+0.026`
- **IADL**: `+0.048`
- **SPHUS**: `+0.046`
- **CASP**: `-0.474`
- **loneliness**: `+0.012`

These coefficients are very similar under age-month fixed effects and cohort-specific age trends.

Interpretation:
- delaying legal retirement lowers the probability of being retired;
- depressive symptoms, functional limitations, and lower CASP move in the adverse direction;
- loneliness is essentially flat in the pooled sample.

## Country split
The pooled pattern is not identical across countries.

- **Spain**: strong negative retirement effect and clear adverse movement in EURO-D, ADL, IADL, and CASP.
- **France**: similar direction for EURO-D and CASP, but noisier.
- **Germany**: retirement responds strongly, while health responses are weaker and less stable.

## Current reading
This looks more promising as a DiD-style reform-exposure paper than the earlier statutory-eligibility threshold design.

The next step should be:
1. formalize the country-by-wave treatment timing,
2. show an event-study plot by exposure,
3. decide whether the main paper is pooled Europe with Spain highlighted, or Spain-only with a cleaner reform stack.

