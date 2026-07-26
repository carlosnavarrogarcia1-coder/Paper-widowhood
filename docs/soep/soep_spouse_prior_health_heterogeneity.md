# SOEP Heterogeneity By Spouse Prior Health

Spouse prior health is measured using the deceased partner's `pl.ple0008` current health before death. The preferred measure is partner health at `death_year - 1`; if missing, partner health at `death_year - 2` is used.

Groups:

- `good_fair`: spouse prior health 1-3: very good, good, satisfactory.
- `poor_bad`: spouse prior health 4-5: poor, bad.

## Assignment Support

```
spouse_prior_health_group spouse_prior_health_timing  persons
                good_fair                        t-1      974
                good_fair                        t-2      185
                  missing                    missing     1533
                 poor_bad                        t-1     1737
                 poor_bad                        t-2      252
```

## Paired Changes Relative To Survivor t=-1

```
          outcome spouse_prior_health_group  target_event_time  n_persons  mean_change  se_change
life_satisfaction                 good_fair                  0        504    -1.357143   0.109465
life_satisfaction                 good_fair                  1        478    -0.592050   0.092986
life_satisfaction                 good_fair                  2        430    -0.434884   0.095138
life_satisfaction                  poor_bad                  0       1044    -0.698276   0.075360
life_satisfaction                  poor_bad                  1        968     0.117769   0.069770
life_satisfaction                  poor_bad                  2        877     0.299886   0.069941
   worried_last4w                 good_fair                  0        265     0.396226   0.078344
   worried_last4w                 good_fair                  1        244     0.077869   0.070359
   worried_last4w                 good_fair                  2        208     0.125000   0.076314
   worried_last4w                  poor_bad                  0        566     0.139576   0.052695
   worried_last4w                  poor_bad                  1        506    -0.114625   0.054369
   worried_last4w                  poor_bad                  2        450    -0.135556   0.055427
     happy_last4w                 good_fair                  0        267    -0.992509   0.084739
     happy_last4w                 good_fair                  1        244    -0.512295   0.074938
     happy_last4w                 good_fair                  2        209    -0.291866   0.083238
     happy_last4w                  poor_bad                  0        563    -0.763766   0.053143
     happy_last4w                  poor_bad                  1        504    -0.283730   0.052187
     happy_last4w                  poor_bad                  2        450    -0.075556   0.053181
       sad_last4w                 good_fair                  0        267     1.674157   0.082266
       sad_last4w                 good_fair                  1        246     0.857724   0.084860
       sad_last4w                 good_fair                  2        209     0.679426   0.092694
       sad_last4w                  poor_bad                  0        567     1.105820   0.059382
       sad_last4w                  poor_bad                  1        508     0.421260   0.063050
       sad_last4w                  poor_bad                  2        452     0.221239   0.062719
mental_health_mcs                 good_fair                  0          2    -2.544997  27.417342
mental_health_mcs                 good_fair                  1        176    -3.390848   0.808211
mental_health_mcs                 good_fair                  2          1    25.944847        NaN
mental_health_mcs                  poor_bad                  0          0          NaN        NaN
mental_health_mcs                  poor_bad                  1        328    -0.214342   0.639980
mental_health_mcs                  poor_bad                  2          0          NaN        NaN
```

Generated outputs:

- `tables/soep_spouse_prior_health_assignment.csv`
- `tables/soep_spouse_prior_health_support.csv`
- `tables/soep_spouse_prior_health_event_support.csv`
- `tables/soep_spouse_prior_health_pairwise_changes.csv`
- `tables/soep_spouse_prior_health_raw_means.csv`
