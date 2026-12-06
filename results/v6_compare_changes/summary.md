# Controller comparison (PRE-VALIDATION, simulated on the unvalidated twin)

200 held-out paired TEST scenarios per regime (seeds 130000..130199); 40 VALIDATION scenarios (seeds 40000..40039) were used to choose `best_constant` and the reported PPO seed; neither set was used in training. Every controller sees the same plant, payload, target, delay and noise for a given seed. `return` is the environment reward (higher is better).
`random_search` is an ORACLE (best of 48 random sets + a 20-point Ki = 0 grid + Tuned + bandit + best_constant per scenario, chosen with hindsight): a bound for scenario-aware constant tuning over those candidates, not a deployable controller. Primary metric: episode return (success rate is descriptive).

**Analysis status: confirmatory.** These seeds were not used to train, select or tune anything; they confirm (or not) a design fixed earlier. Nothing may be re-tuned on them. One primary comparison: validation-selected PPO minus `best_constant`, `static` regime, feasible scenarios, paired median difference of return with a 95 % bootstrap CI. All other comparisons are secondary: paired Wilcoxon p-values, Holm-adjusted across the whole secondary family (feasible scenarios, all regimes). Infeasible scenarios (torque margin < 1.0 at any point, including after a payload change) are reported separately.

## Regime `changes`

Best constant gains (chosen on validation): Kp 33.30, Ki 11.30, Kd 0.798 (validation return -15.357).
PPO seeds, validation mean return: ppo_s0 -15.001, ppo_s1 -14.799, ppo_s2 -15.001, ppo_s3 -15.144, ppo_s4 -14.884. Selected on validation: `ppo_s1`.

Filter: a scenario is *feasible* when the torque-feasibility margin stays >= 1.0 for the whole episode (initial context and after any payload change); the headline tables use the 180 feasible scenarios of 200, the 20 infeasible ones are tabulated separately below.

Note: in this regime the target and payload change mid-episode, so overshoot, settling and success refer to the final target only; the return is the headline.

Feasible scenarios: 180 of 200; infeasible: 20.

### Feasible scenarios (headline)

| controller | return mean ± std | median | Δmedian vs best_constant [95 % CI] | Δmean [95 % CI] | IQR of Δ | p (Wilcoxon) | p Holm | IAE | overshoot % | settle s | success | at a gain bound | diverged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuned | -15.255 ± 12.929 | -10.855 | -1.455 [-2.221, -0.695] | -3.767 [-4.956, -2.696] | [-4.900, +0.192] | 5.42e-15 | 5.42e-14 | 11.9 | 17.2 | 0.536 | 36 % | 0 % | 0 % |
| legacy | -67.470 ± 103.326 | -39.734 | -29.306 [-33.229, -26.944] | -55.982 [-71.173, -42.875] | [-48.587, -19.768] | 2.92e-31 | 3.51e-30 | 27.5 | 159.0 | 1.127 | 1 % | 0 % | 0 % |
| best_constant | -11.488 ± 8.859 | -8.751 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | [+0.000, +0.000] | nan | nan | 9.3 | 13.0 | 0.479 | 49 % | 0 % | 0 % |
| zn | -17.680 ± 23.142 | -10.380 | -1.348 [-1.863, -0.934] | -6.192 [-9.775, -2.982] | [-2.733, +1.132] | 0.000344 | 0.000344 | 17.2 | 11.7 | 0.577 | 57 % | 100 % | 0 % |
| bandit | -9.692 ± 6.872 | -8.150 | +0.957 [+0.733, +1.168] | +1.795 [+1.332, +2.293] | [-0.128, +2.669] | 9.17e-13 | 8.25e-12 | 8.2 | 6.3 | 0.397 | 80 % | 29 % | 0 % |
| bandit_retune | -9.485 ± 6.889 | -8.045 | +0.957 [+0.701, +1.191] | +2.003 [+1.480, +2.557] | [-0.187, +3.098] | 3.11e-12 | 2.49e-11 | 8.0 | 5.6 | 0.407 | 82 % | 29 % | 0 % |
| random_search | -8.126 ± 4.384 | -7.227 | +1.461 [+1.226, +1.840] | +3.361 [+2.623, +4.267] | [+0.586, +3.745] | 5.62e-30 | 6.18e-29 | 7.9 | 33.2 | 0.371 | 89 % | 22 % | 0 % |
| ppo (selected) | -10.420 ± 8.968 | -7.882 | +0.579 [+0.304, +0.872] | +1.068 [+0.645, +1.461] | [-0.181, +1.792] | 1.07e-09 | 6.44e-09 | 9.0 | 5.9 | 0.352 | 66 % | 0 % | 0 % |
| ppo_s0 | -10.788 ± 9.403 | -8.281 | +0.542 [+0.356, +0.809] | +0.700 [+0.328, +1.014] | [-0.072, +1.478] | 1.54e-10 | 1.08e-09 | 9.1 | 8.5 | 0.369 | 56 % | 0 % | 0 % |
| ppo_s1 | -10.420 ± 8.968 | -7.882 | +0.579 [+0.304, +0.872] | +1.068 [+0.645, +1.461] | [-0.181, +1.792] | 1.07e-09 | 6.44e-09 | 9.0 | 5.9 | 0.352 | 66 % | 0 % | 0 % |
| ppo_s2 | -11.176 ± 9.470 | -8.536 | +0.437 [+0.233, +0.586] | +0.312 [-0.012, +0.575] | [-0.092, +0.961] | 1.65e-07 | 4.94e-07 | 9.2 | 11.1 | 0.388 | 50 % | 0 % | 0 % |
| ppo_s3 | -10.598 ± 8.763 | -8.184 | +0.370 [+0.048, +0.662] | +0.889 [+0.490, +1.275] | [-0.382, +1.630] | 2.78e-05 | 5.55e-05 | 9.2 | 7.5 | 0.365 | 63 % | 1 % | 0 % |
| ppo_s4 | -10.498 ± 8.816 | -7.984 | +0.546 [+0.231, +0.739] | +0.990 [+0.605, +1.366] | [-0.145, +1.669] | 3.09e-09 | 1.24e-08 | 9.1 | 6.8 | 0.366 | 62 % | 0 % | 0 % |

Oracle headroom over best_constant (feasible): mean return +3.361 (29.3 % of |best_constant return|); this is what choosing the best constant gain set per scenario in hindsight would add (gains that change within an episode are not bounded by it).
Headroom captured (mean gain of the learned policy over best_constant divided by the oracle headroom): selected 32 %; per seed ppo_s0 21 %, ppo_s1 32 %, ppo_s2 9 %, ppo_s3 26 %, ppo_s4 29 %. Success rate is descriptive only; return is the headline.
Bandit vs best_constant (return, median difference): +0.957 [+0.733, +1.168].

PPO across training seeds (feasible test scenarios, mean return): ppo_s0 -10.788, ppo_s1 -10.420, ppo_s2 -11.176, ppo_s3 -10.598, ppo_s4 -10.498. Seed mean -10.696, std 0.270, range [-11.176, -10.420]; best constant -11.488.

### Infeasible scenarios (reported separately)

| controller | n | return mean | median |
|---|---|---|---|
| tuned | 20 | -98.855 | -76.480 |
| legacy | 20 | -138.020 | -97.601 |
| best_constant | 20 | -99.810 | -83.031 |
| zn | 20 | -84.816 | -91.383 |
| bandit | 20 | -70.352 | -73.927 |
| bandit_retune | 20 | -70.190 | -72.541 |
| random_search | 20 | -46.921 | -52.736 |
| ppo (selected) | 20 | -86.266 | -75.963 |
| ppo_s0 | 20 | -89.649 | -80.851 |
| ppo_s1 | 20 | -86.266 | -75.963 |
| ppo_s2 | 20 | -87.867 | -79.786 |
| ppo_s3 | 20 | -87.442 | -78.075 |
| ppo_s4 | 20 | -87.439 | -76.664 |

Infeasible seeds (min margin): 130003 (0.90), 130025 (0.72), 130045 (0.73), 130054 (0.88), 130066 (0.32), 130074 (0.55), 130093 (0.72), 130102 (0.75), 130112 (0.38), 130113 (0.88), 130135 (0.99), 130137 (0.37)...

## Verdict

No primary comparison was computed (no RL policy supplied, or the `static` regime was not run).

Secondary comparisons against best_constant with Holm-adjusted p < 0.05: changes/tuned (p=5.4e-14), changes/legacy (p=3.5e-30), changes/zn (p=0.00034), changes/bandit (p=8.3e-12), changes/bandit_retune (p=2.5e-11), changes/random_search (p=6.2e-29), changes/ppo (p=6.4e-09), changes/ppo_s0 (p=1.1e-09), changes/ppo_s1 (p=6.4e-09), changes/ppo_s2 (p=4.9e-07), changes/ppo_s3 (p=5.6e-05), changes/ppo_s4 (p=1.2e-08). The sign of the median difference in the tables gives the direction.

Everything above is simulated on the preliminary twin and has not been validated on hardware.
