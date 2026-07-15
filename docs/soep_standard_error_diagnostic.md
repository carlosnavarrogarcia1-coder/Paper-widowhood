# SOEP Standard Error Diagnostic

This diagnostic compares the current two-way FE event-study with and without `age_sq_centered`.

## Matrix Diagnostics

```
          outcome  include_age_sq  n_obs  n_persons  x_rank  x_cols  condition_number  min_singular  max_singular  resid_sd
life_satisfaction           False  23644       3617      10      10      2.688842e+05  1.927545e-04     51.828660  1.322568
life_satisfaction            True  23644       3617      11      11      3.500162e+07  1.927545e-04   6746.721342  1.320640
   worried_last4w           False  11602       2036      10      10      1.543422e+09  2.273209e-08     35.085218  0.732408
   worried_last4w            True  11602       2036      10      11      7.844007e+13  5.679844e-11   4455.273803  0.732326
     happy_last4w           False  11597       2036      10      10      1.677023e+09  2.091349e-08     35.072409  0.668630
     happy_last4w            True  11597       2036      10      11      6.564148e+13  6.791433e-11   4457.997151  0.667315
       sad_last4w           False  11620       2036      10      10      2.108388e+09  1.664300e-08     35.089902  0.784037
       sad_last4w            True  11620       2036      10      11      6.103255e+13  7.304812e-11   4458.313143  0.783622
```

## Key Event Coefficients

```
          outcome  include_age_sq  event_time      coef          se      t_stat  n_obs  n_persons
life_satisfaction           False          -2  0.221205  892.670704    0.000248  23644       3617
life_satisfaction           False           0 -0.876817  892.680982   -0.000982  23644       3617
life_satisfaction           False           1 -0.160933 1785.351940   -0.000090  23644       3617
life_satisfaction           False           2  0.043223 2678.022487    0.000016  23644       3617
life_satisfaction            True          -2  0.199660    0.039679    5.031900  23644       3617
life_satisfaction            True           0 -0.857831    0.050616  -16.947925  23644       3617
life_satisfaction            True           1 -0.122257    0.042163   -2.899612  23644       3617
life_satisfaction            True           2  0.102711    0.037658    2.727433  23644       3617
   worried_last4w           False          -2 -1.515224    0.033424  -45.333402  11602       2036
   worried_last4w           False           0  1.600843    0.037062   43.193998  11602       2036
   worried_last4w           False           1  2.723186    0.032003   85.092382  11602       2036
   worried_last4w           False           2  4.103078    0.029374  139.682307  11602       2036
   worried_last4w            True          -2 -0.125285    0.033417   -3.749184  11602       2036
   worried_last4w            True           0  0.211324    0.037057    5.702708  11602       2036
   worried_last4w            True           1 -0.056057    0.031991   -1.752268  11602       2036
   worried_last4w            True           2 -0.065936    0.029371   -2.244933  11602       2036
     happy_last4w           False          -2  0.538108    0.028171   19.101818  11597       2036
     happy_last4w           False           0 -1.196012    0.036869  -32.439724  11597       2036
     happy_last4w           False           1 -1.080299    0.030881  -34.983095  11597       2036
     happy_last4w           False           2 -1.294117    0.027859  -46.452951  11597       2036
     happy_last4w            True          -2  0.112028    0.028148    3.979950  11597       2036
     happy_last4w            True           0 -0.771418    0.036884  -20.914502  11597       2036
     happy_last4w            True           1 -0.230514    0.030846   -7.473058  11597       2036
     happy_last4w            True           2 -0.018961    0.027802   -0.682001  11597       2036
       sad_last4w           False          -2 -3.653250    0.034800 -104.979527  11620       2036
       sad_last4w           False           0  4.769455    0.040282  118.402256  11620       2036
       sad_last4w           False           1  7.543015    0.036417  207.126660  11620       2036
       sad_last4w           False           2 10.852645    0.032393  335.026396  11620       2036
       sad_last4w            True          -2 -0.084090    0.034788   -2.417213  11620       2036
       sad_last4w            True           0  1.201282    0.040284   29.820430  11620       2036
       sad_last4w            True           1  0.406153    0.036421   11.151496  11620       2036
       sad_last4w            True           2  0.147038    0.032381    4.540901  11620       2036
```
