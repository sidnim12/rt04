# Boosting comparison

All three models use log-unit regression with separate trajectory calibration. One-hot column vocabularies for the alternatives are fitted on the training rows.

```text
           raw_wape   wape  primary  coverage  gain_pp  wape_gain_low_pp  wape_gain_high_pp  fit_predict_seconds
model                                                                                                           
incumbent    0.3975 0.3944   0.6853    0.7777   0.0000            0.0000             0.0000              25.2310
xgb          0.3976 0.3955   0.6889    0.7877  -0.1096           -2.0144             1.7709               2.0023
lgb          0.3812 0.3821   0.6982    0.7814   1.2243           -1.3381             3.7364               0.7761
```

