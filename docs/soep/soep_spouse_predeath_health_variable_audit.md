# SOEP Spouse Pre-Death Health Variable Audit

This audit checks candidate measures of the deceased spouse's health at `death_year - 1`, falling back to `death_year - 2` when `t-1` is missing.

Candidate coverage:

```
 table variable                                                         label     direction  n_tminus1  n_tminus2_only  n_any_predeath  share_any_predeath  mean_predeath  sd_predeath
    pl  plh0171                                      Satisfaction With Health higher_better       3105             430            3535            0.755181       3.872984     2.712396
    pl  ple0008                                                Current Health  higher_worse       2711             437            3148            0.672506       3.856417     1.006667
    pl  plh0035                                      Worried About Own Health  higher_worse       2271             357            2628            0.561419       1.511416     0.649634
health      bmi                                               Body-Mass-Index    nonmissing        990            1131            2121            0.453108      26.421176     5.168333
health   gh_nbs                                          General Health (NBS) higher_better        955            1095            2050            0.437941      38.023965    10.418386
health      mcs                               MCS: Summary Scale Mental (NBS) higher_better        955            1095            2050            0.437941      46.298727    12.949714
health      pcs                             PCS: Summary Scale Physical (NBS) higher_better        955            1095            2050            0.437941      36.587387     9.825323
health   pf_nbs                                    Physical Functioning (NBS) higher_better        955            1095            2050            0.437941      36.293364    10.519123
health   rp_nbs                                           Role Physical (NBS) higher_better        955            1095            2050            0.437941      37.752890    11.813311
health   vt_nbs                                                Vitality (NBS) higher_better        955            1095            2050            0.437941      41.493955    10.831164
health   bp_nbs                                             Bodily Pain (NBS) higher_better        954            1095            2049            0.437727      41.879996    11.795243
health   mh_nbs                                           Mental Health (NBS) higher_better        954            1095            2049            0.437727      47.438540    11.577298
    pl  plc0446                                          Degree Of Disability  higher_worse        486             410             896            0.191412       1.925223     0.263178
    pl  plb0260                                                   Absent Sick  higher_worse          3               7              10            0.002136       7.200000     8.202980
    pl  plb0255                                     Absent Sick Previous Year  higher_worse          3               5               8            0.001709      20.750000    18.351722
    pl  plc0597 Sickness benefit received from health insurance previous year  positive_bad          2               1               3            0.000641       1.000000     0.000000
    pl  plc0595             Sickness benefit from health insurance last month  positive_bad          2               0               2            0.000427       1.000000     0.000000
```

Interpretation notes:

- `health` variables are SF-12 derived scales and BMI. They are closer to objective/standardized health measures, but are not annual in all SOEP years.
- `pl.ple0008` is self-rated current health and has the strongest annual coverage.
- Sickness benefit, disability, and sick leave variables are more objective but may be employment- or benefit-system conditional, so they should be used as robustness/mechanism rather than the main anticipability split unless support is strong.
