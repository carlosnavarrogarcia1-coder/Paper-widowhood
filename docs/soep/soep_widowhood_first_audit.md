# SOEP widowhood event-study first audit

Construction: survivor is linked to the partner observed before death using `pgen.pgpartnr`; partner death year comes from `ppathl.todjahr`; the survivor is then followed in all available SOEP person-years.

Main outputs:

- `tables/soep_widowhood_event_time_support.csv`
- `tables/soep_widowhood_event_study_results.csv`
- `tables/soep_widowhood_pairwise_changes.csv`
- `tables/soep_widowhood_variable_audit.csv`
- `figures/soep_widowhood_event_study_main.png`

Variable audit correction dated 2026-07-05: the initial exploratory run incorrectly read `d11101` as household income, but SOEP labels it as age; the corrected household income variable is `i11102`. The initial run also used `plh0173` as self-rated health, but SOEP labels it as satisfaction with work; the corrected self-rated health variable is `ple0008`.

Event-study coefficients at t=0, t=+1 and t=+2:

```
                 outcome  event_time      coef       se  n_persons
       mental_health_mcs           0 -6.983703 0.359008       2475
       mental_health_mcs           1 -0.986174 0.412138       2475
       mental_health_mcs           2  1.171192 0.274178       2475
       mental_health_nbs           0 -6.305800 0.322371       2475
       mental_health_nbs           1 -0.991109 0.405297       2475
       mental_health_nbs           2  0.941057 0.261898       2475
     physical_health_pcs           0  2.290106 0.229488       2475
     physical_health_pcs           1  0.635486 0.328020       2475
     physical_health_pcs           2 -0.594299 0.229070       2475
physical_functioning_nbs           0  0.313267 0.230253       2475
physical_functioning_nbs           1  0.015757 0.342428       2475
physical_functioning_nbs           2 -0.343006 0.237997       2475
  self_rated_health_good           0 -0.022398 0.009436       3357
  self_rated_health_good           1  0.000558 0.009336       3357
  self_rated_health_good           2 -0.010458 0.009044       3357
     health_satisfaction           0 -0.125247 0.044065       3619
     health_satisfaction           1 -0.029786 0.044242       3619
     health_satisfaction           2 -0.025793 0.042967       3619
       life_satisfaction           0 -0.857830 0.050616       3617
       life_satisfaction           1 -0.122257 0.042163       3617
       life_satisfaction           2  0.102711 0.037658       3617
          worried_last4w           0  0.211324 0.037057       2036
          worried_last4w           1 -0.056057 0.031991       2036
          worried_last4w           2 -0.065936 0.029371       2036
            happy_last4w           0 -0.771418 0.036884       2036
            happy_last4w           1 -0.230514 0.030846       2036
            happy_last4w           2 -0.018961 0.027802       2036
              sad_last4w           0  1.201282 0.040284       2036
              sad_last4w           1  0.406153 0.036421       2036
              sad_last4w           2  0.147038 0.032381       2036
   log_hh_postgov_income           0 -0.596350 0.015268       3606
   log_hh_postgov_income           1 -0.340290 0.008285       3606
   log_hh_postgov_income           2 -0.328530 0.008441       3606
       widow_pension_any           0  0.461334 0.010352       3606
       widow_pension_any           1  0.713080 0.007917       3606
       widow_pension_any           2  0.732333 0.006690       3606
```

Pairwise changes from t=-1:

```
                 outcome  event_time  n_persons   mean_change  se_change
       mental_health_mcs           0          3 -1.125596e+01  18.067959
       mental_health_mcs           1        562 -1.182876e+00   0.478357
       mental_health_mcs           2          2  1.581551e+01  10.129339
       mental_health_nbs           0          3 -6.357829e-07  12.212994
       mental_health_nbs           1        562 -1.097431e+00   0.477135
       mental_health_nbs           2          2  1.831949e+01   0.000002
     physical_health_pcs           0          3 -5.628715e+00   1.017969
     physical_health_pcs           1        562 -4.478392e-01   0.379277
     physical_health_pcs           2          2 -3.962496e+00  13.109011
physical_functioning_nbs           0          3 -5.184032e+00   6.857832
physical_functioning_nbs           1        562 -1.079238e+00   0.394913
physical_functioning_nbs           2          2  7.776051e+00   7.776051
  self_rated_health_good           0       1645 -2.066869e-02   0.010590
  self_rated_health_good           1       1573 -6.357279e-03   0.011410
  self_rated_health_good           2       1407 -7.107321e-03   0.012272
     health_satisfaction           0       1956 -1.635992e-01   0.048867
     health_satisfaction           1       1832 -1.075328e-01   0.053060
     health_satisfaction           2       1653 -1.076830e-01   0.056213
       life_satisfaction           0       1949 -8.609543e-01   0.056354
       life_satisfaction           1       1822 -1.448957e-01   0.052697
       life_satisfaction           2       1650  4.424242e-02   0.052975
          worried_last4w           0        955  1.937173e-01   0.041580
          worried_last4w           1        861 -8.246225e-02   0.040310
          worried_last4w           2        750 -8.933333e-02   0.041832
            happy_last4w           0        953 -7.859391e-01   0.041894
            happy_last4w           1        858 -3.030303e-01   0.039671
            happy_last4w           2        750 -1.146667e-01   0.041557
              sad_last4w           0        958  1.234864e+00   0.045979
              sad_last4w           1        865  4.994220e-01   0.047641
              sad_last4w           2        753  3.147410e-01   0.048979
   log_hh_postgov_income           0       1935 -5.939695e-01   0.016623
   log_hh_postgov_income           1       1808 -3.232086e-01   0.010345
   log_hh_postgov_income           2       1635 -3.160028e-01   0.012145
       widow_pension_any           0       1937  4.512132e-01   0.011356
       widow_pension_any           1       1808  7.168142e-01   0.010685
       widow_pension_any           2       1635  7.314985e-01   0.011066
```
