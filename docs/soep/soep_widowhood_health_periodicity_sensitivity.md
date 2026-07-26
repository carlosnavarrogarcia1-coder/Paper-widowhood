# SOEP Health Periodicity Sensitivity

SF-12 health measures are not observed in every SOEP year. This diagnostic avoids treating `t=-1` to `t=0` as a reliable paired contrast for SF-12 when the number of paired observations is nearly zero.

```
                 outcome  reference_event_time  target_event_time  n_persons  mean_change  se_change
       mental_health_mcs                    -2                  0        572    -8.518940   0.541928
       mental_health_mcs                    -2                  2        492    -0.142755   0.523598
       mental_health_mcs                    -2                  4        366     0.657692   0.616201
       mental_health_nbs                    -2                  0        572    -7.846635   0.502146
       mental_health_nbs                    -2                  2        492    -0.248232   0.497153
       mental_health_nbs                    -2                  4        366     0.600639   0.571100
     physical_health_pcs                    -2                  0        572     1.620859   0.364884
     physical_health_pcs                    -2                  2        492    -1.801251   0.406626
     physical_health_pcs                    -2                  4        366    -2.815446   0.513756
physical_functioning_nbs                    -2                  0        572    -0.666130   0.391241
physical_functioning_nbs                    -2                  2        492    -2.086257   0.424106
physical_functioning_nbs                    -2                  4        366    -2.698247   0.544465
       mental_health_mcs                    -1                  1        562    -1.182876   0.478357
       mental_health_mcs                    -1                  3        436     1.493196   0.554255
       mental_health_mcs                    -1                  5        323     1.739122   0.628549
       mental_health_nbs                    -1                  1        562    -1.097431   0.477135
       mental_health_nbs                    -1                  3        436     2.072848   0.564674
       mental_health_nbs                    -1                  5        323     1.966178   0.606660
     physical_health_pcs                    -1                  1        562    -0.447839   0.379277
     physical_health_pcs                    -1                  3        436    -0.602422   0.404441
     physical_health_pcs                    -1                  5        323    -2.348102   0.509267
physical_functioning_nbs                    -1                  1        562    -1.079238   0.394913
physical_functioning_nbs                    -1                  3        436    -0.909584   0.458380
physical_functioning_nbs                    -1                  5        323    -2.648190   0.532941
```

Output: `tables/soep_widowhood_health_periodicity_sensitivity.csv`
