# Experiment B2: bench-test identification and relay autotuning (simulation only, pre-validation)

400 cases = 100 held-out synthetic motors (zoo seeds 4000-4099) x load families ['ratio0', 'ratio1', 'ratio4', 'gravity2']; judged on the TRUE nonlinear twin; bench-test noise 0.5 count rms plus quantisation; relay comparator `tyreus_luyben` (best relay rule on the training motors). The bench tests run on the true LINEAR plant without friction, backlash or electrical pole, so they are an upper bound on what identification buys.

## Primary (pre-specified): cost difference, paired per case (positive = the first named setting costs more), Holm over 3

| comparison | pairs | median difference [95 % CI] | mean | share of cases where the first costs more | p | Holm p |
|---|---|---|---|---|---|---|
| universal: datasheet minus identified (all loads) | 400 | -0.009 [-0.014, -0.002] | +0.102 | 44 % | 0.172 | 0.172 |
| relay tyreus_luyben minus universal (datasheet), free-inertia loads | 300 | +2.885 [+2.142, +3.960] | +5.178 | 97 % | 3.8e-47 | 1.14e-46 |
| relay tyreus_luyben minus universal (datasheet), gravity arm | 100 | +0.087 [-0.061, +0.928] | +1.468 | 52 % | 0.000126 | 0.000252 |

## Meeting the spec and cost (descriptive; relay and failed tests count as failures)

| family | information | method | cases | applied | meets spec [Wilson 95 %] | median cost | 90th pct cost |
|---|---|---|---|---|---|---|---|
| all | datasheet | universal | 400 | 400 | 96 % [93, 97] | 3.34 | 7.84 |
| all | identified | universal | 400 | 400 | 97 % [95, 98] | 3.30 | 7.37 |
| all | true | universal | 400 | 400 | 97 % [95, 98] | 3.30 | 7.37 |
| all | datasheet | pole_placement_design | 400 | 400 | 71 % [66, 75] | 5.84 | 827.48 |
| all | identified | pole_placement_design | 400 | 400 | 72 % [67, 76] | 5.60 | 800.71 |
| all | datasheet | tyreus_luyben | 400 | 400 | 47 % [42, 52] | 7.03 | 19.54 |
| all | identified | tyreus_luyben | 400 | 400 | 48 % [43, 53] | 6.79 | 17.22 |
| all | relay | zn_closed_loop | 400 | 400 | 25 % [21, 29] | 8.23 | 21.55 |
| all | relay | zn_some_overshoot | 400 | 400 | 41 % [36, 46] | 7.57 | 15.88 |
| all | relay | zn_no_overshoot | 400 | 400 | 27 % [23, 31] | 10.13 | 26.10 |
| all | relay | tyreus_luyben | 400 | 400 | 55 % [50, 59] | 6.66 | 16.19 |
| ratio0 | datasheet | universal | 100 | 100 | 94 % [88, 97] | 2.46 | 7.36 |
| ratio0 | identified | universal | 100 | 100 | 100 % [96, 100] | 2.41 | 5.58 |
| ratio0 | true | universal | 100 | 100 | 100 % [96, 100] | 2.39 | 5.58 |
| ratio0 | datasheet | pole_placement_design | 100 | 100 | 93 % [86, 97] | 4.40 | 8.45 |
| ratio0 | identified | pole_placement_design | 100 | 100 | 97 % [92, 99] | 4.33 | 6.67 |
| ratio0 | datasheet | tyreus_luyben | 100 | 100 | 56 % [46, 65] | 5.12 | 16.78 |
| ratio0 | identified | tyreus_luyben | 100 | 100 | 61 % [51, 70] | 4.98 | 12.99 |
| ratio0 | relay | zn_closed_loop | 100 | 100 | 19 % [13, 28] | 6.16 | 16.08 |
| ratio0 | relay | zn_some_overshoot | 100 | 100 | 55 % [45, 64] | 5.57 | 11.80 |
| ratio0 | relay | zn_no_overshoot | 100 | 100 | 37 % [28, 47] | 7.21 | 19.25 |
| ratio0 | relay | tyreus_luyben | 100 | 100 | 66 % [56, 75] | 4.97 | 12.37 |
| ratio1 | datasheet | universal | 100 | 100 | 100 % [96, 100] | 2.82 | 6.32 |
| ratio1 | identified | universal | 100 | 100 | 100 % [96, 100] | 2.83 | 6.33 |
| ratio1 | true | universal | 100 | 100 | 100 % [96, 100] | 2.84 | 6.33 |
| ratio1 | datasheet | pole_placement_design | 100 | 100 | 97 % [92, 99] | 4.77 | 7.79 |
| ratio1 | identified | pole_placement_design | 100 | 100 | 98 % [93, 99] | 4.87 | 7.30 |
| ratio1 | datasheet | tyreus_luyben | 100 | 100 | 45 % [36, 55] | 7.02 | 18.34 |
| ratio1 | identified | tyreus_luyben | 100 | 100 | 46 % [37, 56] | 6.99 | 16.82 |
| ratio1 | relay | zn_closed_loop | 100 | 100 | 22 % [15, 31] | 8.22 | 20.68 |
| ratio1 | relay | zn_some_overshoot | 100 | 100 | 40 % [31, 50] | 6.68 | 15.07 |
| ratio1 | relay | zn_no_overshoot | 100 | 100 | 28 % [20, 37] | 9.33 | 23.77 |
| ratio1 | relay | tyreus_luyben | 100 | 100 | 53 % [43, 62] | 6.70 | 15.19 |
| ratio4 | datasheet | universal | 100 | 100 | 94 % [88, 97] | 3.59 | 9.39 |
| ratio4 | identified | universal | 100 | 100 | 94 % [88, 97] | 3.58 | 9.39 |
| ratio4 | true | universal | 100 | 100 | 94 % [88, 97] | 3.60 | 9.39 |
| ratio4 | datasheet | pole_placement_design | 100 | 100 | 93 % [86, 97] | 5.39 | 8.96 |
| ratio4 | identified | pole_placement_design | 100 | 100 | 91 % [84, 95] | 5.55 | 9.38 |
| ratio4 | datasheet | tyreus_luyben | 100 | 100 | 27 % [19, 36] | 11.86 | 27.10 |
| ratio4 | identified | tyreus_luyben | 100 | 100 | 25 % [18, 34] | 11.71 | 26.23 |
| ratio4 | relay | zn_closed_loop | 100 | 100 | 15 % [9, 23] | 13.14 | 32.78 |
| ratio4 | relay | zn_some_overshoot | 100 | 100 | 27 % [19, 36] | 10.26 | 22.85 |
| ratio4 | relay | zn_no_overshoot | 100 | 100 | 14 % [9, 22] | 13.47 | 49.57 |
| ratio4 | relay | tyreus_luyben | 100 | 100 | 26 % [18, 35] | 10.47 | 24.42 |
| gravity2 | datasheet | universal | 100 | 100 | 95 % [89, 98] | 4.10 | 7.73 |
| gravity2 | identified | universal | 100 | 100 | 95 % [89, 98] | 4.19 | 7.74 |
| gravity2 | true | universal | 100 | 100 | 95 % [89, 98] | 4.19 | 7.74 |
| gravity2 | datasheet | pole_placement_design | 100 | 100 | 0 % [0, 4] | 769.02 | 952.15 |
| gravity2 | identified | pole_placement_design | 100 | 100 | 0 % [0, 4] | 720.99 | 945.26 |
| gravity2 | datasheet | tyreus_luyben | 100 | 100 | 60 % [50, 69] | 6.16 | 10.20 |
| gravity2 | identified | tyreus_luyben | 100 | 100 | 61 % [51, 70] | 5.90 | 9.26 |
| gravity2 | relay | zn_closed_loop | 100 | 100 | 44 % [35, 54] | 7.38 | 11.86 |
| gravity2 | relay | zn_some_overshoot | 100 | 100 | 41 % [32, 51] | 7.87 | 13.07 |
| gravity2 | relay | zn_no_overshoot | 100 | 100 | 28 % [20, 37] | 10.54 | 21.16 |
| gravity2 | relay | tyreus_luyben | 100 | 100 | 73 % [64, 81] | 5.42 | 10.21 |

## Test accuracy (median / 90th percentile of |ln(estimate / truth)|)

| quantity | median | 90th pct |
|---|---|---|
| datasheet b | 0.175 | 0.677 |
| datasheet a | 0.182 | 0.696 |
| identified b | 0.000 | 0.000 |
| identified a | 0.000 | 0.000 |
| relay Ku | 0.168 | 1.200 |
| relay Tu | 0.097 | 0.590 |

Relay tests that produced a usable oscillation: 100 % of 400 cases. Median pulse-test duration 1.5 s.

Not covered: real motors, friction, backlash, actuator saturation during the test, proprietary autotuners; zoo assumptions (`tuning/zoo.py`) apply.
