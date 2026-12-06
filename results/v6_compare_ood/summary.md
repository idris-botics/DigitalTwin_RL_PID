# Controller comparison (PRE-VALIDATION, simulated on the unvalidated twin)

200 held-out paired TEST scenarios per regime (seeds 130000..130199); 40 VALIDATION scenarios (seeds 40000..40039) were used to choose `best_constant` and the reported PPO seed; neither set was used in training. Every controller sees the same plant, payload, target, delay and noise for a given seed. `return` is the environment reward (higher is better).
`random_search` is an ORACLE (best of 48 random sets + a 20-point Ki = 0 grid + Tuned + bandit + best_constant per scenario, chosen with hindsight): a bound for scenario-aware constant tuning over those candidates, not a deployable controller. Primary metric: episode return (success rate is descriptive).

**Analysis status: confirmatory.** These seeds were not used to train, select or tune anything; they confirm (or not) a design fixed earlier. Nothing may be re-tuned on them. One primary comparison: validation-selected PPO minus `best_constant`, `static` regime, feasible scenarios, paired median difference of return with a 95 % bootstrap CI. All other comparisons are secondary: paired Wilcoxon p-values, Holm-adjusted across the whole secondary family (feasible scenarios, all regimes). Infeasible scenarios (torque margin < 1.0 at any point, including after a payload change) are reported separately.

## Regime `ood`

Best constant gains (chosen on validation): Kp 29.59, Ki 0.01, Kd 1.317 (validation return -8.744).
PPO seeds, validation mean return: ppo_s0 -8.645, ppo_s1 -8.620, ppo_s2 -8.811, ppo_s3 -8.597, ppo_s4 -8.610. Selected on validation: `ppo_s3`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 186 feasible scenarios of 200, the 14 infeasible ones are tabulated separately below.

Feasible scenarios: 186 of 200; infeasible: 14.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -7.744 ± 6.447 | -5.707 | -0.199 [-0.680, +0.028] | -1.771 [-2.240, -1.332] | [-3.117, +0.356] | 1.15e-07 | 8.06e-07 | 28.4 | 9.5 | 0.712 | 44 % | 0 % | 0 % |
| legacy | -35.109 ± 40.526 | -20.832 | -15.579 [-18.225, -13.537] | -29.136 [-34.816, -23.892] | [-28.627, -9.484] | 4.53e-32 | 4.99e-31 | 51.7 | 41.1 | 1.462 | 4 % | 0 % | 0 % |
| best_constant | -5.973 ± 3.794 | -4.889 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 24.5 | 4.0 | 0.523 | 63 % | 0 % | 0 % |
| zn | -11.654 ± 17.038 | -5.987 | -1.268 [-1.404, -1.153] | -5.681 [-8.051, -3.492] | [-2.063, -0.897] | 6.57e-29 | 6.57e-28 | 36.8 | 7.1 | 0.653 | 69 % | 100 % | 0 % |
| bandit | -5.972 ± 3.620 | -4.996 | -0.108 [-0.151, -0.053] | +0.001 [-0.113, +0.120] | [-0.298, +0.152] | 0.0207 | 0.062 | 22.7 | 3.9 | 0.534 | 85 % | 28 % | 0 % |
| bandit_retune | -5.972 ± 3.620 | -4.996 | -0.108 [-0.151, -0.053] | +0.001 [-0.113, +0.120] | [-0.298, +0.152] | 0.0207 | 0.062 | 22.7 | 3.9 | 0.534 | 85 % | 28 % | 0 % |
| random_search | -4.834 ± 2.458 | -4.271 | +0.608 [+0.514, +0.669] | +1.138 [+0.895, +1.426] | [+0.398, +0.950] | 4.14e-32 | 4.97e-31 | 24.0 | 0.6 | 0.588 | 90 % | 21 % | 0 % |
| ppo (selected) | -5.713 ± 3.269 | -4.763 | +0.036 [-0.024, +0.057] | +0.260 [+0.174, +0.362] | [-0.106, +0.414] | 0.000258 | 0.00155 | 24.4 | 2.8 | 0.556 | 72 % | 0 % | 0 % |
| ppo_s0 | -6.071 ± 4.277 | -4.774 | +0.091 [+0.063, +0.106] | -0.099 [-0.195, -0.018] | [-0.173, +0.147] | 0.397 | 0.397 | 24.3 | 5.1 | 0.559 | 60 % | 0 % | 0 % |
| ppo_s1 | -5.825 ± 3.621 | -4.829 | +0.021 [+0.010, +0.041] | +0.147 [+0.106, +0.192] | [-0.022, +0.236] | 7.07e-08 | 5.65e-07 | 24.2 | 3.4 | 0.529 | 68 % | 0 % | 0 % |
| ppo_s2 | -6.418 ± 4.675 | -4.894 | -0.026 [-0.069, +0.040] | -0.445 [-0.620, -0.298] | [-0.686, +0.118] | 0.000902 | 0.00361 | 24.7 | 6.2 | 0.571 | 56 % | 0 % | 0 % |
| ppo_s3 | -5.713 ± 3.269 | -4.763 | +0.036 [-0.024, +0.057] | +0.260 [+0.174, +0.362] | [-0.106, +0.414] | 0.000258 | 0.00155 | 24.4 | 2.8 | 0.556 | 72 % | 0 % | 0 % |
| ppo_s4 | -5.784 ± 3.509 | -4.778 | +0.036 [+0.027, +0.066] | +0.189 [+0.139, +0.245] | [-0.015, +0.268] | 1.53e-11 | 1.37e-10 | 24.3 | 3.4 | 0.553 | 69 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +1.138 (19.1 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected 23 %; per seed ppo_s0 -9 %, ppo_s1 13 %, ppo_s2 -39 %, ppo_s3 23 %, ppo_s4 17 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): -0.108 [-0.151, -0.053].

PPO across training seeds (feasible test scenarios, mean return): ppo_s0 -6.071, ppo_s1 -5.825, ppo_s2 -6.418, ppo_s3 -5.713, ppo_s4 -5.784. Seed mean -5.962, std 0.258, range [-6.418, -5.713]; best constant -5.973.

### Infeasible scenarios (reported separately)

| controller | n | return mean | median |
|---|---|---|---|
| tuned | 14 | -42.115 | -37.203 |
| legacy | 14 | -45.670 | -40.192 |
| best_constant | 14 | -37.489 | -37.203 |
| zn | 14 | -61.625 | -79.912 |
| bandit | 14 | -35.810 | -37.203 |
| bandit_retune | 14 | -35.810 | -37.203 |
| random_search | 14 | -35.790 | -37.203 |
| ppo (selected) | 14 | -36.383 | -37.240 |
| ppo_s0 | 14 | -36.799 | -37.221 |
| ppo_s1 | 14 | -36.603 | -37.221 |
| ppo_s2 | 14 | -36.661 | -37.242 |
| ppo_s3 | 14 | -36.383 | -37.240 |
| ppo_s4 | 14 | -36.684 | -37.231 |

Infeasible seeds (min margin): 130003 (0.88), 130025 (0.67), 130066 (0.22), 130104 (0.91), 130112 (0.24), 130113 (0.52), 130125 (0.96), 130137 (0.79), 130144 (0.60), 130172 (0.81), 130178 (0.97), 130180 (0.83)...

## Verdict

No primary comparison was computed (no RL policy supplied, or the `static` regime was not run).

Secondary comparisons against best_constant with Holm-adjusted p < 0.05: ood/tuned (p=8.1e-07), ood/legacy (p=5e-31), ood/zn (p=6.6e-28), ood/random_search (p=5e-31), ood/ppo (p=0.0015), ood/ppo_s1 (p=5.7e-07), ood/ppo_s2 (p=0.0036), ood/ppo_s3 (p=0.0015), ood/ppo_s4 (p=1.4e-10). The sign of the median difference in the tables gives the direction.

Everything above is simulated on the preliminary twin and has not been validated on hardware.
