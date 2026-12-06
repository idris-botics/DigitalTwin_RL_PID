# Pre-specified secondary comparisons, Holm-adjusted (PRE-VALIDATION, simulation only)

Paired return differences on feasible scenarios; Holm over the 11 comparisons marked secondary.

| regime | comparison (A minus B) | n | median difference [95 % CI] | p (Wilcoxon) | p Holm |
|---|---|---|---|---|---|
| static | ppo − best_constant_ext | 187 | -0.139 [-0.202, -0.109] | 3.92e-18 | primary |
| static | ppo − scenario_fit | 187 | -0.239 [-0.279, -0.202] | 3.35e-06 | 2.5e-05 |
| static | best_constant_ext − best_constant | 187 | -0.001 [-0.009, +0.016] | 0.00382 | 0.0115 |
| static | scenario_fit − best_constant | 187 | +0.093 [-0.002, +0.152] | 0.738 | 0.738 |
| changes | ppo − best_constant_ext | 177 | +0.029 [-0.226, +0.097] | 0.000129 | 0.000645 |
| changes | ppo − scenario_fit | 177 | -0.054 [-0.133, +0.014] | 3.32e-05 | 0.000199 |
| changes | best_constant_ext − best_constant | 177 | +0.606 [+0.371, +0.981] | 1.07e-11 | 1.07e-10 |
| changes | scenario_fit − best_constant | 177 | +0.778 [+0.540, +1.061] | 1.87e-14 | 2.06e-13 |
| ood | ppo − best_constant_ext | 181 | -0.030 [-0.131, -0.003] | 4.62e-07 | 4.16e-06 |
| ood | ppo − scenario_fit | 181 | -0.212 [-0.240, -0.172] | 0.000628 | 0.00251 |
| ood | best_constant_ext − best_constant | 181 | -0.008 [-0.010, -0.005] | 3.13e-06 | 2.5e-05 |
| ood | scenario_fit − best_constant | 181 | +0.149 [-0.056, +0.236] | 0.13 | 0.261 |
