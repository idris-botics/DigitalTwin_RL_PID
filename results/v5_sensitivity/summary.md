# Constant-gain and scenario-conditioned sensitivity (POST HOC, simulation only)

Added after the confirmatory runs because the learned policies end at nearly constant gains. Every new baseline is derived on validation seeds (40000..40039); the test seeds (110000..110199) are used once for evaluation. Differences are paired on feasible scenarios: median [95 % bootstrap CI] / mean / IQR / Wilcoxon p (unadjusted).

## static (n feasible = 187)

Constants: original [29.59, 0.02, 1.05] (val -6.825); extended [27.28, 0.0, 1.08] (val -6.818); distilled from `ppo_s4` [38.52, 0.0, 1.14]; scenario fit (val -6.450); PPO val -6.934.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -5.091 | -0.001 [-0.009, +0.016] | +0.040 | [-0.024, +0.088] | 0.00382 |
| ppo_distilled − best_constant | -5.207 | -0.072 [-0.083, -0.061] | -0.075 | [-0.109, -0.030] | 3.08e-12 |
| scenario_fit − best_constant | -5.186 | +0.093 [-0.002, +0.152] | -0.055 | [-0.303, +0.255] | 0.738 |
| ppo − best_constant | -5.344 | -0.152 [-0.181, -0.116] | -0.212 | [-0.322, -0.077] | 1.95e-20 |
| ppo − best_constant_ext | -5.344 | -0.139 [-0.202, -0.109] | -0.253 | [-0.428, -0.058] | 3.92e-18 |
| ppo − ppo_distilled | -5.344 | -0.076 [-0.095, -0.065] | -0.137 | [-0.208, -0.030] | 2.12e-28 |
| ppo − scenario_fit | -5.344 | -0.239 [-0.279, -0.202] | -0.158 | [-0.379, +0.108] | 3.35e-06 |

## changes (n feasible = 177)

Constants: original [33.3, 11.3, 0.8] (val -15.357); extended [40.92, 0.59, 1.8] (val -14.458); distilled from `ppo_s4` [38.32, 0.0, 1.13]; scenario fit (val -14.088); PPO val -14.550.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -10.633 | +0.606 [+0.371, +0.981] | +1.539 | [-0.227, +2.421] | 1.07e-11 |
| ppo_distilled − best_constant | -11.514 | +0.530 [+0.295, +0.779] | +0.658 | [-0.090, +1.351] | 4.98e-10 |
| scenario_fit − best_constant | -10.666 | +0.778 [+0.540, +1.061] | +1.506 | [-0.123, +2.102] | 1.87e-14 |
| ppo − best_constant | -11.304 | +0.464 [+0.353, +0.716] | +0.868 | [-0.079, +1.360] | 1.68e-12 |
| ppo − best_constant_ext | -11.304 | +0.029 [-0.226, +0.097] | -0.671 | [-1.037, +0.220] | 0.000129 |
| ppo − ppo_distilled | -11.304 | -0.055 [-0.078, -0.031] | +0.210 | [-0.184, +0.286] | 0.765 |
| ppo − scenario_fit | -11.304 | -0.054 [-0.133, +0.014] | -0.638 | [-1.012, +0.123] | 3.32e-05 |

## ood (n feasible = 181)

Constants: original [29.59, 0.01, 1.32] (val -8.744); extended [30.81, 0.0, 1.34] (val -8.740); distilled from `ppo_s4` [38.51, 0.0, 1.14]; scenario fit (val -8.195); PPO val -8.850.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -6.257 | -0.008 [-0.010, -0.005] | -0.016 | [-0.018, +0.004] | 3.13e-06 |
| ppo_distilled − best_constant | -6.687 | +0.031 [-0.070, +0.049] | -0.446 | [-0.465, +0.084] | 0.000356 |
| scenario_fit − best_constant | -6.746 | +0.149 [-0.056, +0.236] | -0.505 | [-0.839, +0.337] | 0.13 |
| ppo − best_constant | -6.849 | -0.038 [-0.142, +0.000] | -0.608 | [-0.768, +0.050] | 1.98e-07 |
| ppo − best_constant_ext | -6.849 | -0.030 [-0.131, -0.003] | -0.592 | [-0.748, +0.055] | 4.62e-07 |
| ppo − ppo_distilled | -6.849 | -0.078 [-0.094, -0.063] | -0.162 | [-0.241, -0.028] | 4.14e-28 |
| ppo − scenario_fit | -6.849 | -0.212 [-0.240, -0.172] | -0.103 | [-0.339, +0.119] | 0.000628 |

