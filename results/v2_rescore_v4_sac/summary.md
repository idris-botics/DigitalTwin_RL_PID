# Controller comparison (PRE-VALIDATION, simulated on the unvalidated twin)

200 held-out paired TEST scenarios per regime (seeds 100000..100199); 40 VALIDATION scenarios (seeds 40000..40039) were used to choose `best_constant` and the reported PPO seed; neither set was used in training. Every controller sees the same plant, payload, target, delay and noise for a given seed. `return` is the environment reward (higher is better).
`random_search` is an ORACLE (best of 48 random sets + a 20-point Ki = 0 grid + Tuned + bandit + best_constant per scenario, chosen with hindsight): a bound for scenario-aware constant tuning over those candidates, not a deployable controller. Primary metric: episode return (success rate is descriptive).

**Analysis status: confirmatory.** These seeds were not used to train, select or tune anything; they confirm (or not) a design fixed earlier. Nothing may be re-tuned on them. One primary comparison: validation-selected PPO minus `best_constant`, `static` regime, feasible scenarios, paired median difference of return with a 95 % bootstrap CI. All other comparisons are secondary: paired Wilcoxon p-values, Holm-adjusted across the whole secondary family (feasible scenarios, all regimes). Infeasible scenarios (torque margin < 1.0 at any point, including after a payload change) are reported separately.

## Regime `static`

Best constant gains (chosen on validation): Kp 18.94, Ki 0.01, Kd 1.317 (validation return -7.775).
PPO seeds, validation mean return: sac_s0 -7.989, sac_s1 -8.120, sac_s2 -8.028. Selected on validation: `sac_s0`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 176 feasible scenarios of 200, the 24 infeasible ones are tabulated separately below.

Feasible scenarios: 176 of 200; infeasible: 24.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -9.715 ± 5.558 | -8.065 | -2.249 [-3.133, -1.902] | -3.560 [-4.085, -3.063] | [-5.756, -0.691] | 1.21e-28 | 3.01e-27 | 31.8 | 18.1 | 0.959 | 11 % | 0 % | 0 % |
| legacy | -50.493 ± 48.302 | -32.463 | -26.967 [-35.176, -20.721] | -44.338 [-51.161, -37.550] | [-63.140, -10.674] | 2.86e-30 | 8.3e-29 | 68.3 | 56.0 | 1.398 | 2 % | 0 % | 0 % |
| best_constant | -6.155 ± 2.870 | -5.569 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 27.1 | 3.7 | 0.565 | 56 % | 0 % | 0 % |
| zn | -18.974 ± 26.238 | -6.699 | -1.426 [-1.498, -1.343] | -12.819 [-16.839, -9.004] | [-2.695, -1.147] | 1.87e-22 | 3.17e-21 | 61.3 | 8.6 | 0.601 | 47 % | 100 % | 0 % |
| bandit | -6.212 ± 3.117 | -5.632 | -0.204 [-0.293, -0.161] | -0.057 [-0.288, +0.205] | [-0.500, +0.140] | 0.000274 | 0.00192 | 22.4 | 6.6 | 0.530 | 73 % | 24 % | 0 % |
| bandit_retune | -6.212 ± 3.117 | -5.632 | -0.204 [-0.293, -0.161] | -0.057 [-0.288, +0.205] | [-0.500, +0.140] | 0.000274 | 0.00192 | 22.4 | 6.6 | 0.530 | 73 % | 24 % | 0 % |
| random_search | -5.086 ± 1.933 | -4.898 | +0.479 [+0.390, +0.733] | +1.069 [+0.851, +1.308] | [+0.186, +1.361] | 8.2e-30 | 2.21e-28 | 25.1 | 1.0 | 0.543 | 77 % | 32 % | 0 % |
| ppo (selected) **(primary)** | -6.593 ± 3.305 | -5.845 | -0.132 [-0.329, -0.022] | -0.438 [-0.599, -0.278] | [-1.109, +0.121] | 3.63e-06 | nan | 26.8 | 5.8 | 0.634 | 48 % | 0 % | 0 % |
| sac_s0 | -6.593 ± 3.305 | -5.845 | -0.132 [-0.329, -0.022] | -0.438 [-0.599, -0.278] | [-1.109, +0.121] | 3.63e-06 | 3.63e-05 | 26.8 | 5.8 | 0.634 | 48 % | 0 % | 0 % |
| sac_s1 | -6.656 ± 3.165 | -5.959 | -0.269 [-0.355, -0.150] | -0.501 [-0.599, -0.406] | [-0.894, -0.030] | 6.91e-21 | 1.11e-19 | 27.0 | 5.4 | 0.581 | 48 % | 0 % | 0 % |
| sac_s2 | -6.489 ± 2.997 | -5.793 | -0.156 [-0.234, -0.110] | -0.334 [-0.394, -0.274] | [-0.581, -0.016] | 1.55e-23 | 2.78e-22 | 27.4 | 4.1 | 0.584 | 54 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +1.069 (17.4 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected -41 %; per seed sac_s0 -41 %, sac_s1 -47 %, sac_s2 -31 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): -0.204 [-0.293, -0.161].

PPO across training seeds (feasible test scenarios, mean return): sac_s0 -6.593, sac_s1 -6.656, sac_s2 -6.489. Seed mean -6.579, std 0.069, range [-6.656, -6.489]; best constant -6.155.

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
| ppo (selected) | 24 | -42.827 | -43.504 |
| sac_s0 | 24 | -42.827 | -43.504 |
| sac_s1 | 24 | -43.252 | -43.442 |
| sac_s2 | 24 | -43.368 | -43.442 |

Infeasible seeds (min margin): 100015 (0.74), 100018 (0.69), 100024 (0.58), 100035 (0.96), 100040 (0.36), 100059 (0.52), 100060 (0.51), 100069 (0.68), 100081 (0.57), 100084 (0.67), 100087 (0.81), 100093 (0.83)...

## Regime `changes`

Best constant gains (chosen on validation): Kp 33.30, Ki 11.30, Kd 0.997 (validation return -20.311).
PPO seeds, validation mean return: sac_s0 -20.289, sac_s1 -21.916, sac_s2 -20.962. Selected on validation: `sac_s0`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 161 feasible scenarios of 200, the 39 infeasible ones are tabulated separately below.

Note: in this regime the target and payload change mid-episode, so overshoot, settling and success refer to the final target only; the return is the headline.

Feasible scenarios: 161 of 200; infeasible: 39.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -27.314 ± 32.875 | -18.845 | -5.666 [-7.051, -4.813] | -10.752 [-14.112, -7.845] | [-10.900, -2.700] | 2.86e-26 | 6.29e-25 | 15.5 | 1169.2 | 0.728 | 6 % | 0 % | 0 % |
| legacy | -103.481 ± 117.690 | -65.917 | -45.316 [-60.129, -39.337] | -86.920 [-106.734, -69.857] | [-95.740, -25.461] | 1.51e-27 | 3.61e-26 | 42.5 | 219.5 | 1.048 | 1 % | 0 % | 0 % |
| best_constant | -16.562 ± 14.820 | -12.848 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 11.1 | 27.4 | 0.587 | 25 % | 0 % | 0 % |
| zn | -28.543 ± 37.565 | -13.045 | -0.258 [-0.844, +0.436] | -11.982 [-17.244, -7.220] | [-2.046, +1.770] | 0.174 | 0.174 | 24.0 | 17.6 | 0.565 | 37 % | 100 % | 0 % |
| bandit | -13.192 ± 11.812 | -10.573 | +1.998 [+1.502, +2.528] | +3.370 [+2.625, +4.305] | [+0.447, +4.290] | 3.35e-19 | 4.69e-18 | 9.6 | 22.4 | 0.495 | 45 % | 25 % | 0 % |
| bandit_retune | -13.046 ± 11.597 | -10.629 | +1.863 [+1.429, +2.756] | +3.516 [+2.733, +4.464] | [+0.435, +4.596] | 4.76e-20 | 7.15e-19 | 9.4 | 123.9 | 0.477 | 47 % | 22 % | 0 % |
| random_search | -10.597 ± 7.632 | -9.576 | +3.008 [+2.544, +4.100] | +5.965 [+4.730, +7.419] | [+1.329, +7.524] | 1.63e-27 | 3.75e-26 | 9.2 | 6.2 | 0.435 | 76 % | 43 % | 0 % |
| ppo (selected) | -15.578 ± 11.995 | -12.645 | +0.904 [+0.602, +1.121] | +0.984 [-0.129, +2.298] | [-0.585, +1.973] | 0.000317 | 0.00192 | 11.9 | 15.0 | 0.576 | 42 % | 0 % | 0 % |
| sac_s0 | -15.578 ± 11.995 | -12.645 | +0.904 [+0.602, +1.121] | +0.984 [-0.129, +2.298] | [-0.585, +1.973] | 0.000317 | 0.00192 | 11.9 | 15.0 | 0.576 | 42 % | 0 % | 0 % |
| sac_s1 | -16.773 ± 16.086 | -12.430 | +0.910 [+0.501, +1.234] | -0.212 [-1.837, +1.280] | [-0.790, +2.174] | 0.00402 | 0.00803 | 12.1 | 172.2 | 0.555 | 44 % | 0 % | 0 % |
| sac_s2 | -16.183 ± 14.660 | -12.029 | +0.931 [+0.409, +1.277] | +0.379 [-0.902, +1.622] | [-0.780, +2.407] | 0.000487 | 0.00192 | 11.9 | 17.0 | 0.540 | 46 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +5.965 (36.0 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected 16 %; per seed sac_s0 16 %, sac_s1 -4 %, sac_s2 6 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): +1.998 [+1.502, +2.528].

PPO across training seeds (feasible test scenarios, mean return): sac_s0 -15.578, sac_s1 -16.773, sac_s2 -16.183. Seed mean -16.178, std 0.488, range [-16.773, -15.578]; best constant -16.562.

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
| ppo (selected) | 39 | -89.037 | -53.723 |
| sac_s0 | 39 | -89.037 | -53.723 |
| sac_s1 | 39 | -92.047 | -53.890 |
| sac_s2 | 39 | -92.725 | -54.362 |

Infeasible seeds (min margin): 100004 (0.88), 100015 (0.74), 100016 (0.69), 100018 (0.69), 100024 (0.57), 100035 (0.55), 100040 (0.36), 100043 (0.90), 100059 (0.52), 100060 (0.51), 100068 (0.93), 100069 (0.68)...

## Regime `ood`

Best constant gains (chosen on validation): Kp 23.67, Ki 0.02, Kd 1.317 (validation return -9.850).
PPO seeds, validation mean return: sac_s0 -10.032, sac_s1 -10.244, sac_s2 -10.162. Selected on validation: `sac_s0`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 173 feasible scenarios of 200, the 27 infeasible ones are tabulated separately below.

Feasible scenarios: 173 of 200; infeasible: 27.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -11.183 ± 9.855 | -7.721 | -2.009 [-2.643, -1.548] | -3.768 [-4.496, -3.079] | [-5.752, -0.331] | 1.26e-23 | 2.4e-22 | 33.6 | 16.9 | 0.845 | 21 % | 0 % | 0 % |
| legacy | -52.137 ± 60.142 | -29.190 | -21.963 [-28.698, -17.550] | -44.721 [-53.156, -36.597] | [-56.778, -10.143] | 7.32e-30 | 2.05e-28 | 66.2 | 55.5 | 1.293 | 2 % | 0 % | 0 % |
| best_constant | -7.415 ± 5.734 | -5.818 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 28.0 | 6.2 | 0.620 | 51 % | 0 % | 0 % |
| zn | -19.115 ± 24.580 | -6.838 | -1.554 [-1.668, -1.341] | -11.700 [-15.358, -8.453] | [-3.012, -0.975] | 3.62e-24 | 7.23e-23 | 60.0 | 9.8 | 0.664 | 53 % | 100 % | 0 % |
| bandit | -7.654 ± 6.349 | -5.764 | -0.193 [-0.247, -0.132] | -0.238 [-0.455, -0.019] | [-0.566, +0.164] | 0.000124 | 0.00112 | 25.2 | 7.7 | 0.573 | 71 % | 24 % | 0 % |
| bandit_retune | -7.654 ± 6.349 | -5.764 | -0.193 [-0.247, -0.132] | -0.238 [-0.455, -0.019] | [-0.566, +0.164] | 0.000124 | 0.00112 | 25.2 | 7.7 | 0.573 | 71 % | 24 % | 0 % |
| random_search | -5.626 ± 2.962 | -5.029 | +0.570 [+0.497, +0.772] | +1.789 [+1.350, +2.299] | [+0.289, +1.714] | 1.2e-29 | 3.11e-28 | 27.0 | 1.0 | 0.628 | 79 % | 32 % | 0 % |
| ppo (selected) | -7.891 ± 6.326 | -5.923 | -0.091 [-0.135, -0.057] | -0.476 [-0.642, -0.325] | [-0.469, +0.027] | 9.03e-11 | 1.17e-09 | 28.9 | 6.8 | 0.674 | 49 % | 0 % | 0 % |
| sac_s0 | -7.891 ± 6.326 | -5.923 | -0.091 [-0.135, -0.057] | -0.476 [-0.642, -0.325] | [-0.469, +0.027] | 9.03e-11 | 1.17e-09 | 28.9 | 6.8 | 0.674 | 49 % | 0 % | 0 % |
| sac_s1 | -7.889 ± 5.820 | -6.309 | -0.199 [-0.329, -0.139] | -0.473 [-0.570, -0.377] | [-0.749, -0.087] | 5.88e-25 | 1.24e-23 | 29.0 | 6.4 | 0.657 | 51 % | 0 % | 0 % |
| sac_s2 | -7.682 ± 5.443 | -6.067 | -0.162 [-0.232, -0.111] | -0.266 [-0.396, -0.132] | [-0.616, +0.012] | 2.37e-09 | 2.61e-08 | 29.4 | 5.3 | 0.658 | 52 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +1.789 (24.1 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected -27 %; per seed sac_s0 -27 %, sac_s1 -26 %, sac_s2 -15 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): -0.193 [-0.247, -0.132].

PPO across training seeds (feasible test scenarios, mean return): sac_s0 -7.891, sac_s1 -7.889, sac_s2 -7.682. Seed mean -7.820, std 0.098, range [-7.891, -7.682]; best constant -7.415.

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
| ppo (selected) | 27 | -45.271 | -47.603 |
| sac_s0 | 27 | -45.271 | -47.603 |
| sac_s1 | 27 | -46.097 | -47.549 |
| sac_s2 | 27 | -46.029 | -47.550 |

Infeasible seeds (min margin): 100018 (0.80), 100021 (0.81), 100024 (0.41), 100035 (0.70), 100040 (0.28), 100050 (0.86), 100059 (0.29), 100060 (0.73), 100069 (0.68), 100070 (0.93), 100081 (0.71), 100084 (0.43)...

## Verdict

**Primary** (static, feasible, n=176): validation-selected PPO (`sac_s0`) is WORSE than the best constant gains: paired median difference of return -0.132, 95 % CI [-0.329, -0.022] (Wilcoxon p = 3.63e-06, single primary test, unadjusted; analysis status: confirmatory).

Secondary comparisons against best_constant with Holm-adjusted p < 0.05: static/tuned (p=3e-27), static/legacy (p=8.3e-29), static/zn (p=3.2e-21), static/bandit (p=0.0019), static/bandit_retune (p=0.0019), static/random_search (p=2.2e-28), static/sac_s0 (p=3.6e-05), static/sac_s1 (p=1.1e-19), static/sac_s2 (p=2.8e-22), changes/tuned (p=6.3e-25), changes/legacy (p=3.6e-26), changes/bandit (p=4.7e-18), changes/bandit_retune (p=7.1e-19), changes/random_search (p=3.7e-26), changes/ppo (p=0.0019), changes/sac_s0 (p=0.0019), changes/sac_s1 (p=0.008), changes/sac_s2 (p=0.0019), ood/tuned (p=2.4e-22), ood/legacy (p=2.1e-28), ood/zn (p=7.2e-23), ood/bandit (p=0.0011), ood/bandit_retune (p=0.0011), ood/random_search (p=3.1e-28), ood/ppo (p=1.2e-09), ood/sac_s0 (p=1.2e-09), ood/sac_s1 (p=1.2e-23), ood/sac_s2 (p=2.6e-08). The sign of the median difference in the tables gives the direction.

Everything above is simulated on the preliminary twin and has not been validated on hardware.
