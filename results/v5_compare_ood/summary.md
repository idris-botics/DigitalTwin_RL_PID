# Controller comparison (PRE-VALIDATION, simulated on the unvalidated twin)

200 held-out paired TEST scenarios per regime (seeds 110000..110199); 40 VALIDATION scenarios (seeds 40000..40039) were used to choose `best_constant` and the reported PPO seed; neither set was used in training. Every controller sees the same plant, payload, target, delay and noise for a given seed. `return` is the environment reward (higher is better).
`random_search` is an ORACLE (best of 48 random sets + a 20-point Ki = 0 grid + Tuned + bandit + best_constant per scenario, chosen with hindsight): a bound for scenario-aware constant tuning over those candidates, not a deployable controller. Primary metric: episode return (success rate is descriptive).

**Analysis status: confirmatory.** These seeds were not used to train, select or tune anything; they confirm (or not) a design fixed earlier. Nothing may be re-tuned on them. One primary comparison: validation-selected PPO minus `best_constant`, `static` regime, feasible scenarios, paired median difference of return with a 95 % bootstrap CI. All other comparisons are secondary: paired Wilcoxon p-values, Holm-adjusted across the whole secondary family (feasible scenarios, all regimes). Infeasible scenarios (torque margin < 1.0 at any point, including after a payload change) are reported separately.

## Regime `ood`

Best constant gains (chosen on validation): Kp 29.59, Ki 0.01, Kd 1.317 (validation return -8.744).
PPO seeds, validation mean return: ppo_s0 -8.929, ppo_s1 -9.002, ppo_s2 -8.873, ppo_s3 -8.964, ppo_s4 -8.850. Selected on validation: `ppo_s4`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 181 feasible scenarios of 200, the 19 infeasible ones are tabulated separately below.

Feasible scenarios: 181 of 200; infeasible: 19.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -8.246 ± 7.839 | -5.755 | -0.430 [-0.844, +0.033] | -2.005 [-2.568, -1.499] | [-3.385, +0.325] | 2.06e-09 | 1.23e-08 | 29.7 | 10.6 | 0.733 | 38 % | 0 % | 0 % |
| legacy | -39.287 ± 45.474 | -23.221 | -18.925 [-21.030, -15.486] | -33.046 [-39.662, -27.053] | [-39.593, -10.166] | 2.61e-31 | 3.14e-30 | 54.7 | 44.6 | 1.458 | 3 % | 0 % | 0 % |
| best_constant | -6.241 ± 5.009 | -5.121 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 25.3 | 4.7 | 0.523 | 61 % | 0 % | 0 % |
| zn | -14.899 ± 22.695 | -6.057 | -1.361 [-1.516, -1.224] | -8.658 [-11.829, -5.671] | [-2.243, -0.935] | 3.13e-27 | 3.13e-26 | 45.2 | 7.6 | 0.651 | 66 % | 100 % | 0 % |
| bandit | -6.312 ± 5.151 | -5.140 | -0.137 [-0.199, -0.066] | -0.070 [-0.207, +0.071] | [-0.328, +0.204] | 0.0122 | 0.0245 | 23.2 | 4.6 | 0.522 | 83 % | 31 % | 0 % |
| bandit_retune | -6.312 ± 5.151 | -5.140 | -0.137 [-0.199, -0.066] | -0.070 [-0.207, +0.071] | [-0.328, +0.204] | 0.0122 | 0.0245 | 23.2 | 4.6 | 0.522 | 83 % | 31 % | 0 % |
| random_search | -4.880 ± 2.876 | -4.487 | +0.601 [+0.559, +0.660] | +1.362 [+0.991, +1.798] | [+0.409, +0.941] | 5.82e-31 | 6.4e-30 | 24.5 | 0.6 | 0.551 | 85 % | 18 % | 0 % |
| ppo (selected) | -6.849 ± 6.077 | -5.455 | -0.038 [-0.142, +0.000] | -0.608 [-0.804, -0.421] | [-0.768, +0.050] | 1.98e-07 | 7.91e-07 | 25.0 | 7.6 | 0.516 | 54 % | 0 % | 0 % |
| ppo_s0 | -7.093 ± 6.484 | -5.431 | -0.120 [-0.244, -0.025] | -0.852 [-1.122, -0.594] | [-1.105, +0.106] | 1.65e-08 | 8.27e-08 | 25.0 | 8.4 | 0.614 | 61 % | 0 % | 0 % |
| ppo_s1 | -6.687 ± 5.416 | -5.374 | -0.314 [-0.353, -0.277] | -0.446 [-0.565, -0.335] | [-0.569, -0.213] | 4.35e-22 | 3.91e-21 | 24.2 | 4.9 | 0.517 | 73 % | 30 % | 0 % |
| ppo_s2 | -6.876 ± 6.002 | -5.518 | -0.088 [-0.193, -0.068] | -0.635 [-0.822, -0.458] | [-0.858, -0.027] | 2.85e-16 | 2e-15 | 25.2 | 7.4 | 0.532 | 55 % | 0 % | 0 % |
| ppo_s3 | -6.775 ± 5.685 | -5.450 | -0.326 [-0.389, -0.274] | -0.534 [-0.667, -0.409] | [-0.653, +0.030] | 1.56e-19 | 1.25e-18 | 25.4 | 6.5 | 0.541 | 55 % | 0 % | 0 % |
| ppo_s4 | -6.849 ± 6.077 | -5.455 | -0.038 [-0.142, +0.000] | -0.608 [-0.804, -0.421] | [-0.768, +0.050] | 1.98e-07 | 7.91e-07 | 25.0 | 7.6 | 0.516 | 54 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +1.362 (21.8 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected -45 %; per seed ppo_s0 -63 %, ppo_s1 -33 %, ppo_s2 -47 %, ppo_s3 -39 %, ppo_s4 -45 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): -0.137 [-0.199, -0.066].

PPO across training seeds (feasible test scenarios, mean return): ppo_s0 -7.093, ppo_s1 -6.687, ppo_s2 -6.876, ppo_s3 -6.775, ppo_s4 -6.849. Seed mean -6.856, std 0.136, range [-7.093, -6.687]; best constant -6.241.

### Infeasible scenarios (reported separately)

| controller | n | return mean | median |
|---|---|---|---|
| tuned | 19 | -43.302 | -41.296 |
| legacy | 19 | -49.109 | -45.560 |
| best_constant | 19 | -42.216 | -41.296 |
| zn | 19 | -67.229 | -88.729 |
| bandit | 19 | -41.732 | -41.296 |
| bandit_retune | 19 | -41.732 | -41.296 |
| random_search | 19 | -41.711 | -41.296 |
| ppo (selected) | 19 | -42.014 | -41.319 |
| ppo_s0 | 19 | -41.944 | -41.394 |
| ppo_s1 | 19 | -41.918 | -41.422 |
| ppo_s2 | 19 | -42.159 | -41.405 |
| ppo_s3 | 19 | -42.177 | -41.357 |
| ppo_s4 | 19 | -42.014 | -41.319 |

Infeasible seeds (min margin): 110027 (0.48), 110035 (0.17), 110037 (0.75), 110043 (0.48), 110047 (0.96), 110049 (0.91), 110055 (0.69), 110056 (0.33), 110076 (0.75), 110082 (0.90), 110084 (0.59), 110102 (0.78)...

## Verdict

No primary comparison was computed (no RL policy supplied, or the `static` regime was not run).

Secondary comparisons against best_constant with Holm-adjusted p < 0.05: ood/tuned (p=1.2e-08), ood/legacy (p=3.1e-30), ood/zn (p=3.1e-26), ood/bandit (p=0.024), ood/bandit_retune (p=0.024), ood/random_search (p=6.4e-30), ood/ppo (p=7.9e-07), ood/ppo_s0 (p=8.3e-08), ood/ppo_s1 (p=3.9e-21), ood/ppo_s2 (p=2e-15), ood/ppo_s3 (p=1.2e-18), ood/ppo_s4 (p=7.9e-07). The sign of the median difference in the tables gives the direction.

Everything above is simulated on the preliminary twin and has not been validated on hardware.
