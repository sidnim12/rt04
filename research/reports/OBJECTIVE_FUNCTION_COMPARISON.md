# CatBoost training objectives

Raw MAE and median quantile target the conditional median. Squared loss targets a conditional mean on its training scale. Each estimator has its own January 2025 calibration residuals.

```text
             raw_wape   wape  primary  coverage  gain_pp  wape_gain_low_pp  wape_gain_high_pp  fit_predict_seconds
model                                                                                                             
incumbent      0.3975 0.3944   0.6853    0.7777   0.0000            0.0000             0.0000              25.2310
raw_mae        0.4124 0.4112   0.6682    0.7659  -1.6797           -2.6092            -0.7201              25.1071
raw_median     0.4124 0.4112   0.6682    0.7659  -1.6797           -2.6092            -0.7201              25.6324
raw_rmse       0.4276 0.4188   0.6613    0.7622  -2.4358           -4.2440            -0.7175              26.4049
huber          0.4054 0.4172   0.6682    0.7818  -2.2821           -3.8470            -0.7938              26.5276
poisson        0.4242 0.4264   0.6526    0.7607  -3.2041           -5.6717            -0.9625              30.4434
bias_adjust    0.4468 0.3944   0.6853    0.7777   0.0000           -0.0000             0.0000                  NaN
```

