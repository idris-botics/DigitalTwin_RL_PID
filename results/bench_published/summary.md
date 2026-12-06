# Benchmark: published tuning rules and this repository's analytic stage (simulation only, pre-validation)

300 cases = 100 synthetic motors (zoo seeds 2000-2099) x load inertia ratios [0.0, 1.0, 4.0]; judged on the TRUE nonlinear twin. Spec: overshoot <= 5 %, settling <= 1 s, steady-state error <= 0.5 deg, stable. 'Cost ratio' = cost / best cost of a 150-candidate random search around the analytic design (a reference, not an oracle); the spec is met by some reference candidate in 100 % of the cases.

| information | method | cases | stable | meets spec [Wilson 95 %] | meets, of cases where the reference search met it | within noise limit | median cost | median cost ratio | median overshoot [%] | median peak current [A] |
|---|---|---|---|---|---|---|---|---|---|---|
| datasheet | zn_closed_loop | 300 | 54 % | 11 % [8, 15] | 11 % | 96 % | 10.69 | 2.79 | 8.3 | 10.7 |
| datasheet | zn_some_overshoot | 300 | 94 % | 41 % [36, 47] | 41 % | 96 % | 7.79 | 2.18 | 5.9 | 8.6 |
| datasheet | zn_no_overshoot | 300 | 91 % | 33 % [28, 38] | 33 % | 98 % | 9.43 | 3.08 | 9.4 | 8.4 |
| datasheet | tyreus_luyben | 300 | 100 % | 47 % [41, 52] | 47 % | 97 % | 8.47 | 1.94 | 6.0 | 10.5 |
| datasheet | zn_reaction_curve | 300 | 95 % | 24 % [20, 29] | 24 % | 99 % | 16.97 | 5.87 | 15.3 | 7.1 |
| datasheet | cohen_coon_integrating | 300 | 96 % | 30 % [25, 36] | 30 % | 99 % | 13.83 | 4.80 | 12.3 | 7.1 |
| datasheet | simc_tight | 300 | 7 % | 4 % [2, 6] | 4 % | 77 % | 8.45 | 1.95 | 4.8 | 11.2 |
| datasheet | simc_spec | 300 | 100 % | 25 % [20, 30] | 25 % | 100 % | 10.85 | 3.75 | 9.4 | 7.1 |
| datasheet | pole_placement_design | 300 | 100 % | 93 % [90, 95] | 93 % | 100 % | 5.44 | 1.47 | 0.0 | 5.9 |
| true | zn_closed_loop | 300 | 58 % | 8 % [5, 12] | 8 % | 96 % | 9.23 | 2.77 | 8.2 | 10.8 |
| true | zn_some_overshoot | 300 | 100 % | 49 % [43, 54] | 49 % | 96 % | 7.46 | 1.96 | 5.2 | 8.4 |
| true | zn_no_overshoot | 300 | 100 % | 35 % [30, 41] | 35 % | 98 % | 9.13 | 2.81 | 9.1 | 8.1 |
| true | tyreus_luyben | 300 | 100 % | 48 % [43, 54] | 48 % | 96 % | 8.48 | 1.99 | 6.1 | 10.3 |
| true | zn_reaction_curve | 300 | 100 % | 29 % [24, 35] | 29 % | 99 % | 15.94 | 5.76 | 15.2 | 7.0 |
| true | cohen_coon_integrating | 300 | 100 % | 33 % [28, 39] | 33 % | 99 % | 12.80 | 4.74 | 12.1 | 6.9 |
| true | simc_tight | 300 | 5 % | 5 % [3, 8] | 5 % | 76 % | 8.21 | 1.84 | 4.5 | 11.1 |
| true | simc_spec | 300 | 100 % | 25 % [21, 31] | 25 % | 99 % | 10.83 | 3.74 | 9.0 | 7.1 |
| true | pole_placement_design | 300 | 100 % | 95 % [92, 97] | 95 % | 99 % | 5.16 | 1.41 | 0.0 | 5.9 |

## Primary (pre-specified): cost of each published rule minus cost of `pole_placement_design`, `datasheet` information, paired per case

| rule | pairs | median difference [95 % CI] | mean | share of cases where the rule costs more | p (Wilcoxon) | Holm p |
|---|---|---|---|---|---|---|
| zn_closed_loop | 300 | +4.17 [+2.97, +6.00] | +14.22 | 76 % | 4.26e-34 | 1.71e-33 |
| zn_some_overshoot | 300 | +1.20 [+0.77, +1.98] | +6.67 | 71 % | 5.26e-29 | 1.58e-28 |
| zn_no_overshoot | 300 | +3.35 [+2.66, +4.68] | +19.56 | 90 % | 4.35e-47 | 3.05e-46 |
| tyreus_luyben | 300 | +1.26 [+0.70, +2.29] | +6.05 | 63 % | 2.6e-18 | 5.21e-18 |
| zn_reaction_curve | 300 | +11.53 [+7.35, +14.18] | +79.17 | 87 % | 3.48e-46 | 2.09e-45 |
| cohen_coon_integrating | 300 | +8.35 [+5.19, +10.72] | +66.20 | 84 % | 2.66e-43 | 1.33e-42 |
| simc_tight | 300 | +1.04 [+0.34, +2.08] | +12.49 | 57 % | 3.18e-16 | 3.18e-16 |
| simc_spec | 300 | +5.98 [+5.31, +6.41] | +8.72 | 100 % | 8.9e-51 | 7.12e-50 |

Not covered: proprietary autotuners, relay autotuning with measurement noise, gravity loads (the reaction-curve rules need an integrating plant), real motors.
