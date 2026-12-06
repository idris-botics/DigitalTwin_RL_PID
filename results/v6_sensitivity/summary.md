# Constant-gain and scenario-conditioned sensitivity (POST HOC, simulation only)

Added after the confirmatory runs because the learned policies end at nearly constant gains. Every new baseline is derived on validation seeds (40000..40039); the test seeds (130000..130199) are used once for evaluation. Differences are paired on feasible scenarios: median [95 % bootstrap CI] / mean / IQR / Wilcoxon p (unadjusted).

## static (n feasible = 195)

Constants: original [29.59, 0.02, 1.05] (val -6.825); extended [27.28, 0.0, 1.08] (val -6.818); distilled from `ppo_s0` [34.82, 0.0, 0.95]; scenario fit (val -6.450); PPO val -6.737.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -5.182 | -0.003 [-0.008, +0.004] | +0.025 | [-0.026, +0.089] | 0.103 |
| ppo_distilled − best_constant | -5.330 | +0.008 [-0.065, +0.016] | -0.123 | [-0.219, +0.047] | 0.000487 |
| scenario_fit − best_constant | -5.222 | +0.142 [+0.090, +0.163] | -0.015 | [-0.220, +0.261] | 0.051 |
| ppo − best_constant | -5.050 | +0.036 [+0.020, +0.070] | +0.157 | [-0.004, +0.222] | 2e-16 |
| ppo − best_constant_ext | -5.050 | +0.022 [+0.016, +0.032] | +0.132 | [-0.003, +0.120] | 1.55e-12 |
| ppo − ppo_distilled | -5.050 | +0.059 [+0.023, +0.120] | +0.281 | [-0.023, +0.441] | 1.15e-12 |
| ppo − scenario_fit | -5.050 | -0.106 [-0.151, -0.049] | +0.173 | [-0.230, +0.334] | 0.947 |

## changes (n feasible = 180)

Constants: original [33.3, 11.3, 0.8] (val -15.357); extended [40.92, 0.59, 1.8] (val -14.458); distilled from `ppo_s1` [33.8, 0.0, 1.23]; scenario fit (val -14.088); PPO val -14.799.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -10.180 | +0.597 [+0.398, +0.845] | +1.308 | [-0.203, +1.988] | 1.9e-11 |
| ppo_distilled − best_constant | -10.835 | +0.727 [+0.374, +0.955] | +0.653 | [-0.207, +1.595] | 3.26e-08 |
| scenario_fit − best_constant | -10.300 | +0.745 [+0.481, +1.021] | +1.188 | [-0.137, +1.887] | 2.87e-14 |
| ppo − best_constant | -10.420 | +0.579 [+0.304, +0.872] | +1.068 | [-0.181, +1.792] | 1.07e-09 |
| ppo − best_constant_ext | -10.420 | +0.040 [-0.011, +0.087] | -0.240 | [-0.210, +0.161] | 0.555 |
| ppo − ppo_distilled | -10.420 | -0.022 [-0.050, +0.102] | +0.415 | [-0.168, +0.739] | 0.000733 |
| ppo − scenario_fit | -10.420 | +0.026 [-0.041, +0.079] | -0.120 | [-0.365, +0.234] | 0.548 |

## ood (n feasible = 186)

Constants: original [29.59, 0.01, 1.32] (val -8.744); extended [30.81, 0.0, 1.34] (val -8.740); distilled from `ppo_s3` [28.59, 0.0, 1.08]; scenario fit (val -8.195); PPO val -8.597.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -5.983 | -0.008 [-0.010, -0.005] | -0.010 | [-0.016, +0.002] | 6.46e-06 |
| ppo_distilled − best_constant | -6.149 | +0.082 [+0.036, +0.089] | -0.176 | [-0.305, +0.108] | 0.138 |
| scenario_fit − best_constant | -6.317 | +0.191 [+0.067, +0.241] | -0.345 | [-0.558, +0.338] | 0.951 |
| ppo − best_constant | -5.713 | +0.036 [-0.024, +0.057] | +0.260 | [-0.106, +0.414] | 0.000258 |
| ppo − best_constant_ext | -5.713 | +0.044 [-0.014, +0.068] | +0.270 | [-0.102, +0.411] | 0.000116 |
| ppo − ppo_distilled | -5.713 | -0.056 [-0.094, +0.030] | +0.436 | [-0.219, +0.791] | 0.0124 |
| ppo − scenario_fit | -5.713 | -0.171 [-0.241, -0.065] | +0.605 | [-0.416, +0.902] | 0.263 |

