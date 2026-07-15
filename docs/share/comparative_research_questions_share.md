# Comparison of Three Research Questions

This note compares the three closest empirical questions available in the current SHARE setup.

## 1. Does statutory eligibility change retirement timing?

This is the cleanest design.

- Spain first stage: `eligible_legal -> retired = 0.234` (`SE 0.047`, `F ≈ 25.1`)
- The event-study is strong after eligibility and already starts moving before the threshold, which is consistent with planning around the reform.

**Interpretation:** the reform clearly shifts retirement timing. This is the most defensible causal object in the current data.

## 2. Does statutory eligibility change health and wellbeing?

The reduced-form health results are mixed.

### Spain reduced form

- `EURO-D`: `-0.666` (`SE 0.274`)
- `SPHUS`: `-0.008` (`SE 0.096`)
- `ADL`: `-0.026` (`SE 0.044`)
- `IADL`: `-0.132` (`SE 0.108`)
- `CASP`: `0.693` (`SE 0.577`)
- `Loneliness`: `-0.129` (`SE 0.121`)

**Interpretation:** the only clear reduced-form signal is depressive symptoms. The broader health measures are mostly flat.

### Spain 2SLS retirement effect

- `EURO-D`: `-2.360`
- `SPHUS`: `0.330`
- `ADL`: `-0.103`
- `IADL`: `-0.407`
- `CASP`: `5.716`
- `Loneliness`: `0.011`

**Interpretation:** the IV magnitudes are consistent with a meaningful retirement effect on mental wellbeing, but the identifying exclusion is stronger than in the reduced form. This is better as a complement than as the headline result.

## 3. Does anticipation or planning show up before eligibility?

There is no direct expectations variable in the current consolidated SHARE panel, so this cannot be estimated cleanly as a separate outcome.

The closest proxy is the retirement event-study:

- Spain `retired` event bins relative to `[-12,-7]`:
  - `[-48,-37]`: `-0.410`
  - `[-36,-25]`: `-0.318`
  - `[-24,-13]`: `-0.156`
  - `[-6,-1]`: `0.068`
  - `0`: `0.226`
  - `[1,6]`: `0.317`
  - `[7,12]`: `0.313`
  - `[13,24]`: `0.457`
  - `[25,36]`: `0.623`

**Interpretation:** retirement starts adjusting well before the statutory cutoff. That is evidence of anticipation in behaviour, not a separate planning outcome.

## Bottom line

If the goal is a publishable paper with the current data:

1. **Retirement timing** is the strongest identification.
2. **Depressive symptoms** are the strongest health result.
3. **Planning/anticipation** is visible only indirectly through the pre-eligibility retirement pattern.

The cleanest main story remains: statutory eligibility moves retirement strongly, and the clearest health response is in depressive symptoms rather than broad physical health.
