# Rolling accuracy study

Within the shared team screen, the lowest WAPE belongs to inner_blend (37.62%). The July 2024 ensemble selection chose equal parts CatBoost and LightGBM. This challenger gained 1.82 percentage points pooled, with weaker results in both 2026 windows. Recommend an independent prospective comparison before replacing the incumbent.

[Verification, buyer outputs and frozen comparison](ACCURACY_PHASE_DECISION.md)

The highest-error 10% of SKUs contribute 38.3% of absolute error. The aggregate signed bias is -10.1%. Week 1 has the highest WAPE at 43.2%. These are descriptive findings on the incumbent.

Four previously inspected quarters, 338 products. Confidence intervals resample whole launch Mondays and do not adjust for model selection. Nine incoming products have unseen material or colour. One calibration cohort supplies the trajectory distribution. Hidden evaluation and independent seasonal replication are unavailable.

```text
                  raw_wape   wape  primary  coverage  gain_pp  wape_gain_low_pp  wape_gain_high_pp  fit_predict_seconds
model                                                                                                                  
inner_blend         0.3793 0.3762   0.7022    0.7811   1.8164            0.5697             3.0079              36.7007
lgb                 0.3812 0.3821   0.6982    0.7814   1.2243           -1.3381             3.7364               0.7761
calendar            0.3852 0.3847   0.6962    0.7851   0.9722           -0.0545             1.9703              27.6295
blend               0.3891 0.3850   0.6928    0.7751   0.9425           -0.0574             1.9550                  NaN
neighbor_curve      0.3858 0.3861   0.6973    0.7988   0.8259           -0.5778             2.1500              27.6435
shape               0.3912 0.3892   0.6855    0.7659   0.5159            0.0217             1.0785                  NaN
novelty             0.3943 0.3914   0.6897    0.7822   0.3020           -0.5301             1.0976              25.0727
price               0.3941 0.3915   0.6832    0.7629   0.2924           -0.4908             1.1180              26.6966
marketing           0.3955 0.3930   0.6812    0.7626   0.1431           -0.5397             0.8491              30.2860
interaction         0.3976 0.3931   0.6845    0.7726   0.1279           -0.4589             0.7400              26.8890
selective           0.3957 0.3935   0.6835    0.7722   0.0927           -0.5483             0.7255                  NaN
bias_adjust         0.4468 0.3944   0.6853    0.7777   0.0000           -0.0000             0.0000                  NaN
incumbent           0.3975 0.3944   0.6853    0.7777   0.0000            0.0000             0.0000              25.2310
inner_selected      0.3911 0.3946   0.6884    0.7874  -0.0217           -1.3667             1.2546                  NaN
tuned_neighbor      0.3911 0.3946   0.6884    0.7874  -0.0217           -1.3667             1.2546              49.0600
neighbor            0.3911 0.3946   0.6884    0.7874  -0.0217           -1.3667             1.2546              24.6133
xgb                 0.3976 0.3955   0.6889    0.7877  -0.1096           -2.0144             1.7709               2.0023
price_correction    0.3967 0.3959   0.6837    0.7740  -0.1499           -0.6952             0.3414              36.7007
residual            0.3978 0.3978   0.6792    0.7674  -0.3380           -1.0289             0.3755                  NaN
momentum            0.3998 0.3992   0.6701    0.7415  -0.4853           -1.7869             0.6069              28.3748
depth4              0.4085 0.4035   0.6754    0.7689  -0.9092           -1.7584            -0.0877              17.4873
raw_mae             0.4124 0.4112   0.6682    0.7659  -1.6797           -2.6092            -0.7201              25.1071
raw_median          0.4124 0.4112   0.6682    0.7659  -1.6797           -2.6092            -0.7201              25.6324
huber               0.4054 0.4172   0.6682    0.7818  -2.2821           -3.8470            -0.7938              26.5276
raw_rmse            0.4276 0.4188   0.6613    0.7622  -2.4358           -4.2440            -0.7175              26.4049
poisson             0.4242 0.4264   0.6526    0.7607  -3.2041           -5.6717            -0.9625              30.4434
custom12            0.4305 0.4290   0.6521    0.7596  -3.4582           -5.1948            -1.6681                  NaN
custom25            0.4366 0.4354   0.6564    0.7951  -4.1050           -5.9801            -2.2247                  NaN
custom5             0.4401 0.4439   0.6432    0.7618  -4.9523           -7.3801            -2.7520                  NaN
gower25             0.5674 0.5530   0.5651    0.8025 -15.8560          -19.1667           -12.5210                  NaN
gower12             0.5730 0.5574   0.5612    0.7966 -16.2988          -19.7141           -12.8829                  NaN
gower5              0.6030 0.5849   0.5377    0.8014 -19.0525          -23.3444           -15.1724                  NaN
```

