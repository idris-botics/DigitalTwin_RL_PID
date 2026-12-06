# Experiment B2: bench-test identification and relay autotuning (simulation only, pre-validation)

400 cases = 100 held-out synthetic motors (zoo seeds 4000-4099) x load families ['ratio0', 'ratio1', 'ratio4', 'gravity2']; judged on the TRUE nonlinear twin; bench-test noise 2 count rms plus quantisation; relay comparator `tyreus_luyben` (best relay rule on the training motors). The bench tests run on the true LINEAR plant without friction, backlash or electrical pole, so they are an upper bound on what identification buys.

## Primary (pre-specified): cost difference, paired per case (positive = the first named setting costs more), Holm over 3

| comparison | pairs | median difference [95 % CI] | mean | share of cases where the first costs more | p | Holm p |
|---|---|---|---|---|---|---|
| universal: datasheet minus identified (all loads) | 400 | -0.009 [-0.014, -0.003] | +0.102 | 44 % | 0.0755 | 0.0755 |
| relay tyreus_luyben minus universal (datasheet), free-inertia loads | 300 | +3.163 [+2.262, +4.317] | +5.623 | 97 % | 1.53e-47 | 4.6e-47 |
| relay tyreus_luyben minus universal (datasheet), gravity arm | 100 | +0.226 [-0.052, +1.176] | +1.591 | 54 % | 2.95e-05 | 5.89e-05 |

## Meeting the spec and cost (descriptive; relay and failed tests count as failures)

| family | information | method | cases | applied | meets spec [Wilson 95 %] | median cost | 90th pct cost |
|---|---|---|---|---|---|---|---|
| all | datasheet | universal | 400 | 400 | 96 % [93, 97] | 3.34 | 7.84 |
| all | identified | universal | 400 | 400 | 97 % [95, 98] | 3.30 | 7.37 |
| all | true | universal | 400 | 400 | 97 % [95, 98] | 3.30 | 7.37 |
| all | datasheet | pole_placement_design | 400 | 400 | 71 % [66, 75] | 5.84 | 827.48 |
| all | identified | pole_placement_design | 400 | 400 | 72 % [67, 76] | 5.60 | 800.71 |
| all | datasheet | tyreus_luyben | 400 | 400 | 47 % [42, 52] | 7.03 | 19.54 |
| all | identified | tyreus_luyben | 400 | 400 | 48 % [43, 53] | 6.79 | 17.21 |
| all | relay | zn_closed_loop | 400 | 400 | 28 % [23, 32] | 8.39 | 24.50 |
| all | relay | zn_some_overshoot | 400 | 400 | 40 % [35, 45] | 7.70 | 17.89 |
| all | relay | zn_no_overshoot | 400 | 400 | 26 % [22, 30] | 10.75 | 34.73 |
| all | relay | tyreus_luyben | 400 | 400 | 52 % [47, 57] | 6.86 | 16.71 |
| ratio0 | datasheet | universal | 100 | 100 | 94 % [88, 97] | 2.46 | 7.36 |
| ratio0 | identified | universal | 100 | 100 | 100 % [96, 100] | 2.40 | 5.58 |
| ratio0 | true | universal | 100 | 100 | 100 % [96, 100] | 2.39 | 5.58 |
| ratio0 | datasheet | pole_placement_design | 100 | 100 | 93 % [86, 97] | 4.40 | 8.45 |
| ratio0 | identified | pole_placement_design | 100 | 100 | 98 % [93, 99] | 4.33 | 6.66 |
| ratio0 | datasheet | tyreus_luyben | 100 | 100 | 56 % [46, 65] | 5.12 | 16.78 |
| ratio0 | identified | tyreus_luyben | 100 | 100 | 61 % [51, 70] | 4.98 | 12.99 |
| ratio0 | relay | zn_closed_loop | 100 | 100 | 24 % [17, 33] | 6.42 | 16.45 |
| ratio0 | relay | zn_some_overshoot | 100 | 100 | 55 % [45, 64] | 6.08 | 12.17 |
| ratio0 | relay | zn_no_overshoot | 100 | 100 | 35 % [26, 45] | 7.37 | 19.47 |
| ratio0 | relay | tyreus_luyben | 100 | 100 | 61 % [51, 70] | 5.12 | 12.54 |
| ratio1 | datasheet | universal | 100 | 100 | 100 % [96, 100] | 2.82 | 6.32 |
| ratio1 | identified | universal | 100 | 100 | 100 % [96, 100] | 2.88 | 6.33 |
| ratio1 | true | universal | 100 | 100 | 100 % [96, 100] | 2.84 | 6.33 |
| ratio1 | datasheet | pole_placement_design | 100 | 100 | 97 % [92, 99] | 4.77 | 7.79 |
| ratio1 | identified | pole_placement_design | 100 | 100 | 98 % [93, 99] | 4.87 | 7.30 |
| ratio1 | datasheet | tyreus_luyben | 100 | 100 | 45 % [36, 55] | 7.02 | 18.34 |
| ratio1 | identified | tyreus_luyben | 100 | 100 | 46 % [37, 56] | 6.95 | 17.12 |
| ratio1 | relay | zn_closed_loop | 100 | 100 | 22 % [15, 31] | 8.52 | 21.89 |
| ratio1 | relay | zn_some_overshoot | 100 | 100 | 40 % [31, 50] | 6.98 | 17.52 |
| ratio1 | relay | zn_no_overshoot | 100 | 100 | 27 % [19, 36] | 9.68 | 29.58 |
| ratio1 | relay | tyreus_luyben | 100 | 100 | 50 % [40, 60] | 7.17 | 15.64 |
| ratio4 | datasheet | universal | 100 | 100 | 94 % [88, 97] | 3.59 | 9.39 |
| ratio4 | identified | universal | 100 | 100 | 94 % [88, 97] | 3.61 | 9.39 |
| ratio4 | true | universal | 100 | 100 | 94 % [88, 97] | 3.60 | 9.39 |
| ratio4 | datasheet | pole_placement_design | 100 | 100 | 93 % [86, 97] | 5.39 | 8.96 |
| ratio4 | identified | pole_placement_design | 100 | 100 | 91 % [84, 95] | 5.55 | 9.38 |
| ratio4 | datasheet | tyreus_luyben | 100 | 100 | 27 % [19, 36] | 11.86 | 27.10 |
| ratio4 | identified | tyreus_luyben | 100 | 100 | 25 % [18, 34] | 11.83 | 26.23 |
| ratio4 | relay | zn_closed_loop | 100 | 100 | 18 % [12, 27] | 13.88 | 45.09 |
| ratio4 | relay | zn_some_overshoot | 100 | 100 | 24 % [17, 33] | 10.49 | 27.09 |
| ratio4 | relay | zn_no_overshoot | 100 | 100 | 12 % [7, 20] | 14.73 | 81.17 |
| ratio4 | relay | tyreus_luyben | 100 | 100 | 27 % [19, 36] | 10.87 | 25.21 |
| gravity2 | datasheet | universal | 100 | 100 | 95 % [89, 98] | 4.10 | 7.73 |
| gravity2 | identified | universal | 100 | 100 | 95 % [89, 98] | 4.19 | 7.74 |
| gravity2 | true | universal | 100 | 100 | 95 % [89, 98] | 4.19 | 7.74 |
| gravity2 | datasheet | pole_placement_design | 100 | 100 | 0 % [0, 4] | 769.02 | 952.15 |
| gravity2 | identified | pole_placement_design | 100 | 100 | 0 % [0, 4] | 720.99 | 945.23 |
| gravity2 | datasheet | tyreus_luyben | 100 | 100 | 60 % [50, 69] | 6.16 | 10.20 |
| gravity2 | identified | tyreus_luyben | 100 | 100 | 61 % [51, 70] | 5.95 | 9.26 |
| gravity2 | relay | zn_closed_loop | 100 | 100 | 46 % [37, 56] | 7.65 | 13.63 |
| gravity2 | relay | zn_some_overshoot | 100 | 100 | 40 % [31, 50] | 8.06 | 13.79 |
| gravity2 | relay | zn_no_overshoot | 100 | 100 | 29 % [21, 39] | 11.09 | 25.66 |
| gravity2 | relay | tyreus_luyben | 100 | 100 | 69 % [59, 77] | 5.56 | 11.18 |

## Test accuracy (median / 90th percentile of |ln(estimate / truth)|)

| quantity | median | 90th pct |
|---|---|---|
| datasheet b | 0.175 | 0.677 |
| datasheet a | 0.182 | 0.696 |
| identified b | 0.000 | 0.001 |
| identified a | 0.000 | 0.001 |
| relay Ku | 0.206 | 1.225 |
| relay Tu | 0.103 | 0.335 |

Relay tests that produced a usable oscillation: 100 % of 400 cases. Median pulse-test duration 1.5 s.

Not covered: real motors, friction, backlash, actuator saturation during the test, proprietary autotuners; zoo assumptions (`tuning/zoo.py`) apply.
