# Forecast blends

The fixed blend combines CatBoost with XGBoost. The inner-selected blend combines CatBoost with LightGBM equally in units. Each has its own calibration. No outer-fold weight optimization.

```text
                  raw_wape   wape  primary  coverage  gain_pp  wape_gain_low_pp  wape_gain_high_pp  fit_predict_seconds
model                                                                                                                  
incumbent           0.3975 0.3944   0.6853    0.7777   0.0000            0.0000             0.0000              25.2310
xgb                 0.3976 0.3955   0.6889    0.7877  -0.1096           -2.0144             1.7709               2.0023
blend               0.3891 0.3850   0.6928    0.7751   0.9425           -0.0574             1.9550                  NaN
inner_blend         0.3793 0.3762   0.7022    0.7811   1.8164            0.5697             3.0079              36.7007
price_correction    0.3967 0.3959   0.6837    0.7740  -0.1499           -0.6952             0.3414              36.7007
selective           0.3957 0.3935   0.6835    0.7722   0.0927           -0.5483             0.7255                  NaN
```

