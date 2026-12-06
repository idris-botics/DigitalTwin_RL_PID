# Every training seed against the extended-search constant (POST HOC, descriptive, simulation only)

Not pre-specified. Return of each seed minus `best_constant_ext` on feasible test scenarios. p-values are unadjusted.

| regime | policy | n | median difference [95 % CI] | mean difference | p (Wilcoxon) |
|---|---|---|---|---|---|
| static | ppo_s0 | 195 | +0.022 [+0.016, +0.032] | +0.132 | 1.55e-12 |
| static | ppo_s1 | 195 | -0.047 [-0.082, +0.053] | +0.243 | 0.000583 |
| static | ppo_s2 | 195 | -0.118 [-0.147, -0.095] | -0.149 | 2.45e-10 |
| static | ppo_s3 | 195 | -0.052 [-0.095, -0.026] | +0.272 | 0.037 |
| static | ppo_s4 | 195 | -0.048 [-0.072, +0.091] | +0.254 | 0.000113 |
| changes | ppo_s0 | 180 | +0.057 [-0.183, +0.217] | -0.608 | 0.000786 |
| changes | ppo_s1 | 180 | +0.040 [-0.011, +0.087] | -0.240 | 0.555 |
| changes | ppo_s2 | 180 | -0.139 [-0.371, -0.028] | -0.996 | 2.64e-08 |
| changes | ppo_s3 | 180 | -0.101 [-0.185, -0.017] | -0.418 | 1.46e-05 |
| changes | ppo_s4 | 180 | -0.006 [-0.100, +0.026] | -0.317 | 0.00571 |
| ood | ppo_s0 | 186 | +0.092 [+0.073, +0.109] | -0.088 | 0.295 |
| ood | ppo_s1 | 186 | +0.031 [+0.019, +0.052] | +0.158 | 1.76e-10 |
| ood | ppo_s2 | 186 | -0.020 [-0.069, +0.049] | -0.435 | 0.00124 |
| ood | ppo_s3 | 186 | +0.044 [-0.014, +0.068] | +0.270 | 0.000116 |
| ood | ppo_s4 | 186 | +0.052 [+0.038, +0.069] | +0.199 | 1e-13 |
