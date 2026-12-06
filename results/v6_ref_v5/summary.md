# Constant-gain and scenario-conditioned sensitivity (POST HOC, simulation only)

Added after the confirmatory runs because the learned policies end at nearly constant gains. Every new baseline is derived on validation seeds (40000..40039); the test seeds (130000..130199) are used once for evaluation. Differences are paired on feasible scenarios: median [95 % bootstrap CI] / mean / IQR / Wilcoxon p (unadjusted).

## static (n feasible = 195)

Constants: original [29.59, 0.02, 1.05] (val -6.825); extended [27.28, 0.0, 1.08] (val -6.818); distilled from `ppo_s4` [38.52, 0.0, 1.14]; scenario fit (val -6.450); PPO val -6.934.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -5.182 | -0.003 [-0.008, +0.004] | +0.025 | [-0.026, +0.089] | 0.103 |
| ppo_distilled − best_constant | -5.248 | -0.066 [-0.075, -0.061] | -0.041 | [-0.115, -0.014] | 6.87e-09 |
| scenario_fit − best_constant | -5.222 | +0.142 [+0.090, +0.163] | -0.015 | [-0.220, +0.261] | 0.051 |
| ppo − best_constant | -5.368 | -0.127 [-0.162, -0.105] | -0.161 | [-0.309, -0.075] | 5.87e-17 |
| ppo − best_constant_ext | -5.368 | -0.121 [-0.171, -0.094] | -0.186 | [-0.400, -0.058] | 2.71e-14 |
| ppo − ppo_distilled | -5.368 | -0.067 [-0.079, -0.054] | -0.120 | [-0.186, -0.025] | 6.96e-27 |
| ppo − scenario_fit | -5.368 | -0.238 [-0.280, -0.215] | -0.145 | [-0.385, +0.052] | 7.51e-06 |

## changes (n feasible = 180)

Constants: original [33.3, 11.3, 0.8] (val -15.357); extended [40.92, 0.59, 1.8] (val -14.458); distilled from `ppo_s4` [38.32, 0.0, 1.13]; scenario fit (val -14.088); PPO val -14.550.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -10.180 | +0.597 [+0.398, +0.845] | +1.308 | [-0.203, +1.988] | 1.9e-11 |
| ppo_distilled − best_constant | -10.903 | +0.599 [+0.346, +0.849] | +0.585 | [-0.108, +1.348] | 9.11e-11 |
| scenario_fit − best_constant | -10.300 | +0.745 [+0.481, +1.021] | +1.188 | [-0.137, +1.887] | 2.87e-14 |
| ppo − best_constant | -10.861 | +0.579 [+0.381, +0.694] | +0.627 | [-0.062, +1.159] | 3.53e-13 |
| ppo − best_constant_ext | -10.861 | +0.092 [-0.023, +0.135] | -0.681 | [-1.036, +0.252] | 0.0122 |
| ppo − ppo_distilled | -10.861 | -0.075 [-0.102, -0.057] | +0.042 | [-0.204, +0.066] | 0.00472 |
| ppo − scenario_fit | -10.861 | -0.076 [-0.211, +0.001] | -0.561 | [-0.816, +0.143] | 3.9e-06 |

## ood (n feasible = 186)

Constants: original [29.59, 0.01, 1.32] (val -8.744); extended [30.81, 0.0, 1.34] (val -8.740); distilled from `ppo_s4` [38.51, 0.0, 1.14]; scenario fit (val -8.195); PPO val -8.850.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -5.983 | -0.008 [-0.010, -0.005] | -0.010 | [-0.016, +0.002] | 6.46e-06 |
| ppo_distilled − best_constant | -6.331 | +0.029 [-0.001, +0.039] | -0.359 | [-0.431, +0.094] | 0.00757 |
| scenario_fit − best_constant | -6.317 | +0.191 [+0.067, +0.241] | -0.345 | [-0.558, +0.338] | 0.951 |
| ppo − best_constant | -6.455 | -0.020 [-0.068, +0.013] | -0.482 | [-0.701, +0.055] | 8.77e-06 |
| ppo − best_constant_ext | -6.455 | -0.010 [-0.062, +0.021] | -0.472 | [-0.691, +0.056] | 2.96e-05 |
| ppo − ppo_distilled | -6.455 | -0.062 [-0.076, -0.050] | -0.124 | [-0.193, -0.024] | 5.37e-27 |
| ppo − scenario_fit | -6.455 | -0.215 [-0.237, -0.193] | -0.138 | [-0.341, +0.081] | 0.000235 |

