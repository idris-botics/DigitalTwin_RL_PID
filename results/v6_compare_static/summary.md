# Controller comparison (PRE-VALIDATION, simulated on the unvalidated twin)

200 held-out paired TEST scenarios per regime (seeds 130000..130199); 40 VALIDATION scenarios (seeds 40000..40039) were used to choose `best_constant` and the reported PPO seed; neither set was used in training. Every controller sees the same plant, payload, target, delay and noise for a given seed. `return` is the environment reward (higher is better).
`random_search` is an ORACLE (best of 48 random sets + a 20-point Ki = 0 grid + Tuned + bandit + best_constant per scenario, chosen with hindsight): a bound for scenario-aware constant tuning over those candidates, not a deployable controller. Primary metric: episode return (success rate is descriptive).

**Analysis status: confirmatory.** These seeds were not used to train, select or tune anything; they confirm (or not) a design fixed earlier. Nothing may be re-tuned on them. One primary comparison: validation-selected PPO minus `best_constant`, `static` regime, feasible scenarios, paired median difference of return with a 95 % bootstrap CI. All other comparisons are secondary: paired Wilcoxon p-values, Holm-adjusted across the whole secondary family (feasible scenarios, all regimes). Infeasible scenarios (torque margin < 1.0 at any point, including after a payload change) are reported separately.

## Regime `static`

Best constant gains (chosen on validation): Kp 29.59, Ki 0.02, Kd 1.053 (validation return -6.825).
PPO seeds, validation mean return: ppo_s0 -6.737, ppo_s1 -6.749, ppo_s2 -6.890, ppo_s3 -6.764, ppo_s4 -6.740. Selected on validation: `ppo_s0`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 195 feasible scenarios of 200, the 5 infeasible ones are tabulated separately below.

Feasible scenarios: 195 of 200; infeasible: 5.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -6.527 ± 4.190 | -5.391 | -0.387 [-0.954, -0.140] | -1.320 [-1.610, -1.019] | [-2.210, +0.217] | 1.98e-12 | 1.36e-11 | 26.6 | 8.1 | 0.625 | 42 % | 0 % | 0 % |
| legacy | -27.351 ± 26.512 | -18.580 | -13.498 [-15.778, -12.406] | -22.144 [-25.663, -18.787] | [-23.847, -8.537] | 3.3e-33 | 3.3e-32 | 45.4 | 36.7 | 1.489 | 7 % | 0 % | 0 % |
| best_constant | -5.207 ± 2.561 | -4.636 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 22.7 | 3.9 | 0.459 | 60 % | 0 % | 0 % |
| zn | -12.448 ± 20.659 | -5.639 | -1.238 [-1.401, -1.133] | -7.241 [-10.138, -4.484] | [-1.954, -0.371] | 4.6e-24 | 4.14e-23 | 39.4 | 5.4 | 0.569 | 77 % | 100 % | 0 % |
| bandit | -5.051 ± 2.134 | -4.509 | -0.142 [-0.221, -0.028] | +0.156 [+0.028, +0.293] | [-0.374, +0.378] | 0.74 | 1 | 20.1 | 2.5 | 0.459 | 91 % | 28 % | 0 % |
| bandit_retune | -5.051 ± 2.134 | -4.509 | -0.142 [-0.221, -0.028] | +0.156 [+0.028, +0.293] | [-0.374, +0.378] | 0.74 | 1 | 20.1 | 2.5 | 0.459 | 91 % | 28 % | 0 % |
| random_search | -4.286 ± 1.843 | -3.942 | +0.501 [+0.457, +0.558] | +0.921 [+0.766, +1.088] | [+0.327, +0.888] | 2.02e-33 | 2.22e-32 | 22.0 | 0.5 | 0.578 | 90 % | 13 % | 0 % |
| ppo (selected) **(primary)** | -5.050 ± 2.442 | -4.488 | +0.036 [+0.020, +0.070] | +0.157 [+0.111, +0.209] | [-0.004, +0.222] | 2e-16 | nan | 22.0 | 3.5 | 0.458 | 65 % | 0 % | 0 % |
| ppo_s0 | -5.050 ± 2.442 | -4.488 | +0.036 [+0.020, +0.070] | +0.157 [+0.111, +0.209] | [-0.004, +0.222] | 2e-16 | 1.6e-15 | 22.0 | 3.5 | 0.458 | 65 % | 0 % | 0 % |
| ppo_s1 | -4.939 ± 2.148 | -4.561 | -0.051 [-0.088, +0.033] | +0.268 [+0.181, +0.358] | [-0.128, +0.546] | 0.00197 | 0.00788 | 22.1 | 2.0 | 0.461 | 72 % | 0 % | 0 % |
| ppo_s2 | -5.331 ± 2.647 | -4.706 | -0.103 [-0.128, -0.065] | -0.124 [-0.187, -0.050] | [-0.243, +0.003] | 1.94e-12 | 1.36e-11 | 22.4 | 4.6 | 0.482 | 59 % | 0 % | 0 % |
| ppo_s3 | -4.910 ± 2.023 | -4.557 | -0.064 [-0.113, -0.013] | +0.297 [+0.184, +0.411] | [-0.228, +0.630] | 0.035 | 0.105 | 22.4 | 1.5 | 0.478 | 74 % | 0 % | 0 % |
| ppo_s4 | -4.928 ± 2.110 | -4.562 | -0.021 [-0.078, +0.046] | +0.279 [+0.190, +0.371] | [-0.120, +0.562] | 0.000746 | 0.00373 | 22.4 | 2.0 | 0.471 | 72 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +0.921 (17.7 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected 17 %; per seed ppo_s0 17 %, ppo_s1 29 %, ppo_s2 -13 %, ppo_s3 32 %, ppo_s4 30 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): -0.142 [-0.221, -0.028].

PPO across training seeds (feasible test scenarios, mean return): ppo_s0 -5.050, ppo_s1 -4.939, ppo_s2 -5.331, ppo_s3 -4.910, ppo_s4 -4.928. Seed mean -5.032, std 0.157, range [-5.331, -4.910]; best constant -5.207.

### Infeasible scenarios (reported separately)

| controller | n | return mean | median |
|---|---|---|---|
| tuned | 5 | -40.143 | -27.276 |
| legacy | 5 | -38.565 | -25.188 |
| best_constant | 5 | -38.716 | -25.438 |
| zn | 5 | -58.586 | -60.072 |
| bandit | 5 | -38.037 | -25.165 |
| bandit_retune | 5 | -38.037 | -25.165 |
| random_search | 5 | -36.521 | -25.165 |
| ppo (selected) | 5 | -38.587 | -25.183 |
| ppo_s0 | 5 | -38.587 | -25.183 |
| ppo_s1 | 5 | -38.561 | -25.187 |
| ppo_s2 | 5 | -38.570 | -25.201 |
| ppo_s3 | 5 | -38.569 | -25.208 |
| ppo_s4 | 5 | -38.582 | -25.193 |

Infeasible seeds (min margin): 130066 (0.32), 130112 (0.38), 130113 (0.88), 130144 (0.78), 130186 (0.66)

## Verdict

**Primary** (static, feasible, n=195): validation-selected PPO (`ppo_s0`) is BETTER than the best constant gains: paired median difference of return +0.036, 95 % CI [+0.020, +0.070] (Wilcoxon p = 2e-16, single primary test, unadjusted; analysis status: confirmatory).

Secondary comparisons against best_constant with Holm-adjusted p < 0.05: static/tuned (p=1.4e-11), static/legacy (p=3.3e-32), static/zn (p=4.1e-23), static/random_search (p=2.2e-32), static/ppo_s0 (p=1.6e-15), static/ppo_s1 (p=0.0079), static/ppo_s2 (p=1.4e-11), static/ppo_s4 (p=0.0037). The sign of the median difference in the tables gives the direction.

Everything above is simulated on the preliminary twin and has not been validated on hardware.
