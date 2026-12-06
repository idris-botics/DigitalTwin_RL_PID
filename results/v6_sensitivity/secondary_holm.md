# Pre-specified secondary comparisons, Holm-adjusted (PRE-VALIDATION, simulation only)

Paired return differences on feasible scenarios; Holm over the 11 comparisons marked secondary.

| regime | comparison (A minus B) | n | median difference [95 % CI] | p (Wilcoxon) | p Holm |
|---|---|---|---|---|---|
| static | ppo − best_constant_ext | 195 | +0.022 [+0.016, +0.032] | 1.55e-12 | primary |
| static | ppo − scenario_fit | 195 | -0.106 [-0.151, -0.049] | 0.947 | 1 |
| static | best_constant_ext − best_constant | 195 | -0.003 [-0.008, +0.004] | 0.103 | 0.617 |
| static | scenario_fit − best_constant | 195 | +0.142 [+0.090, +0.163] | 0.051 | 0.357 |
| changes | ppo − best_constant_ext | 180 | +0.040 [-0.011, +0.087] | 0.555 | 1 |
| changes | ppo − scenario_fit | 180 | +0.026 [-0.041, +0.079] | 0.548 | 1 |
| changes | best_constant_ext − best_constant | 180 | +0.597 [+0.398, +0.845] | 1.9e-11 | 1.9e-10 |
| changes | scenario_fit − best_constant | 180 | +0.745 [+0.481, +1.021] | 2.87e-14 | 3.16e-13 |
| ood | ppo − best_constant_ext | 186 | +0.044 [-0.014, +0.068] | 0.000116 | 0.00093 |
| ood | ppo − scenario_fit | 186 | -0.171 [-0.241, -0.065] | 0.263 | 1 |
| ood | best_constant_ext − best_constant | 186 | -0.008 [-0.010, -0.005] | 6.46e-06 | 5.81e-05 |
| ood | scenario_fit − best_constant | 186 | +0.191 [+0.067, +0.241] | 0.951 | 1 |
