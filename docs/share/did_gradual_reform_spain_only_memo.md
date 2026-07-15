# Spain-only check: gradual pension reform and health

## Purpose
Check whether the pooled gradual-reform results are driven by Spain or whether Spain itself already shows the same reform-exposure pattern.

## Specification
I re-estimate the same reform-delay model on Spain only:

`health_it = alpha + beta * reform_delay_years_it + age FE + wave FE + cohort FE + error_it`

and the same robustness checks with:
- age-month fixed effects,
- cohort-specific age trends.

## Spain-only results
One additional year of statutory delay is associated with:

- **retirement**: `-0.305`
- **EURO-D**: `+1.106`
- **ADL**: `+0.104`
- **IADL**: `+0.297`
- **SPHUS**: `+0.287`
- **CASP**: `-2.177`
- **loneliness**: `+0.234`

These estimates are very stable across age controls.

## Interpretation
Spain-only results have the same sign pattern as the pooled sample:
- later statutory retirement reduces retirement;
- mental and functional health move in the adverse direction;
- loneliness is weaker but not entirely flat.

The coefficients are larger than in the pooled sample, which is expected because Spain has the most direct and gradual reform exposure in the available design.

## Implication
This is not a pooled-only artifact.  
Spain alone already carries the substantive result.

That makes the Spanish reform the natural main case for the paper, with Germany and France best used as:
- external validity,
- placebo-style support,
- or a pooled robustness appendix.

