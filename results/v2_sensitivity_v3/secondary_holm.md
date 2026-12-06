# Pre-specified secondary comparisons, Holm-adjusted (PRE-VALIDATION, simulation only)

Paired return differences on feasible scenarios; Holm over the 12 comparisons marked secondary.

| regime | comparison (A minus B) | n | median difference [95 % CI] | p (Wilcoxon) | p Holm |
|---|---|---|---|---|---|
| static | ppo − best_constant_ext | 176 | +0.084 [+0.049, +0.108] | 5.54e-19 | 5.54e-18 |
| static | ppo − scenario_fit | 176 | -0.080 [-0.128, -0.015] | 0.124 | 0.371 |
| static | best_constant_ext − best_constant | 176 | +0.104 [-0.076, +0.242] | 6.81e-05 | 0.000477 |
| static | scenario_fit − best_constant | 176 | +0.107 [-0.017, +0.288] | 4.82e-07 | 4.34e-06 |
| changes | ppo − best_constant_ext | 161 | +0.189 [+0.015, +0.420] | 0.00101 | 0.00607 |
| changes | ppo − scenario_fit | 161 | +0.007 [-0.070, +0.138] | 0.182 | 0.371 |
| changes | best_constant_ext − best_constant | 161 | +1.936 [+1.478, +2.207] | 1.03e-23 | 1.24e-22 |
| changes | scenario_fit − best_constant | 161 | +1.805 [+1.418, +2.247] | 1.54e-22 | 1.69e-21 |
| ood | ppo − best_constant_ext | 173 | +0.038 [+0.021, +0.061] | 1.35e-05 | 0.000108 |
| ood | ppo − scenario_fit | 173 | -0.158 [-0.241, -0.009] | 0.347 | 0.371 |
| ood | best_constant_ext − best_constant | 173 | -0.128 [-0.240, +0.220] | 0.00797 | 0.0319 |
| ood | scenario_fit − best_constant | 173 | +0.102 [+0.021, +0.177] | 0.00142 | 0.00708 |
