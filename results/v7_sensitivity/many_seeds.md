# v7: how often does a training run beat the well-tuned constant? (pre-specified analysis, simulation only, pre-validation)

Return of each validation-selected policy minus `best_constant_ext`, `static` regime, feasible test scenarios, paired. A seed is a SUCCESS when the median difference is positive and its 95 % bootstrap interval excludes zero.

**Primary: 7 of 20 seeds succeed** (Wilson 95 % interval for the share: 0.18 to 0.57). Pre-specified reading: **training SOMETIMES yields a policy above the well-tuned constant on this plant.**

- Seeds with a positive median difference: 8 of 20; with a positive mean difference: 13 of 20.
- Successes that also have a Holm-adjusted p below 0.05 (over 20 tests): 7.
- Per-seed median difference, minimum / quartiles / maximum: -0.113 / -0.030 / -0.006 / +0.028 / +0.065.
- Per-seed mean difference, minimum / quartiles / maximum: -0.192 / -0.011 / +0.050 / +0.118 / +0.275.
- Against the scenario-conditioned rule (`scenario_fit`) the same success definition gives 0 of 20 (Wilson 0.00 to 0.16).
- Spearman correlation between a seed's validation return and its test median difference: +0.82 (does validation selection carry information?).

## The v6 protocol repeated (pick one seed of each group of five by validation return)

| group | picked | median difference | success |
|---|---|---|---|
| ppo_s10..ppo_s14 | ppo_s10 | +0.050 | yes |
| ppo_s15..ppo_s19 | ppo_s19 | +0.065 | yes |
| ppo_s20..ppo_s24 | ppo_s20 | +0.021 | yes |
| ppo_s25..ppo_s29 | ppo_s26 | +0.036 | yes |

Groups whose validation-selected seed succeeded: 4 of 4 (descriptive; four groups only).

## Every seed

| policy | n | median vs constant [95 % CI] | mean | p | Holm p | success | median vs rule [95 % CI] |
|---|---|---|---|---|---|---|---|
| ppo_s10 | 187 | +0.050 [+0.029, +0.114] | +0.234 | 4.8e-18 | 8.16e-17 | yes | -0.057 [-0.117, +0.074] |
| ppo_s11 | 187 | -0.004 [-0.010, +0.001] | +0.061 | 0.543 | 1 | no | -0.103 [-0.155, +0.007] |
| ppo_s12 | 187 | -0.062 [-0.075, -0.054] | -0.130 | 7.13e-21 | 1.35e-19 | no | -0.137 [-0.182, -0.076] |
| ppo_s13 | 187 | +0.025 [+0.011, +0.055] | +0.134 | 1.49e-13 | 2.38e-12 | yes | -0.088 [-0.121, +0.046] |
| ppo_s14 | 187 | +0.048 [+0.033, +0.102] | +0.112 | 8.81e-06 | 8.81e-05 | yes | -0.084 [-0.160, -0.022] |
| ppo_s15 | 187 | +0.036 [+0.025, +0.042] | -0.005 | 0.00551 | 0.0441 | yes | -0.056 [-0.109, +0.009] |
| ppo_s16 | 187 | -0.009 [-0.011, -0.006] | -0.023 | 2.38e-12 | 3.57e-11 | no | -0.107 [-0.146, -0.012] |
| ppo_s17 | 187 | -0.045 [-0.066, -0.000] | +0.102 | 0.395 | 1 | no | -0.157 [-0.224, -0.023] |
| ppo_s18 | 187 | -0.113 [-0.139, -0.082] | -0.192 | 1.05e-20 | 1.88e-19 | no | -0.188 [-0.235, -0.129] |
| ppo_s19 | 187 | +0.065 [+0.056, +0.094] | +0.167 | 2.37e-23 | 4.75e-22 | yes | -0.058 [-0.104, +0.037] |
| ppo_s20 | 187 | +0.021 [+0.008, +0.059] | +0.102 | 7e-10 | 8.4e-09 | yes | -0.085 [-0.149, +0.026] |
| ppo_s21 | 187 | -0.018 [-0.021, -0.015] | +0.038 | 0.329 | 1 | no | -0.124 [-0.162, +0.013] |
| ppo_s22 | 187 | -0.034 [-0.043, -0.005] | +0.038 | 0.392 | 1 | no | -0.129 [-0.191, -0.007] |
| ppo_s23 | 187 | -0.011 [-0.015, -0.007] | +0.039 | 0.00733 | 0.0513 | no | -0.095 [-0.148, -0.015] |
| ppo_s24 | 187 | -0.004 [-0.009, +0.003] | +0.075 | 0.299 | 1 | no | -0.111 [-0.153, +0.012] |
| ppo_s25 | 187 | -0.029 [-0.041, -0.013] | -0.101 | 1.47e-11 | 2.06e-10 | no | -0.129 [-0.164, -0.059] |
| ppo_s26 | 187 | +0.036 [+0.013, +0.074] | +0.275 | 2.23e-06 | 2.45e-05 | yes | -0.105 [-0.169, +0.007] |
| ppo_s27 | 187 | +0.003 [-0.012, +0.020] | -0.006 | 0.384 | 1 | no | -0.078 [-0.129, -0.022] |
| ppo_s28 | 187 | -0.016 [-0.047, +0.039] | +0.138 | 0.00139 | 0.0125 | no | -0.125 [-0.202, -0.021] |
| ppo_s29 | 187 | -0.071 [-0.095, -0.060] | -0.086 | 6.4e-10 | 8.32e-09 | no | -0.145 [-0.191, -0.108] |
