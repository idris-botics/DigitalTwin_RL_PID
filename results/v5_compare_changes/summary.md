# Controller comparison (PRE-VALIDATION, simulated on the unvalidated twin)

200 held-out paired TEST scenarios per regime (seeds 110000..110199); 40 VALIDATION scenarios (seeds 40000..40039) were used to choose `best_constant` and the reported PPO seed; neither set was used in training. Every controller sees the same plant, payload, target, delay and noise for a given seed. `return` is the environment reward (higher is better).
`random_search` is an ORACLE (best of 48 random sets + a 20-point Ki = 0 grid + Tuned + bandit + best_constant per scenario, chosen with hindsight): a bound for scenario-aware constant tuning over those candidates, not a deployable controller. Primary metric: episode return (success rate is descriptive).

**Analysis status: confirmatory.** These seeds were not used to train, select or tune anything; they confirm (or not) a design fixed earlier. Nothing may be re-tuned on them. One primary comparison: validation-selected PPO minus `best_constant`, `static` regime, feasible scenarios, paired median difference of return with a 95 % bootstrap CI. All other comparisons are secondary: paired Wilcoxon p-values, Holm-adjusted across the whole secondary family (feasible scenarios, all regimes). Infeasible scenarios (torque margin < 1.0 at any point, including after a payload change) are reported separately.

## Regime `changes`

Best constant gains (chosen on validation): Kp 33.30, Ki 11.30, Kd 0.798 (validation return -15.357).
PPO seeds, validation mean return: ppo_s0 -14.849, ppo_s1 -14.820, ppo_s2 -14.917, ppo_s3 -15.339, ppo_s4 -14.550. Selected on validation: `ppo_s4`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 177 feasible scenarios of 200, the 23 infeasible ones are tabulated separately below.

Note: in this regime the target and payload change mid-episode, so overshoot, settling and success refer to the final target only; the return is the headline.

Feasible scenarios: 177 of 200; infeasible: 23.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -17.689 ± 18.343 | -12.447 | -1.911 [-2.678, -1.195] | -5.517 [-7.225, -4.077] | [-6.044, +0.096] | 4.39e-18 | 4.39e-17 | 12.5 | 97.6 | 0.529 | 34 % | 0 % | 0 % |
| legacy | -70.465 ± 107.249 | -43.642 | -31.696 [-36.709, -28.242] | -58.293 [-74.973, -44.062] | [-53.225, -18.988] | 8.49e-31 | 1.02e-29 | 28.7 | 107.0 | 1.183 | 1 % | 0 % | 0 % |
| best_constant | -12.172 ± 9.228 | -9.322 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 8.9 | 16.8 | 0.466 | 47 % | 0 % | 0 % |
| zn | -22.335 ± 32.850 | -10.843 | -1.501 [-2.031, -0.764] | -10.163 [-14.793, -6.124] | [-2.783, +1.250] | 0.00045 | 0.000899 | 21.9 | 10.7 | 0.563 | 56 % | 100 % | 0 % |
| bandit | -9.848 ± 6.493 | -8.275 | +1.021 [+0.707, +1.492] | +2.324 [+1.712, +2.987] | [-0.115, +3.056] | 5.13e-14 | 4.1e-13 | 7.7 | 12.3 | 0.441 | 72 % | 32 % | 0 % |
| bandit_retune | -9.475 ± 5.747 | -8.239 | +1.146 [+0.717, +1.692] | +2.696 [+1.945, +3.554] | [-0.153, +3.427] | 3.04e-13 | 2.13e-12 | 7.4 | 11.9 | 0.450 | 73 % | 27 % | 0 % |
| random_search | -8.409 ± 5.284 | -7.466 | +1.728 [+1.258, +2.192] | +3.763 [+3.047, +4.556] | [+0.594, +4.847] | 8.2e-30 | 9.02e-29 | 7.6 | 3.6 | 0.380 | 84 % | 22 % | 0 % |
| ppo (selected) | -11.304 ± 8.040 | -9.258 | +0.464 [+0.353, +0.716] | +0.868 [+0.609, +1.157] | [-0.079, +1.359] | 1.68e-12 | 8.42e-12 | 8.6 | 10.6 | 0.393 | 55 % | 0 % | 0 % |
| ppo_s0 | -11.540 ± 8.409 | -9.239 | +0.227 [+0.137, +0.381] | +0.632 [+0.483, +0.808] | [-0.016, +0.981] | 1.73e-15 | 1.56e-14 | 8.5 | 12.9 | 0.409 | 53 % | 0 % | 0 % |
| ppo_s1 | -10.786 ± 7.086 | -8.570 | +0.616 [+0.276, +1.001] | +1.386 [+1.032, +1.806] | [-0.112, +1.996] | 5.05e-13 | 3.03e-12 | 8.0 | 9.5 | 0.370 | 60 % | 37 % | 0 % |
| ppo_s2 | -11.672 ± 8.439 | -9.361 | +0.256 [+0.100, +0.389] | +0.500 [+0.250, +0.765] | [-0.258, +1.078] | 2.9e-05 | 8.69e-05 | 8.8 | 12.0 | 0.377 | 55 % | 0 % | 0 % |
| ppo_s3 | -12.056 ± 9.511 | -9.311 | +0.103 [+0.020, +0.322] | +0.116 [-0.211, +0.423] | [-0.300, +1.003] | 0.0296 | 0.0296 | 9.0 | 15.1 | 0.409 | 51 % | 0 % | 0 % |
| ppo_s4 | -11.304 ± 8.040 | -9.258 | +0.464 [+0.353, +0.716] | +0.868 [+0.609, +1.157] | [-0.079, +1.359] | 1.68e-12 | 8.42e-12 | 8.6 | 10.6 | 0.393 | 55 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +3.763 (30.9 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected 23 %; per seed ppo_s0 17 %, ppo_s1 37 %, ppo_s2 13 %, ppo_s3 3 %, ppo_s4 23 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): +1.021 [+0.707, +1.492].

PPO across training seeds (feasible test scenarios, mean return): ppo_s0 -11.540, ppo_s1 -10.786, ppo_s2 -11.672, ppo_s3 -12.056, ppo_s4 -11.304. Seed mean -11.472, std 0.420, range [-12.056, -10.786]; best constant -12.172.

### Infeasible scenarios (reported separately)

| controller | n | return mean | median |
|---|---|---|---|
| tuned | 23 | -90.362 | -50.139 |
| legacy | 23 | -77.688 | -68.249 |
| best_constant | 23 | -97.708 | -38.573 |
| zn | 23 | -75.207 | -82.172 |
| bandit | 23 | -100.352 | -33.638 |
| bandit_retune | 23 | -90.319 | -30.813 |
| random_search | 23 | -38.532 | -30.241 |
| ppo (selected) | 23 | -97.577 | -35.968 |
| ppo_s0 | 23 | -97.361 | -37.308 |
| ppo_s1 | 23 | -100.738 | -38.015 |
| ppo_s2 | 23 | -98.595 | -37.714 |
| ppo_s3 | 23 | -97.841 | -38.252 |
| ppo_s4 | 23 | -97.577 | -35.968 |

Infeasible seeds (min margin): 110002 (0.75), 110027 (0.60), 110034 (0.82), 110035 (0.36), 110037 (0.67), 110043 (0.79), 110049 (0.68), 110050 (0.62), 110053 (0.98), 110055 (0.84), 110056 (0.29), 110069 (0.47)...

## Verdict

No primary comparison was computed (no RL policy supplied, or the `static` regime was not run).

Secondary comparisons against best_constant with Holm-adjusted p < 0.05: changes/tuned (p=4.4e-17), changes/legacy (p=1e-29), changes/zn (p=0.0009), changes/bandit (p=4.1e-13), changes/bandit_retune (p=2.1e-12), changes/random_search (p=9e-29), changes/ppo (p=8.4e-12), changes/ppo_s0 (p=1.6e-14), changes/ppo_s1 (p=3e-12), changes/ppo_s2 (p=8.7e-05), changes/ppo_s3 (p=0.03), changes/ppo_s4 (p=8.4e-12). The sign of the median difference in the tables gives the direction.

Everything above is simulated on the preliminary twin and has not been validated on hardware.
