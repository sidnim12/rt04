# Feature ablation

Price and historical demand summaries use fully matured launches at each product date. Calendar uses season by subcategory. Marketing uses campaign by launch age.

```text
             raw_wape   wape  primary  coverage  gain_pp  wape_gain_low_pp  wape_gain_high_pp  fit_predict_seconds
model                                                                                                             
incumbent      0.3975 0.3944   0.6853    0.7777   0.0000            0.0000             0.0000              25.2310
price          0.3941 0.3915   0.6832    0.7629   0.2924           -0.4908             1.1180              26.6966
calendar       0.3852 0.3847   0.6962    0.7851   0.9722           -0.0545             1.9703              27.6295
marketing      0.3955 0.3930   0.6812    0.7626   0.1431           -0.5397             0.8491              30.2860
momentum       0.3998 0.3992   0.6701    0.7415  -0.4853           -1.7869             0.6069              28.3748
interaction    0.3976 0.3931   0.6845    0.7726   0.1279           -0.4589             0.7400              26.8890
```

