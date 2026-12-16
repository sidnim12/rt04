# Depth sensitivity

The neighbour-feature search uses the five settings in depth_grid.csv, selected on July 2024 raw WAPE. Fixed depth 6 versus 4 at 160 trees and learning rate 0.08. A wider hyperparameter search was pruned for this screen.

```text
                raw_wape   wape  primary  coverage  gain_pp  wape_gain_low_pp  wape_gain_high_pp  fit_predict_seconds
model                                                                                                                
incumbent         0.3975 0.3944   0.6853    0.7777   0.0000            0.0000             0.0000              25.2310
depth4            0.4085 0.4035   0.6754    0.7689  -0.9092           -1.7584            -0.0877              17.4873
tuned_neighbor    0.3911 0.3946   0.6884    0.7874  -0.0217           -1.3667             1.2546              49.0600
```

