# Controller comparison (PRE-VALIDATION, simulated on the unvalidated twin)

200 held-out paired TEST scenarios per regime (seeds 140000..140199); 40 VALIDATION scenarios (seeds 40000..40039) were used to choose `best_constant` and the reported PPO seed; neither set was used in training. Every controller sees the same plant, payload, target, delay and noise for a given seed. `return` is the environment reward (higher is better).
`random_search` is an ORACLE (best of 8 random sets + a 20-point Ki = 0 grid + Tuned + bandit + best_constant per scenario, chosen with hindsight): a bound for scenario-aware constant tuning over those candidates, not a deployable controller. Primary metric: episode return (success rate is descriptive).

**Analysis status: pre-specified.** One primary comparison: validation-selected PPO minus `best_constant`, `static` regime, feasible scenarios, paired median difference of return with a 95 % bootstrap CI. All other comparisons are secondary: paired Wilcoxon p-values, Holm-adjusted across the whole secondary family (feasible scenarios, all regimes). Infeasible scenarios (torque margin < 1.0 at any point, including after a payload change) are reported separately.

## Regime `static`

Best constant gains (chosen on validation): Kp 29.59, Ki 0.02, Kd 1.053 (validation return -6.825).
PPO seeds, validation mean return: ppo_s10 -6.657, ppo_s11 -6.767, ppo_s12 -6.840, ppo_s13 -6.737, ppo_s14 -6.706, ppo_s15 -6.787, ppo_s16 -6.829, ppo_s17 -6.802, ppo_s18 -6.884, ppo_s19 -6.694, ppo_s20 -6.722, ppo_s21 -6.818, ppo_s22 -6.791, ppo_s23 -6.766, ppo_s24 -6.744, ppo_s25 -6.846, ppo_s26 -6.635, ppo_s27 -6.797, ppo_s28 -6.717, ppo_s29 -6.884. Selected on validation: `ppo_s26`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 187 feasible scenarios of 200, the 13 infeasible ones are tabulated separately below.

Feasible scenarios: 187 of 200; infeasible: 13.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -5.926 ± 3.943 | -4.953 | -0.295 [-0.561, -0.129] | -1.094 [-1.377, -0.833] | [-1.651, +0.235] | 2.09e-10 | 3.34e-09 | 24.4 | 7.4 | 0.594 | 46 % | 0 % | 0 % |
| legacy | -26.696 ± 28.645 | -18.380 | -14.201 [-15.930, -12.997] | -21.864 [-25.963, -18.325] | [-20.345, -9.561] | 4.48e-32 | 1.12e-30 | 43.0 | 36.1 | 1.530 | 7 % | 0 % | 0 % |
| best_constant | -4.832 ± 2.365 | -4.491 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 21.1 | 3.4 | 0.449 | 66 % | 0 % | 0 % |
| zn | -13.048 ± 20.666 | -5.442 | -1.245 [-1.318, -1.171] | -8.216 [-11.386, -5.571] | [-1.999, -0.611] | 9.57e-26 | 2.3e-24 | 43.3 | 4.9 | 0.553 | 78 % | 100 % | 0 % |
| bandit | -4.792 ± 1.930 | -4.428 | -0.202 [-0.248, -0.118] | +0.040 [-0.081, +0.169] | [-0.407, +0.185] | 0.00627 | 0.0501 | 19.0 | 2.2 | 0.419 | 94 % | 28 % | 0 % |
| bandit_retune | -4.792 ± 1.930 | -4.428 | -0.202 [-0.248, -0.118] | +0.040 [-0.081, +0.169] | [-0.407, +0.185] | 0.00627 | 0.0501 | 19.0 | 2.2 | 0.419 | 94 % | 28 % | 0 % |
| random_search | -4.074 ± 1.596 | -3.818 | +0.375 [+0.349, +0.436] | +0.759 [+0.602, +0.953] | [+0.278, +0.669] | 2.84e-32 | 7.37e-31 | 20.9 | 0.5 | 0.533 | 89 % | 12 % | 0 % |
| ppo (selected) **(primary)** | -4.532 ± 1.835 | -4.159 | +0.020 [+0.008, +0.104] | +0.300 [+0.202, +0.413] | [-0.077, +0.435] | 9.74e-06 | nan | 21.5 | 1.1 | 0.489 | 74 % | 0 % | 0 % |
| ppo_s10 | -4.573 ± 2.071 | -4.198 | +0.055 [+0.027, +0.113] | +0.259 [+0.198, +0.326] | [-0.006, +0.348] | 2.79e-15 | 5.31e-14 | 20.7 | 1.9 | 0.443 | 73 % | 0 % | 0 % |
| ppo_s11 | -4.746 ± 2.310 | -4.438 | +0.006 [-0.010, +0.053] | +0.087 [+0.058, +0.119] | [-0.030, +0.133] | 5.37e-06 | 6.99e-05 | 20.6 | 3.0 | 0.450 | 68 % | 0 % | 0 % |
| ppo_s12 | -4.937 ± 2.396 | -4.639 | -0.065 [-0.077, -0.040] | -0.105 [-0.140, -0.069] | [-0.139, -0.000] | 1e-15 | 2e-14 | 21.6 | 3.2 | 0.472 | 63 % | 0 % | 0 % |
| ppo_s13 | -4.673 ± 2.180 | -4.297 | +0.032 [+0.006, +0.075] | +0.159 [+0.121, +0.201] | [-0.016, +0.215] | 7.24e-11 | 1.23e-09 | 20.8 | 2.4 | 0.436 | 70 % | 0 % | 0 % |
| ppo_s14 | -4.695 ± 2.176 | -4.260 | +0.046 [+0.009, +0.115] | +0.137 [+0.081, +0.202] | [-0.088, +0.288] | 1.75e-05 | 0.000192 | 22.0 | 1.9 | 0.539 | 71 % | 1 % | 0 % |
| ppo_s15 | -4.812 ± 2.476 | -4.510 | +0.031 [+0.025, +0.038] | +0.020 [-0.016, +0.052] | [+0.006, +0.070] | 3.72e-08 | 5.58e-07 | 20.9 | 3.2 | 0.449 | 67 % | 0 % | 0 % |
| ppo_s16 | -4.830 ± 2.307 | -4.551 | -0.007 [-0.011, -0.003] | +0.002 [-0.015, +0.021] | [-0.025, +0.038] | 0.864 | 0.864 | 21.4 | 3.1 | 0.455 | 65 % | 0 % | 0 % |
| ppo_s17 | -4.705 ± 2.083 | -4.354 | -0.060 [-0.072, +0.013] | +0.127 [+0.073, +0.188] | [-0.123, +0.219] | 0.158 | 0.531 | 20.9 | 2.2 | 0.456 | 72 % | 0 % | 0 % |
| ppo_s18 | -4.999 ± 2.424 | -4.686 | -0.125 [-0.144, -0.105] | -0.167 [-0.210, -0.126] | [-0.231, -0.043] | 7.17e-23 | 1.65e-21 | 20.9 | 3.7 | 0.471 | 65 % | 0 % | 0 % |
| ppo_s19 | -4.640 ± 2.163 | -4.285 | +0.079 [+0.059, +0.095] | +0.192 [+0.150, +0.239] | [+0.015, +0.268] | 1.11e-19 | 2.44e-18 | 21.1 | 2.3 | 0.467 | 71 % | 0 % | 0 % |
| ppo_s20 | -4.705 ± 2.173 | -4.373 | +0.020 [+0.004, +0.064] | +0.128 [+0.089, +0.170] | [-0.038, +0.207] | 5.92e-08 | 8.29e-07 | 21.1 | 2.3 | 0.464 | 69 % | 0 % | 0 % |
| ppo_s21 | -4.769 ± 2.201 | -4.430 | -0.023 [-0.029, -0.017] | +0.063 [+0.026, +0.106] | [-0.059, +0.147] | 0.148 | 0.531 | 21.4 | 2.5 | 0.456 | 68 % | 0 % | 0 % |
| ppo_s22 | -4.769 ± 2.203 | -4.469 | -0.038 [-0.050, +0.017] | +0.063 [+0.029, +0.100] | [-0.071, +0.146] | 0.0242 | 0.145 | 21.2 | 2.4 | 0.457 | 69 % | 0 % | 0 % |
| ppo_s23 | -4.768 ± 2.287 | -4.464 | -0.004 [-0.011, +0.014] | +0.064 [+0.041, +0.090] | [-0.022, +0.074] | 0.000346 | 0.00346 | 20.8 | 3.0 | 0.443 | 67 % | 0 % | 0 % |
| ppo_s24 | -4.732 ± 2.188 | -4.403 | -0.004 [-0.012, +0.008] | +0.100 [+0.056, +0.149] | [-0.063, +0.166] | 0.045 | 0.225 | 20.7 | 2.6 | 0.456 | 69 % | 0 % | 0 % |
| ppo_s25 | -4.908 ± 2.410 | -4.634 | -0.032 [-0.053, -0.021] | -0.076 [-0.102, -0.051] | [-0.125, +0.001] | 5.46e-16 | 1.15e-14 | 21.4 | 3.5 | 0.462 | 64 % | 0 % | 0 % |
| ppo_s26 | -4.532 ± 1.835 | -4.159 | +0.020 [+0.008, +0.104] | +0.300 [+0.202, +0.413] | [-0.077, +0.435] | 9.74e-06 | 0.000117 | 21.5 | 1.1 | 0.489 | 74 % | 0 % | 0 % |
| ppo_s27 | -4.813 ± 2.461 | -4.516 | +0.009 [+0.002, +0.015] | +0.019 [-0.018, +0.057] | [-0.027, +0.035] | 0.133 | 0.531 | 20.7 | 3.5 | 0.444 | 67 % | 0 % | 0 % |
| ppo_s28 | -4.669 ± 2.043 | -4.295 | -0.027 [-0.054, +0.075] | +0.163 [+0.104, +0.231] | [-0.082, +0.326] | 0.000578 | 0.0052 | 21.1 | 1.9 | 0.472 | 72 % | 0 % | 0 % |
| ppo_s29 | -4.893 ± 2.506 | -4.560 | -0.071 [-0.082, -0.061] | -0.061 [-0.107, -0.016] | [-0.118, -0.030] | 1.83e-11 | 3.29e-10 | 20.5 | 4.0 | 0.431 | 66 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +0.759 (15.7 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected 40 %; per seed ppo_s10 34 %, ppo_s11 11 %, ppo_s12 -14 %, ppo_s13 21 %, ppo_s14 18 %, ppo_s15 3 %, ppo_s16 0 %, ppo_s17 17 %, ppo_s18 -22 %, ppo_s19 25 %, ppo_s20 17 %, ppo_s21 8 %, ppo_s22 8 %, ppo_s23 8 %, ppo_s24 13 %, ppo_s25 -10 %, ppo_s26 40 %, ppo_s27 2 %, ppo_s28 22 %, ppo_s29 -8 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): -0.202 [-0.248, -0.118].

PPO across training seeds (feasible test scenarios, mean return): ppo_s10 -4.573, ppo_s11 -4.746, ppo_s12 -4.937, ppo_s13 -4.673, ppo_s14 -4.695, ppo_s15 -4.812, ppo_s16 -4.830, ppo_s17 -4.705, ppo_s18 -4.999, ppo_s19 -4.640, ppo_s20 -4.705, ppo_s21 -4.769, ppo_s22 -4.769, ppo_s23 -4.768, ppo_s24 -4.732, ppo_s25 -4.908, ppo_s26 -4.532, ppo_s27 -4.813, ppo_s28 -4.669, ppo_s29 -4.893. Seed mean -4.758, std 0.116, range [-4.999, -4.532]; best constant -4.832.

### Infeasible scenarios (reported separately)

| controller | n | return mean | median |
|---|---|---|---|
| tuned | 13 | -38.945 | -35.676 |
| legacy | 13 | -48.226 | -42.413 |
| best_constant | 13 | -36.118 | -35.676 |
| zn | 13 | -67.768 | -90.890 |
| bandit | 13 | -35.138 | -35.676 |
| bandit_retune | 13 | -35.138 | -35.676 |
| random_search | 13 | -35.134 | -35.676 |
| ppo (selected) | 13 | -35.583 | -35.817 |
| ppo_s10 | 13 | -35.680 | -35.720 |
| ppo_s11 | 13 | -35.754 | -35.773 |
| ppo_s12 | 13 | -35.932 | -35.694 |
| ppo_s13 | 13 | -35.940 | -35.695 |
| ppo_s14 | 13 | -35.502 | -35.710 |
| ppo_s15 | 13 | -35.743 | -35.697 |
| ppo_s16 | 13 | -36.211 | -35.680 |
| ppo_s17 | 13 | -35.735 | -35.706 |
| ppo_s18 | 13 | -35.639 | -35.715 |
| ppo_s19 | 13 | -35.905 | -35.698 |
| ppo_s20 | 13 | -35.704 | -35.694 |
| ppo_s21 | 13 | -36.288 | -35.680 |
| ppo_s22 | 13 | -35.810 | -35.692 |
| ppo_s23 | 13 | -35.734 | -35.690 |
| ppo_s24 | 13 | -35.752 | -35.774 |
| ppo_s25 | 13 | -35.956 | -35.763 |
| ppo_s26 | 13 | -35.583 | -35.817 |
| ppo_s27 | 13 | -35.632 | -35.698 |
| ppo_s28 | 13 | -35.586 | -35.702 |
| ppo_s29 | 13 | -35.748 | -35.695 |

Infeasible seeds (min margin): 140001 (0.80), 140006 (0.47), 140016 (0.80), 140017 (0.98), 140065 (0.32), 140086 (0.76), 140088 (0.65), 140090 (0.98), 140137 (0.46), 140162 (0.93), 140184 (0.93), 140194 (0.91)...

## Verdict

**Primary** (static, feasible, n=187): validation-selected PPO (`ppo_s26`) is BETTER than the best constant gains: paired median difference of return +0.020, 95 % CI [+0.008, +0.104] (Wilcoxon p = 9.74e-06, single primary test, unadjusted; analysis status: pre-specified).

Secondary comparisons against best_constant with Holm-adjusted p < 0.05: static/tuned (p=3.3e-09), static/legacy (p=1.1e-30), static/zn (p=2.3e-24), static/random_search (p=7.4e-31), static/ppo_s10 (p=5.3e-14), static/ppo_s11 (p=7e-05), static/ppo_s12 (p=2e-14), static/ppo_s13 (p=1.2e-09), static/ppo_s14 (p=0.00019), static/ppo_s15 (p=5.6e-07), static/ppo_s18 (p=1.6e-21), static/ppo_s19 (p=2.4e-18), static/ppo_s20 (p=8.3e-07), static/ppo_s23 (p=0.0035), static/ppo_s25 (p=1.1e-14), static/ppo_s26 (p=0.00012), static/ppo_s28 (p=0.0052), static/ppo_s29 (p=3.3e-10). The sign of the median difference in the tables gives the direction.

Everything above is simulated on the preliminary twin and has not been validated on hardware.
