# SOEP Mental Wellbeing Outcomes - First Results

Date: 2026-07-05

## Outcomes Added

The following SOEP outcomes were added to `SOEP/scripts/soep_widowhood_event_study.py`:

- `life_satisfaction`: `plh0182`, Current Life Satisfaction, 0-10, higher is better.
- `worried_last4w`: `plh0185`, Frequency of being worried/anxious in the last 4 weeks, 1-5, higher is worse.
- `happy_last4w`: `plh0186`, Frequency of being happy in the last 4 weeks, 1-5, higher is better.
- `sad_last4w`: `plh0187`, Frequency of being sad in the last 4 weeks, 1-5, higher is worse.

## Event-Time Support

```
event_time  life_satisfaction  worried  happy  sad
-2          2798               1327     1326   1328
-1          2679               1343     1342   1343
 0          2075               1068     1064   1072
 1          1954               1039     1034   1043
 2          1786                991      992    994
```

The support is adequate for all four outcomes, especially life satisfaction.

## Paired Changes Relative To t=-1

These are individual-level paired changes and are currently the most transparent diagnostic results.

```
outcome              t=0       t=+1      t=+2
life_satisfaction   -0.861    -0.145    +0.044
worried_last4w      +0.194    -0.082    -0.089
happy_last4w        -0.786    -0.303    -0.115
sad_last4w          +1.235    +0.499    +0.315
```

Interpretation:

- Life satisfaction drops sharply in the year of widowhood and largely recovers by `t=+2`.
- Sadness increases very strongly at `t=0` and remains elevated, though much less so, at `t=+1/+2`.
- Happiness falls strongly at `t=0` and gradually recovers.
- Worry/anxiety rises modestly at `t=0`, with no persistent positive increase afterward.

## Event-Study Caution

The two-way fixed-effects event-study output is coherent for `life_satisfaction`, but the affect outcomes (`worried_last4w`, `happy_last4w`, `sad_last4w`) show implausibly large standard errors in the current FE implementation. This appears to be a specification/numerical issue rather than a lack of support, because the paired changes have good sample sizes and plausible magnitudes.

Current working recommendation:

- Use `life_satisfaction` as the main annual wellbeing outcome.
- Use `sad_last4w`, `happy_last4w`, and `worried_last4w` as secondary affect outcomes after re-estimating them with a cleaner annual-outcome specification.
- Keep SF-12 MCS separate because its periodicity differs from these annual wellbeing/affect variables.
