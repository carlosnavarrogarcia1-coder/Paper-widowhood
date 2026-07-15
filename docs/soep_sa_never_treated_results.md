# SOEP Sun-Abraham Event Study With Never-Treated Controls

Estimator: interaction-weighted event study in the spirit of Sun and Abraham. Treated units are assigned to 10-year cohort bins by year of spouse death. Controls are ever-partnered individuals with no assigned spouse death in the observed panel. The model includes individual fixed effects, year fixed effects, and centered age squared. Reference event time is `t=-1`.

Implementation note: cohort-bin x event-time cells with fewer than 20 treated persons are omitted before aggregation. Event-time coefficients aggregate cohort-bin-specific coefficients using treated cell person counts as weights.

Support:

```
            group  persons   rows
    never_treated    36796 233825
treated_in_window     3626  23812
```

Selected coefficients:

```
              outcome  event_time      coef       se     t_stat  n_cohort_bins  n_cell_persons  n_model_persons
    life_satisfaction          -3  0.313954 0.038230   8.212266              5            2759            40105
    life_satisfaction          -2  0.187010 0.037610   4.972315              5            2798            40105
    life_satisfaction           0 -0.842890 0.053325 -15.806735              5            2075            40105
    life_satisfaction           1 -0.098408 0.049016  -2.007652              5            1954            40105
    life_satisfaction           2  0.140320 0.048542   2.890700              5            1786            40105
    life_satisfaction           3  0.284447 0.048510   5.863673              5            1609            40105
       worried_last4w          -3 -0.117461 0.033085  -3.550323              2            1215            30591
       worried_last4w          -2 -0.103058 0.031959  -3.224673              3            1327            30591
       worried_last4w           0  0.187284 0.039359   4.758290              3            1068            30591
       worried_last4w           1 -0.102975 0.038234  -2.693284              3            1039            30591
       worried_last4w           2 -0.137184 0.041356  -3.317152              3             991            30591
       worried_last4w           3 -0.217150 0.045976  -4.723171              3             920            30591
         happy_last4w          -3  0.167881 0.029126   5.764022              2            1214            30599
         happy_last4w          -2  0.136240 0.026506   5.139948              3            1326            30599
         happy_last4w           0 -0.795627 0.039677 -20.052453              3            1064            30599
         happy_last4w           1 -0.277225 0.038325  -7.233557              3            1034            30599
         happy_last4w           2 -0.090470 0.041339  -2.188480              3             992            30599
         happy_last4w           3 -0.039106 0.043872  -0.891369              3             919            30599
           sad_last4w          -3 -0.222428 0.035378  -6.287238              2            1214            30601
           sad_last4w          -2 -0.132755 0.033163  -4.003043              3            1328            30601
           sad_last4w           0  1.241623 0.043690  28.419190              3            1072            30601
           sad_last4w           1  0.496623 0.045011  11.033485              3            1043            30601
           sad_last4w           2  0.283159 0.046434   6.098085              3             994            30601
           sad_last4w           3  0.080740 0.049742   1.623170              3             922            30601
log_hh_postgov_income          -3 -0.003101 0.007140  -0.434360              5            2741            39961
log_hh_postgov_income          -2  0.002725 0.006306   0.432115              5            2791            39961
log_hh_postgov_income           0 -0.593162 0.015989 -37.098075              5            2064            39961
log_hh_postgov_income           1 -0.336048 0.010037 -33.481998              5            1958            39961
log_hh_postgov_income           2 -0.321144 0.011493 -27.941694              5            1790            39961
log_hh_postgov_income           3 -0.296298 0.011603 -25.537012              5            1611            39961
    widow_pension_any          -3 -0.007843 0.002939  -2.668372              5            2741            40014
    widow_pension_any          -2 -0.007054 0.002556  -2.759340              5            2791            40014
    widow_pension_any           0  0.457430 0.011017  41.521632              5            2066            40014
    widow_pension_any           1  0.710322 0.010292  69.013554              5            1958            40014
    widow_pension_any           2  0.728555 0.010509  69.324693              5            1790            40014
    widow_pension_any           3  0.741429 0.010711  69.224327              5            1612            40014
```

Outputs:

- `tables/soep_sa_never_treated_panel.parquet`
- `tables/soep_sa_never_treated_results.csv`
- `tables/soep_sa_never_treated_cells.csv`
- `tables/soep_sa_never_treated_support.csv`
- `figures/soep_sa_never_treated_wellbeing.png`
