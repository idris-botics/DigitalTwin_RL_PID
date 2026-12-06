# Controller comparison (PRE-VALIDATION, simulated on the unvalidated twin)

200 held-out paired TEST scenarios per regime (seeds 110000..110199); 40 VALIDATION scenarios (seeds 40000..40039) were used to choose `best_constant` and the reported PPO seed; neither set was used in training. Every controller sees the same plant, payload, target, delay and noise for a given seed. `return` is the environment reward (higher is better).
`random_search` is an ORACLE (best of 48 random sets + a 20-point Ki = 0 grid + Tuned + bandit + best_constant per scenario, chosen with hindsight): a bound for scenario-aware constant tuning over those candidates, not a deployable controller. Primary metric: episode return (success rate is descriptive).

**Analysis status: confirmatory.** These seeds were not used to train, select or tune anything; they confirm (or not) a design fixed earlier. Nothing may be re-tuned on them. One primary comparison: validation-selected PPO minus `best_constant`, `static` regime, feasible scenarios, paired median difference of return with a 95 % bootstrap CI. All other comparisons are secondary: paired Wilcoxon p-values, Holm-adjusted across the whole secondary family (feasible scenarios, all regimes). Infeasible scenarios (torque margin < 1.0 at any point, including after a payload change) are reported separately.

## Regime `static`

Best constant gains (chosen on validation): Kp 29.59, Ki 0.02, Kd 1.053 (validation return -6.825).
PPO seeds, validation mean return: ppo_s0 -6.983, ppo_s1 -7.125, ppo_s2 -6.963, ppo_s3 -7.038, ppo_s4 -6.934. Selected on validation: `ppo_s4`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 187 feasible scenarios of 200, the 13 infeasible ones are tabulated separately below.

Feasible scenarios: 187 of 200; infeasible: 13.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -6.391 ± 4.358 | -5.090 | -0.483 [-0.777, -0.135] | -1.260 [-1.568, -0.962] | [-2.105, +0.218] | 1.4e-11 | 5.58e-11 | 26.4 | 8.4 | 0.610 | 40 % | 0 % | 0 % |
| legacy | -29.421 ± 31.778 | -20.547 | -15.666 [-17.694, -13.916] | -24.289 [-28.959, -20.017] | [-25.405, -9.887] | 2.64e-32 | 2.9e-31 | 46.7 | 39.1 | 1.492 | 2 % | 0 % | 0 % |
| best_constant | -5.132 ± 2.752 | -4.550 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 22.4 | 4.1 | 0.456 | 61 % | 0 % | 0 % |
| zn | -14.987 ± 24.288 | -5.559 | -1.329 [-1.451, -1.203] | -9.856 [-13.543, -6.615] | [-2.229, -0.460] | 1.38e-24 | 1.24e-23 | 46.8 | 5.6 | 0.573 | 74 % | 100 % | 0 % |
| bandit | -5.056 ± 2.462 | -4.552 | -0.173 [-0.221, -0.129] | +0.075 [-0.054, +0.206] | [-0.395, +0.315] | 0.117 | 0.234 | 19.8 | 2.6 | 0.439 | 91 % | 31 % | 0 % |
| bandit_retune | -5.056 ± 2.462 | -4.552 | -0.173 [-0.221, -0.129] | +0.075 [-0.054, +0.206] | [-0.395, +0.315] | 0.117 | 0.234 | 19.8 | 2.6 | 0.439 | 91 % | 31 % | 0 % |
| random_search | -4.229 ± 1.872 | -3.919 | +0.496 [+0.437, +0.544] | +0.903 [+0.718, +1.092] | [+0.309, +0.790] | 8.81e-32 | 8.81e-31 | 21.6 | 0.5 | 0.537 | 88 % | 12 % | 0 % |
| ppo (selected) **(primary)** | -5.344 ± 2.941 | -4.781 | -0.152 [-0.181, -0.116] | -0.212 [-0.273, -0.147] | [-0.322, -0.077] | 1.95e-20 | nan | 21.6 | 5.4 | 0.448 | 60 % | 0 % | 0 % |
| ppo_s0 | -5.464 ± 3.152 | -4.850 | -0.204 [-0.279, -0.133] | -0.333 [-0.438, -0.221] | [-0.476, -0.022] | 8.54e-17 | 4.27e-16 | 21.5 | 6.2 | 0.521 | 62 % | 0 % | 0 % |
| ppo_s1 | -5.344 ± 2.490 | -4.853 | -0.314 [-0.350, -0.272] | -0.213 [-0.305, -0.115] | [-0.467, -0.021] | 2.49e-09 | 7.46e-09 | 20.9 | 2.9 | 0.485 | 80 % | 31 % | 0 % |
| ppo_s2 | -5.396 ± 2.905 | -4.816 | -0.198 [-0.217, -0.188] | -0.265 [-0.321, -0.203] | [-0.414, -0.153] | 4.38e-22 | 3.5e-21 | 21.9 | 5.2 | 0.462 | 60 % | 0 % | 0 % |
| ppo_s3 | -5.344 ± 2.697 | -4.700 | -0.166 [-0.222, -0.118] | -0.213 [-0.254, -0.171] | [-0.366, -0.039] | 7.21e-22 | 5.05e-21 | 22.1 | 4.3 | 0.470 | 64 % | 0 % | 0 % |
| ppo_s4 | -5.344 ± 2.941 | -4.781 | -0.152 [-0.181, -0.116] | -0.212 [-0.273, -0.147] | [-0.322, -0.077] | 1.95e-20 | 1.17e-19 | 21.6 | 5.4 | 0.448 | 60 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +0.903 (17.6 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected -24 %; per seed ppo_s0 -37 %, ppo_s1 -24 %, ppo_s2 -29 %, ppo_s3 -24 %, ppo_s4 -24 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): -0.173 [-0.221, -0.129].

PPO across training seeds (feasible test scenarios, mean return): ppo_s0 -5.464, ppo_s1 -5.344, ppo_s2 -5.396, ppo_s3 -5.344, ppo_s4 -5.344. Seed mean -5.379, std 0.047, range [-5.464, -5.344]; best constant -5.132.

### Infeasible scenarios (reported separately)

| controller | n | return mean | median |
|---|---|---|---|
| tuned | 13 | -38.228 | -30.624 |
| legacy | 13 | -36.739 | -29.551 |
| best_constant | 13 | -36.435 | -29.368 |
| zn | 13 | -57.458 | -61.664 |
| bandit | 13 | -36.311 | -29.368 |
| bandit_retune | 13 | -36.311 | -29.368 |
| random_search | 13 | -36.307 | -29.368 |
| ppo (selected) | 13 | -36.379 | -29.394 |
| ppo_s0 | 13 | -36.475 | -29.468 |
| ppo_s1 | 13 | -36.477 | -29.494 |
| ppo_s2 | 13 | -36.493 | -29.492 |
| ppo_s3 | 13 | -36.476 | -29.431 |
| ppo_s4 | 13 | -36.379 | -29.394 |

Infeasible seeds (min margin): 110027 (0.60), 110035 (0.36), 110037 (0.67), 110043 (0.79), 110055 (0.84), 110056 (0.56), 110076 (0.91), 110084 (0.82), 110103 (0.67), 110106 (0.55), 110120 (0.31), 110134 (0.74)...

## Verdict

**Primary** (static, feasible, n=187): validation-selected PPO (`ppo_s4`) is WORSE than the best constant gains: paired median difference of return -0.152, 95 % CI [-0.181, -0.116] (Wilcoxon p = 1.95e-20, single primary test, unadjusted; analysis status: confirmatory).

Secondary comparisons against best_constant with Holm-adjusted p < 0.05: static/tuned (p=5.6e-11), static/legacy (p=2.9e-31), static/zn (p=1.2e-23), static/random_search (p=8.8e-31), static/ppo_s0 (p=4.3e-16), static/ppo_s1 (p=7.5e-09), static/ppo_s2 (p=3.5e-21), static/ppo_s3 (p=5e-21), static/ppo_s4 (p=1.2e-19). The sign of the median difference in the tables gives the direction.

Everything above is simulated on the preliminary twin and has not been validated on hardware.
