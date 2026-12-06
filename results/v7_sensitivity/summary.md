# Constant-gain and scenario-conditioned sensitivity (POST HOC, simulation only)

Added after the confirmatory runs because the learned policies end at nearly constant gains. Every new baseline is derived on validation seeds (40000..40039); the test seeds (140000..140199) are used once for evaluation. Differences are paired on feasible scenarios: median [95 % bootstrap CI] / mean / IQR / Wilcoxon p (unadjusted).

## static (n feasible = 187)

Constants: original [29.59, 0.02, 1.05] (val -6.825); extended [27.28, 0.0, 1.08] (val -6.818); distilled from `ppo_s26` [26.05, 0.0, 0.81]; scenario fit (val -6.450); PPO val -6.635.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -4.807 | -0.003 [-0.007, +0.004] | +0.025 | [-0.023, +0.081] | 0.0647 |
| ppo_distilled − best_constant | -4.963 | +0.009 [-0.028, +0.055] | -0.131 | [-0.229, +0.096] | 0.0111 |
| scenario_fit − best_constant | -4.786 | +0.087 [+0.034, +0.142] | +0.046 | [-0.256, +0.223] | 0.754 |
| ppo − best_constant | -4.532 | +0.020 [+0.008, +0.104] | +0.300 | [-0.077, +0.435] | 9.74e-06 |
| ppo − best_constant_ext | -4.532 | +0.036 [+0.013, +0.074] | +0.275 | [-0.049, +0.357] | 2.23e-06 |
| ppo − ppo_distilled | -4.532 | -0.052 [-0.085, +0.155] | +0.431 | [-0.141, +0.655] | 0.000274 |
| ppo − scenario_fit | -4.532 | -0.105 [-0.169, +0.007] | +0.254 | [-0.286, +0.565] | 0.147 |

