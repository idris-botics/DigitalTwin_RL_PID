# Controller comparison (PRE-VALIDATION, simulated on the unvalidated twin)

200 held-out paired TEST scenarios per regime (seeds 100000..100199); 40 VALIDATION scenarios (seeds 40000..40039) were used to choose `best_constant` and the reported PPO seed; neither set was used in training. Every controller sees the same plant, payload, target, delay and noise for a given seed. `return` is the environment reward (higher is better).
`random_search` is an ORACLE (best of 48 random sets + a 20-point Ki = 0 grid + Tuned + bandit + best_constant per scenario, chosen with hindsight): a bound for scenario-aware constant tuning over those candidates, not a deployable controller. Primary metric: episode return (success rate is descriptive).

**Analysis status: confirmatory.** These seeds were not used to train, select or tune anything; they confirm (or not) a design fixed earlier. Nothing may be re-tuned on them. One primary comparison: validation-selected PPO minus `best_constant`, `static` regime, feasible scenarios, paired median difference of return with a 95 % bootstrap CI. All other comparisons are secondary: paired Wilcoxon p-values, Holm-adjusted across the whole secondary family (feasible scenarios, all regimes). Infeasible scenarios (torque margin < 1.0 at any point, including after a payload change) are reported separately.

## Regime `static`

Best constant gains (chosen on validation): Kp 18.94, Ki 0.01, Kd 1.317 (validation return -7.775).
PPO seeds, validation mean return: ppo_s0 -7.718, ppo_s1 -7.741, ppo_s2 -7.725. Selected on validation: `ppo_s0`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 176 feasible scenarios of 200, the 24 infeasible ones are tabulated separately below.

Feasible scenarios: 176 of 200; infeasible: 24.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -9.715 ± 5.558 | -8.065 | -2.249 [-3.133, -1.902] | -3.560 [-4.085, -3.063] | [-5.756, -0.691] | 1.21e-28 | 3.01e-27 | 31.8 | 18.1 | 0.959 | 11 % | 0 % | 0 % |
| legacy | -50.493 ± 48.302 | -32.463 | -26.967 [-35.176, -20.721] | -44.338 [-51.161, -37.550] | [-63.140, -10.674] | 2.86e-30 | 8.3e-29 | 68.3 | 56.0 | 1.398 | 2 % | 0 % | 0 % |
| best_constant | -6.155 ± 2.870 | -5.569 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 27.1 | 3.7 | 0.565 | 56 % | 0 % | 0 % |
| zn | -18.974 ± 26.238 | -6.699 | -1.426 [-1.498, -1.343] | -12.819 [-16.839, -9.004] | [-2.695, -1.147] | 1.87e-22 | 3.36e-21 | 61.3 | 8.6 | 0.601 | 47 % | 100 % | 0 % |
| bandit | -6.212 ± 3.117 | -5.632 | -0.204 [-0.293, -0.161] | -0.057 [-0.288, +0.205] | [-0.500, +0.140] | 0.000274 | 0.00137 | 22.4 | 6.6 | 0.530 | 73 % | 24 % | 0 % |
| bandit_retune | -6.212 ± 3.117 | -5.632 | -0.204 [-0.293, -0.161] | -0.057 [-0.288, +0.205] | [-0.500, +0.140] | 0.000274 | 0.00137 | 22.4 | 6.6 | 0.530 | 73 % | 24 % | 0 % |
| random_search | -5.086 ± 1.933 | -4.898 | +0.479 [+0.390, +0.733] | +1.069 [+0.851, +1.308] | [+0.186, +1.361] | 8.2e-30 | 2.21e-28 | 25.1 | 1.0 | 0.543 | 77 % | 32 % | 0 % |
| ppo (selected) **(primary)** | -6.176 ± 2.692 | -5.718 | -0.203 [-0.237, -0.158] | -0.021 [-0.140, +0.121] | [-0.342, +0.007] | 1.27e-05 | nan | 25.4 | 4.6 | 0.581 | 59 % | 0 % | 0 % |
| ppo_s0 | -6.176 ± 2.692 | -5.718 | -0.203 [-0.237, -0.158] | -0.021 [-0.140, +0.121] | [-0.342, +0.007] | 1.27e-05 | 0.000152 | 25.4 | 4.6 | 0.581 | 59 % | 0 % | 0 % |
| ppo_s1 | -6.106 ± 2.813 | -5.538 | +0.023 [+0.016, +0.036] | +0.049 [+0.036, +0.063] | [-0.004, +0.075] | 1.39e-14 | 2.09e-13 | 26.9 | 3.6 | 0.561 | 57 % | 0 % | 0 % |
| ppo_s2 | -6.090 ± 2.839 | -5.503 | +0.045 [+0.038, +0.054] | +0.065 [+0.056, +0.075] | [+0.020, +0.109] | 1.23e-27 | 2.96e-26 | 27.1 | 3.6 | 0.567 | 57 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +1.069 (17.4 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected -2 %; per seed ppo_s0 -2 %, ppo_s1 5 %, ppo_s2 6 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): -0.204 [-0.293, -0.161].

PPO across training seeds (feasible test scenarios, mean return): ppo_s0 -6.176, ppo_s1 -6.106, ppo_s2 -6.090. Seed mean -6.124, std 0.037, range [-6.176, -6.090]; best constant -6.155.

### Infeasible scenarios (reported separately)

| controller | n | return mean | median |
|---|---|---|---|
| tuned | 24 | -43.924 | -43.428 |
| legacy | 24 | -42.401 | -43.445 |
| best_constant | 24 | -43.232 | -43.428 |
| zn | 24 | -61.615 | -74.060 |
| bandit | 24 | -41.795 | -43.428 |
| bandit_retune | 24 | -41.795 | -43.428 |
| random_search | 24 | -41.775 | -43.428 |
| ppo (selected) | 24 | -42.660 | -43.515 |
| ppo_s0 | 24 | -42.660 | -43.515 |
| ppo_s1 | 24 | -43.148 | -43.430 |
| ppo_s2 | 24 | -43.203 | -43.435 |

Infeasible seeds (min margin): 100015 (0.74), 100018 (0.69), 100024 (0.58), 100035 (0.96), 100040 (0.36), 100059 (0.52), 100060 (0.51), 100069 (0.68), 100081 (0.57), 100084 (0.67), 100087 (0.81), 100093 (0.83)...

## Regime `changes`

Best constant gains (chosen on validation): Kp 33.30, Ki 11.30, Kd 0.997 (validation return -20.311).
PPO seeds, validation mean return: ppo_s0 -20.343, ppo_s1 -21.236, ppo_s2 -21.447. Selected on validation: `ppo_s0`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 161 feasible scenarios of 200, the 39 infeasible ones are tabulated separately below.

Note: in this regime the target and payload change mid-episode, so overshoot, settling and success refer to the final target only; the return is the headline.

Feasible scenarios: 161 of 200; infeasible: 39.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -27.314 ± 32.875 | -18.845 | -5.666 [-7.051, -4.813] | -10.752 [-14.112, -7.845] | [-10.900, -2.700] | 2.86e-26 | 6e-25 | 15.5 | 1169.2 | 0.728 | 6 % | 0 % | 0 % |
| legacy | -103.481 ± 117.690 | -65.917 | -45.316 [-60.129, -39.337] | -86.920 [-106.734, -69.857] | [-95.740, -25.461] | 1.51e-27 | 3.46e-26 | 42.5 | 219.5 | 1.048 | 1 % | 0 % | 0 % |
| best_constant | -16.562 ± 14.820 | -12.848 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 11.1 | 27.4 | 0.587 | 25 % | 0 % | 0 % |
| zn | -28.543 ± 37.565 | -13.045 | -0.258 [-0.844, +0.436] | -11.982 [-17.244, -7.220] | [-2.046, +1.770] | 0.174 | 0.174 | 24.0 | 17.6 | 0.565 | 37 % | 100 % | 0 % |
| bandit | -13.192 ± 11.812 | -10.573 | +1.998 [+1.502, +2.528] | +3.370 [+2.625, +4.305] | [+0.447, +4.290] | 3.35e-19 | 5.36e-18 | 9.6 | 22.4 | 0.495 | 45 % | 25 % | 0 % |
| bandit_retune | -13.046 ± 11.597 | -10.629 | +1.863 [+1.429, +2.756] | +3.516 [+2.733, +4.464] | [+0.435, +4.596] | 4.76e-20 | 8.1e-19 | 9.4 | 123.9 | 0.477 | 47 % | 22 % | 0 % |
| random_search | -10.597 ± 7.632 | -9.576 | +3.008 [+2.544, +4.100] | +5.965 [+4.730, +7.419] | [+1.329, +7.524] | 1.63e-27 | 3.58e-26 | 9.2 | 6.2 | 0.435 | 76 % | 43 % | 0 % |
| ppo (selected) | -15.096 ± 12.522 | -11.654 | +1.316 [+0.934, +1.721] | +1.466 [+0.464, +2.627] | [-0.111, +3.068] | 1.58e-07 | 2.21e-06 | 10.8 | 21.2 | 0.490 | 46 % | 0 % | 0 % |
| ppo_s0 | -15.096 ± 12.522 | -11.654 | +1.316 [+0.934, +1.721] | +1.466 [+0.464, +2.627] | [-0.111, +3.068] | 1.58e-07 | 2.21e-06 | 10.8 | 21.2 | 0.490 | 46 % | 0 % | 0 % |
| ppo_s1 | -16.308 ± 16.887 | -11.313 | +1.644 [+1.202, +2.082] | +0.254 [-1.415, +1.733] | [-0.137, +3.844] | 1.43e-05 | 0.000158 | 11.7 | 15.0 | 0.480 | 44 % | 0 % | 0 % |
| ppo_s2 | -16.647 ± 17.715 | -11.595 | +1.551 [+1.118, +1.930] | -0.085 [-1.833, +1.411] | [-0.269, +3.795] | 5.75e-05 | 0.000575 | 11.8 | 16.6 | 0.496 | 42 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +5.965 (36.0 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected 25 %; per seed ppo_s0 25 %, ppo_s1 4 %, ppo_s2 -1 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): +1.998 [+1.502, +2.528].

PPO across training seeds (feasible test scenarios, mean return): ppo_s0 -15.096, ppo_s1 -16.308, ppo_s2 -16.647. Seed mean -16.017, std 0.666, range [-16.647, -15.096]; best constant -16.562.

### Infeasible scenarios (reported separately)

| controller | n | return mean | median |
|---|---|---|---|
| tuned | 39 | -114.962 | -63.755 |
| legacy | 39 | -115.336 | -81.248 |
| best_constant | 39 | -94.363 | -53.880 |
| zn | 39 | -124.625 | -92.498 |
| bandit | 39 | -90.598 | -50.801 |
| bandit_retune | 39 | -102.012 | -50.801 |
| random_search | 39 | -48.816 | -44.131 |
| ppo (selected) | 39 | -91.945 | -53.234 |
| ppo_s0 | 39 | -91.945 | -53.234 |
| ppo_s1 | 39 | -92.725 | -53.530 |
| ppo_s2 | 39 | -93.050 | -53.906 |

Infeasible seeds (min margin): 100004 (0.88), 100015 (0.74), 100016 (0.69), 100018 (0.69), 100024 (0.57), 100035 (0.55), 100040 (0.36), 100043 (0.90), 100059 (0.52), 100060 (0.51), 100068 (0.93), 100069 (0.68)...

## Regime `ood`

Best constant gains (chosen on validation): Kp 23.67, Ki 0.02, Kd 1.317 (validation return -9.850).
PPO seeds, validation mean return: ppo_s0 -9.888, ppo_s1 -9.862, ppo_s2 -9.856. Selected on validation: `ppo_s2`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 173 feasible scenarios of 200, the 27 infeasible ones are tabulated separately below.

Feasible scenarios: 173 of 200; infeasible: 27.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -11.183 ± 9.855 | -7.721 | -2.009 [-2.643, -1.548] | -3.768 [-4.496, -3.079] | [-5.752, -0.331] | 1.26e-23 | 2.4e-22 | 33.6 | 16.9 | 0.845 | 21 % | 0 % | 0 % |
| legacy | -52.137 ± 60.142 | -29.190 | -21.963 [-28.698, -17.550] | -44.721 [-53.156, -36.597] | [-56.778, -10.143] | 7.32e-30 | 2.05e-28 | 66.2 | 55.5 | 1.293 | 2 % | 0 % | 0 % |
| best_constant | -7.415 ± 5.734 | -5.818 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 28.0 | 6.2 | 0.620 | 51 % | 0 % | 0 % |
| zn | -19.115 ± 24.580 | -6.838 | -1.554 [-1.668, -1.341] | -11.700 [-15.358, -8.453] | [-3.012, -0.975] | 3.62e-24 | 7.23e-23 | 60.0 | 9.8 | 0.664 | 53 % | 100 % | 0 % |
| bandit | -7.654 ± 6.349 | -5.764 | -0.193 [-0.247, -0.132] | -0.238 [-0.455, -0.019] | [-0.566, +0.164] | 0.000124 | 0.000871 | 25.2 | 7.7 | 0.573 | 71 % | 24 % | 0 % |
| bandit_retune | -7.654 ± 6.349 | -5.764 | -0.193 [-0.247, -0.132] | -0.238 [-0.455, -0.019] | [-0.566, +0.164] | 0.000124 | 0.000871 | 25.2 | 7.7 | 0.573 | 71 % | 24 % | 0 % |
| random_search | -5.626 ± 2.962 | -5.029 | +0.570 [+0.497, +0.772] | +1.789 [+1.350, +2.299] | [+0.289, +1.714] | 1.2e-29 | 3.11e-28 | 27.0 | 1.0 | 0.628 | 79 % | 32 % | 0 % |
| ppo (selected) | -7.240 ± 5.231 | -5.693 | +0.054 [+0.026, +0.149] | +0.175 [+0.055, +0.303] | [-0.072, +0.335] | 9.17e-05 | 0.000825 | 29.1 | 4.9 | 0.650 | 53 % | 0 % | 0 % |
| ppo_s0 | -7.375 ± 5.361 | -5.809 | -0.078 [-0.091, -0.043] | +0.040 [-0.036, +0.122] | [-0.158, +0.063] | 0.0107 | 0.0213 | 27.5 | 5.7 | 0.647 | 59 % | 0 % | 0 % |
| ppo_s1 | -7.245 ± 5.185 | -5.770 | +0.025 [-0.021, +0.115] | +0.170 [+0.050, +0.300] | [-0.094, +0.316] | 0.00314 | 0.00942 | 28.9 | 4.8 | 0.651 | 52 % | 0 % | 0 % |
| ppo_s2 | -7.240 ± 5.231 | -5.693 | +0.054 [+0.026, +0.149] | +0.175 [+0.055, +0.303] | [-0.072, +0.335] | 9.17e-05 | 0.000825 | 29.1 | 4.9 | 0.650 | 53 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +1.789 (24.1 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected 10 %; per seed ppo_s0 2 %, ppo_s1 9 %, ppo_s2 10 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): -0.193 [-0.247, -0.132].

PPO across training seeds (feasible test scenarios, mean return): ppo_s0 -7.375, ppo_s1 -7.245, ppo_s2 -7.240. Seed mean -7.287, std 0.063, range [-7.375, -7.240]; best constant -7.415.

### Infeasible scenarios (reported separately)

| controller | n | return mean | median |
|---|---|---|---|
| tuned | 27 | -46.961 | -47.538 |
| legacy | 27 | -46.400 | -49.383 |
| best_constant | 27 | -45.532 | -47.538 |
| zn | 27 | -66.812 | -90.553 |
| bandit | 27 | -43.893 | -47.538 |
| bandit_retune | 27 | -43.893 | -47.538 |
| random_search | 27 | -43.844 | -47.538 |
| ppo (selected) | 27 | -46.020 | -47.543 |
| ppo_s0 | 27 | -45.375 | -47.616 |
| ppo_s1 | 27 | -45.949 | -47.540 |
| ppo_s2 | 27 | -46.020 | -47.543 |

Infeasible seeds (min margin): 100018 (0.80), 100021 (0.81), 100024 (0.41), 100035 (0.70), 100040 (0.28), 100050 (0.86), 100059 (0.29), 100060 (0.73), 100069 (0.68), 100070 (0.93), 100081 (0.71), 100084 (0.43)...

## Verdict

**Primary** (static, feasible, n=176): validation-selected PPO (`ppo_s0`) is WORSE than the best constant gains: paired median difference of return -0.203, 95 % CI [-0.237, -0.158] (Wilcoxon p = 1.27e-05, single primary test, unadjusted; analysis status: confirmatory).

Secondary comparisons against best_constant with Holm-adjusted p < 0.05: static/tuned (p=3e-27), static/legacy (p=8.3e-29), static/zn (p=3.4e-21), static/bandit (p=0.0014), static/bandit_retune (p=0.0014), static/random_search (p=2.2e-28), static/ppo_s0 (p=0.00015), static/ppo_s1 (p=2.1e-13), static/ppo_s2 (p=3e-26), changes/tuned (p=6e-25), changes/legacy (p=3.5e-26), changes/bandit (p=5.4e-18), changes/bandit_retune (p=8.1e-19), changes/random_search (p=3.6e-26), changes/ppo (p=2.2e-06), changes/ppo_s0 (p=2.2e-06), changes/ppo_s1 (p=0.00016), changes/ppo_s2 (p=0.00057), ood/tuned (p=2.4e-22), ood/legacy (p=2.1e-28), ood/zn (p=7.2e-23), ood/bandit (p=0.00087), ood/bandit_retune (p=0.00087), ood/random_search (p=3.1e-28), ood/ppo (p=0.00083), ood/ppo_s0 (p=0.021), ood/ppo_s1 (p=0.0094), ood/ppo_s2 (p=0.00083). The sign of the median difference in the tables gives the direction.

Everything above is simulated on the preliminary twin and has not been validated on hardware.
