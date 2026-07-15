# Spain Pension Reform: Social Adjustment Results

This note summarizes the first pass on the new social-adjustment idea using the Spanish SHARE sample.

## Question

Does the gradual Spanish pension reform reconfigure social adjustment in later life?

Outcomes tested:

- `formal_home_care`
- `any_formal_care`
- `has_weekly_child_contact`
- `best_child_contact`
- `loneliness`
- `n_children_close_25km`

## Main reduced-form result

Using statutory eligibility with age fixed effects, wave fixed effects, and cohort fixed effects:

- `formal_home_care`: essentially null
- `any_formal_care`: essentially null
- `has_weekly_child_contact`: essentially null
- `best_child_contact`: essentially null
- `loneliness`: essentially null
- `n_children_close_25km`: positive under the simplest age controls, but not stable under richer cohort-age trends

## IV retirement results

Instrumenting `retired` with `eligible_legal` gives:

- `formal_home_care`: negative but not robustly significant
- `any_formal_care`: negative but not robustly significant
- `has_weekly_child_contact`: near zero
- `best_child_contact`: near zero
- `loneliness`: near zero

## Heterogeneity

The only recurring borderline pattern is that the formal-care response appears somewhat more negative for the manual-career subgroup, but this is not strong enough to support a standalone paper claim.

## Interpretation

The Spanish pension reform seems to be a strong treatment for retirement timing, but it is not producing a clean, robust social-adjustment response in the available SHARE outcomes.

## Practical conclusion

The reform-based social-adjustment paper is not strong enough yet to be the next main project.

The next useful move is either:

1. broaden the social question, or
2. switch to a different social treatment that has stronger empirical leverage in SHARE.
