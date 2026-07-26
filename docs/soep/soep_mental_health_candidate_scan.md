# SOEP Mental Health Candidate Variable Scan

This scan uses SOEP variable labels from the delivered design files and checks actual year coverage and widowhood event-time support.

```
                        candidate                                          label  first_year  last_year  n_years  n_t_minus2  n_t_minus1  n_t0  n_t1  n_t2
  life_satisfaction_today_plh0151                   Satisfaction With Life Today        1988       1988        1           1           0     1     1     0
current_life_satisfaction_plh0182                      Current Life Satisfaction        1984       2024       41        2798        2679  2075  1954  1786
      health_satisfaction_plh0171                       Satisfaction With Health        1984       2024       41        2801        2685  2076  1957  1785
       sleep_satisfaction_plh0172                        Satisfaction With Sleep        2008       2024       17        1220        1233  1020   974   927
       worried_own_health_plh0035                       Worried About Own Health        1999       2024       26        2099        2012  1557  1488  1370
           anxious_last4w_plh0185 Frequency of being worried in the last 4 weeks        2007       2024       18        1327        1343  1068  1039   991
             happy_last4w_plh0186   Frequency of being happy in the last 4 weeks        2007       2024       18        1326        1342  1064  1034   992
               sad_last4w_plh0187     Frequency of being sad in the last 4 weeks        2007       2024       18        1328        1343  1072  1043   994
            lonely_last4w_plh0407  Frequency of being lonely in the last 4 weeks        2021       2022        2          55         105    98    87    89
             lonely_often_plh0189                                         Lonely        1990       2023       11         550         535   478   416   412
  depressive_diagnosis_ple0019_v1                 Diagnosis: Depressive disorder        2009       2023        8          26          61    40    48    29
    complaints_depression_plh0340                         Complaints: Depression        2016       2023        4         205         243   225   211   194
   complaints_nervousness_plh0341                        Complaints: Nervousness        2016       2023        4         205         244   225   211   195
       cant_stop_worrying_plh0342                Complaints: Can't stop worrying        2016       2023        4         204         242   224   211   195
                         sf12_mcs                MCS: Summary Scale Mental (NBS)        2002       2024       16         926         873   695   695   644
        sf12_mental_health_mh_nbs                            Mental Health (NBS)        2002       2024       16         926         872   695   695   644
       sf12_role_emotional_re_nbs                           Role Emotional (NBS)        2002       2024       16         926         873   695   695   644
   sf12_social_functioning_sf_nbs                       Social Functioning (NBS)        2002       2024       16         926         873   695   695   644
             sf12_vitality_vt_nbs                                 Vitality (NBS)        2002       2024       16         926         873   695   695   644
```

Generated outputs:

- `tables/soep_mental_health_candidate_scan.csv`
- `tables/soep_mental_health_candidate_year_coverage.csv`
- `tables/soep_mental_health_candidate_event_support.csv`
