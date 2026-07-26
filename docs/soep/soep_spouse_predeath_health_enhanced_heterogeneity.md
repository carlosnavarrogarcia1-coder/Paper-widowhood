# SOEP Enhanced Spouse Pre-Death Health Heterogeneity

This module compares the original self-rated-health split with standardized SF-12 physical health measures for the deceased spouse before death.

Group definitions:

```
               group_var                measure                                                                                                  definition
        spouse_srh_group    pl_ple0008_predeath                                                   Self-rated current health: 1-3 good/fair vs 4-5 poor/bad.
spouse_pcs_tercile_group    health_pcs_predeath   SF-12 physical component: bottom tercile vs top tercile among observed spouses; cutpoints 30.702, 40.009.
 spouse_pf_tercile_group health_pf_nbs_predeath SF-12 physical functioning: bottom tercile vs top tercile among observed spouses; cutpoints 27.250, 42.802.
 spouse_gh_tercile_group health_gh_nbs_predeath       SF-12 general health: bottom tercile vs top tercile among observed spouses; cutpoints 35.228, 45.610.
```

Support:

```
               group_var          group  persons
        spouse_srh_group      good_fair     1159
        spouse_srh_group        missing     1533
        spouse_srh_group       poor_bad     1989
spouse_pcs_tercile_group    high_health      719
spouse_pcs_tercile_group     low_health      665
spouse_pcs_tercile_group middle_missing     3297
 spouse_pf_tercile_group    high_health      824
 spouse_pf_tercile_group     low_health     1013
 spouse_pf_tercile_group middle_missing     2844
 spouse_gh_tercile_group    high_health      859
 spouse_gh_tercile_group     low_health     1191
 spouse_gh_tercile_group middle_missing     2631
```

Selected paired changes relative to survivor `t=-1`:

```
               group_var           outcome       group  target_event_time  n_persons  mean_change  se_change
        spouse_srh_group life_satisfaction   good_fair                  0        504    -1.357143   0.109465
        spouse_srh_group life_satisfaction   good_fair                  1        478    -0.592050   0.092986
        spouse_srh_group life_satisfaction   good_fair                  2        430    -0.434884   0.095138
        spouse_srh_group life_satisfaction    poor_bad                  0       1044    -0.698276   0.075360
        spouse_srh_group life_satisfaction    poor_bad                  1        968     0.117769   0.069770
        spouse_srh_group life_satisfaction    poor_bad                  2        877     0.299886   0.069941
        spouse_srh_group    worried_last4w   good_fair                  0        265     0.396226   0.078344
        spouse_srh_group    worried_last4w   good_fair                  1        244     0.077869   0.070359
        spouse_srh_group    worried_last4w   good_fair                  2        208     0.125000   0.076314
        spouse_srh_group    worried_last4w    poor_bad                  0        566     0.139576   0.052695
        spouse_srh_group    worried_last4w    poor_bad                  1        506    -0.114625   0.054369
        spouse_srh_group    worried_last4w    poor_bad                  2        450    -0.135556   0.055427
        spouse_srh_group      happy_last4w   good_fair                  0        267    -0.992509   0.084739
        spouse_srh_group      happy_last4w   good_fair                  1        244    -0.512295   0.074938
        spouse_srh_group      happy_last4w   good_fair                  2        209    -0.291866   0.083238
        spouse_srh_group      happy_last4w    poor_bad                  0        563    -0.763766   0.053143
        spouse_srh_group      happy_last4w    poor_bad                  1        504    -0.283730   0.052187
        spouse_srh_group      happy_last4w    poor_bad                  2        450    -0.075556   0.053181
        spouse_srh_group        sad_last4w   good_fair                  0        267     1.674157   0.082266
        spouse_srh_group        sad_last4w   good_fair                  1        246     0.857724   0.084860
        spouse_srh_group        sad_last4w   good_fair                  2        209     0.679426   0.092694
        spouse_srh_group        sad_last4w    poor_bad                  0        567     1.105820   0.059382
        spouse_srh_group        sad_last4w    poor_bad                  1        508     0.421260   0.063050
        spouse_srh_group        sad_last4w    poor_bad                  2        452     0.221239   0.062719
spouse_pcs_tercile_group life_satisfaction high_health                  0        340    -1.326471   0.132344
spouse_pcs_tercile_group life_satisfaction high_health                  1        324    -0.490741   0.119120
spouse_pcs_tercile_group life_satisfaction high_health                  2        287    -0.376307   0.112636
spouse_pcs_tercile_group life_satisfaction  low_health                  0        368    -0.845109   0.127054
spouse_pcs_tercile_group life_satisfaction  low_health                  1        336     0.002976   0.111565
spouse_pcs_tercile_group life_satisfaction  low_health                  2        301     0.239203   0.110409
spouse_pcs_tercile_group    worried_last4w high_health                  0        247     0.368421   0.081083
spouse_pcs_tercile_group    worried_last4w high_health                  1        235    -0.055319   0.077734
spouse_pcs_tercile_group    worried_last4w high_health                  2        204    -0.009804   0.083680
spouse_pcs_tercile_group    worried_last4w  low_health                  0        267     0.134831   0.077914
spouse_pcs_tercile_group    worried_last4w  low_health                  1        239    -0.108787   0.079904
spouse_pcs_tercile_group    worried_last4w  low_health                  2        213    -0.107981   0.079377
spouse_pcs_tercile_group      happy_last4w high_health                  0        248    -0.923387   0.087552
spouse_pcs_tercile_group      happy_last4w high_health                  1        235    -0.442553   0.074104
spouse_pcs_tercile_group      happy_last4w high_health                  2        205    -0.312195   0.076387
spouse_pcs_tercile_group      happy_last4w  low_health                  0        266    -0.785714   0.076894
spouse_pcs_tercile_group      happy_last4w  low_health                  1        237    -0.282700   0.074694
spouse_pcs_tercile_group      happy_last4w  low_health                  2        213    -0.075117   0.074822
spouse_pcs_tercile_group        sad_last4w high_health                  0        249     1.558233   0.083389
spouse_pcs_tercile_group        sad_last4w high_health                  1        236     0.677966   0.086141
spouse_pcs_tercile_group        sad_last4w high_health                  2        204     0.524510   0.095144
spouse_pcs_tercile_group        sad_last4w  low_health                  0        266     1.105263   0.090007
spouse_pcs_tercile_group        sad_last4w  low_health                  1        240     0.370833   0.092425
spouse_pcs_tercile_group        sad_last4w  low_health                  2        214     0.308411   0.096406
```

Generated outputs:

- `tables/soep_spouse_predeath_health_enhanced_support.csv`
- `tables/soep_spouse_predeath_health_enhanced_pairwise_changes.csv`
- `tables/soep_spouse_predeath_health_enhanced_raw_means.csv`
- `figures/soep_spouse_predeath_health_pairwise_srh.png`
- `figures/soep_spouse_predeath_health_pairwise_pcs.png`
