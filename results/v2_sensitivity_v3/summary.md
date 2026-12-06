# Constant-gain and scenario-conditioned sensitivity (POST HOC, simulation only)

Added after the confirmatory runs because the learned policies end at nearly constant gains. Every new baseline is derived on validation seeds (40000..40039); the test seeds (100000..100199) are used once for evaluation. Differences are paired on feasible scenarios: median [95 % bootstrap CI] / mean / IQR / Wilcoxon p (unadjusted).

## static (n feasible = 176)

Constants: original [18.94, 0.01, 1.32] (val -7.775); extended [28.54, 0.0, 2.0] (val -7.615); distilled from `ppo_s1` [26.09, 0.0, 1.8]; scenario fit (val -7.330); PPO val -7.489.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -5.819 | +0.104 [-0.076, +0.242] | +0.336 | [-0.279, +0.752] | 6.81e-05 |
| ppo_distilled − best_constant | -5.857 | +0.106 [-0.023, +0.222] | +0.299 | [-0.183, +0.595] | 1.17e-06 |
| scenario_fit − best_constant | -5.619 | +0.107 [-0.017, +0.288] | +0.536 | [-0.146, +0.694] | 4.82e-07 |
| ppo − best_constant | -5.657 | +0.204 [-0.026, +0.350] | +0.498 | [-0.261, +1.036] | 4.23e-07 |
| ppo − best_constant_ext | -5.657 | +0.084 [+0.049, +0.108] | +0.162 | [+0.012, +0.240] | 5.54e-19 |
| ppo − ppo_distilled | -5.657 | +0.063 [-0.011, +0.135] | +0.200 | [-0.073, +0.388] | 5.04e-08 |
| ppo − scenario_fit | -5.657 | -0.080 [-0.128, -0.015] | -0.038 | [-0.228, +0.191] | 0.124 |

## changes (n feasible = 161)

Constants: original [33.3, 11.3, 1.0] (val -20.311); extended [44.68, 0.51, 2.0] (val -18.207); distilled from `ppo_s1` [27.06, 0.0, 1.81]; scenario fit (val -17.845); PPO val -18.469.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -13.463 | +1.936 [+1.478, +2.207] | +3.099 | [+0.556, +4.046] | 1.03e-23 |
| ppo_distilled − best_constant | -13.957 | +1.995 [+1.488, +2.633] | +2.605 | [+0.087, +4.933] | 4.49e-11 |
| scenario_fit − best_constant | -13.355 | +1.805 [+1.418, +2.247] | +3.207 | [+0.525, +4.927] | 1.54e-22 |
| ppo − best_constant | -12.964 | +1.931 [+1.731, +2.751] | +3.597 | [+0.318, +5.462] | 1.44e-18 |
| ppo − best_constant_ext | -12.964 | +0.189 [+0.015, +0.420] | +0.498 | [-0.252, +1.019] | 0.00101 |
| ppo − ppo_distilled | -12.964 | +0.014 [-0.069, +0.176] | +0.993 | [-0.169, +0.759] | 0.00125 |
| ppo − scenario_fit | -12.964 | +0.007 [-0.070, +0.138] | +0.390 | [-0.374, +0.883] | 0.182 |

## ood (n feasible = 173)

Constants: original [23.67, 0.02, 1.32] (val -9.850); extended [26.08, 0.0, 2.0] (val -9.767); distilled from `ppo_s1` [26.16, 0.0, 1.79]; scenario fit (val -9.336); PPO val -9.707.

| comparison (A minus B) | A mean return | Δmedian [95 % CI] | Δmean | IQR of Δ | p |
|---|---|---|---|---|---|
| best_constant_ext − best_constant | -6.810 | -0.128 [-0.240, +0.220] | +0.605 | [-0.314, +0.978] | 0.00797 |
| ppo_distilled − best_constant | -6.942 | +0.014 [-0.137, +0.207] | +0.473 | [-0.204, +0.842] | 9.11e-05 |
| scenario_fit − best_constant | -7.066 | +0.102 [+0.021, +0.177] | +0.349 | [-0.119, +0.516] | 0.00142 |
| ppo − best_constant | -6.737 | +0.040 [-0.107, +0.308] | +0.679 | [-0.269, +1.303] | 1.83e-05 |
| ppo − best_constant_ext | -6.737 | +0.038 [+0.021, +0.061] | +0.073 | [-0.012, +0.125] | 1.35e-05 |
| ppo − ppo_distilled | -6.737 | +0.018 [-0.024, +0.122] | +0.206 | [-0.081, +0.336] | 2.53e-05 |
| ppo − scenario_fit | -6.737 | -0.158 [-0.241, -0.009] | +0.329 | [-0.368, +0.896] | 0.347 |

