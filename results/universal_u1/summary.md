# Universal tuner U1 (simulation only, pre-validation)

400 cases = 100 held-out synthetic motors (zoo seeds 3000-3099) x load families ['ratio0', 'ratio1', 'ratio4', 'gravity2']; judged on the TRUE nonlinear twin; comparators: the analytic stage (`pole_placement_design`, no integral action) and `tyreus_luyben` (best published rule on the training motors). Fitted parameters: UniversalParams(settle_frac=0.05, zeta=1.1229888408662683, min_pm_deg=46.12786843847778, min_gm_db=10.030157789896581, ki_ratio=0.06520513142669582).

## Primary (pre-specified): comparator cost minus universal cost, `datasheet` information, paired per case (positive = the comparator costs more)

| loads | comparator | pairs | median difference [95 % CI] | mean | share of cases where the comparator costs more | p | Holm p (over 3) |
|---|---|---|---|---|---|---|---|
| free-inertia loads | pole_placement_design | 300 | +1.68 [+1.52, +1.87] | +1.50 | 92 % | 9.83e-32 | 1.97e-31 |
| free-inertia loads | tyreus_luyben | 300 | +4.50 [+3.20, +6.41] | +8.05 | 92 % | 1.06e-47 | 3.18e-47 |
| gravity arm | tyreus_luyben | 100 | +0.13 [-0.06, +1.31] | +1.33 | 54 % | 0.000414 | 0.000414 |

## Meeting the spec, cost and robustness (descriptive)

| information | family | method | cases | meets spec [Wilson 95 %] | median cost | 90th pct cost | robust share |
|---|---|---|---|---|---|---|---|
| datasheet | all | universal | 400 | 93 % [90, 95] | 3.80 | 8.14 | 92 % |
| datasheet | all | pole_placement_design | 400 | 70 % [65, 74] | 5.96 | 784.49 | 62 % |
| datasheet | all | tyreus_luyben | 400 | 47 % [42, 52] | 7.85 | 21.32 | 48 % |
| datasheet | ratio0 | universal | 100 | 93 % [86, 97] | 3.14 | 6.41 | 89 % |
| datasheet | ratio0 | pole_placement_design | 100 | 89 % [81, 94] | 4.75 | 9.74 | 82 % |
| datasheet | ratio0 | tyreus_luyben | 100 | 55 % [45, 64] | 5.84 | 18.44 | 56 % |
| datasheet | ratio1 | universal | 100 | 99 % [95, 100] | 3.21 | 6.72 | 96 % |
| datasheet | ratio1 | pole_placement_design | 100 | 98 % [93, 99] | 5.19 | 7.63 | 82 % |
| datasheet | ratio1 | tyreus_luyben | 100 | 47 % [38, 57] | 8.46 | 19.98 | 44 % |
| datasheet | ratio4 | universal | 100 | 88 % [80, 93] | 3.94 | 11.61 | 87 % |
| datasheet | ratio4 | pole_placement_design | 100 | 93 % [86, 97] | 5.86 | 9.05 | 82 % |
| datasheet | ratio4 | tyreus_luyben | 100 | 24 % [17, 33] | 12.58 | 29.82 | 27 % |
| datasheet | gravity2 | universal | 100 | 93 % [86, 97] | 4.58 | 8.09 | 93 % |
| datasheet | gravity2 | pole_placement_design | 100 | 0 % [0, 4] | 694.79 | 933.94 | 0 % |
| datasheet | gravity2 | tyreus_luyben | 100 | 61 % [51, 70] | 6.06 | 10.53 | 63 % |
| true | all | universal | 400 | 96 % [94, 98] | 3.70 | 7.81 | - |
| true | all | pole_placement_design | 400 | 72 % [68, 77] | 5.76 | 807.95 | - |
| true | all | tyreus_luyben | 400 | 45 % [40, 50] | 7.73 | 19.47 | - |
| true | ratio0 | universal | 100 | 100 % [96, 100] | 2.65 | 5.37 | - |
| true | ratio0 | pole_placement_design | 100 | 99 % [95, 100] | 4.68 | 6.60 | - |
| true | ratio0 | tyreus_luyben | 100 | 54 % [44, 63] | 5.58 | 14.73 | - |
| true | ratio1 | universal | 100 | 100 % [96, 100] | 3.09 | 6.40 | - |
| true | ratio1 | pole_placement_design | 100 | 98 % [93, 99] | 5.06 | 7.66 | - |
| true | ratio1 | tyreus_luyben | 100 | 45 % [36, 55] | 8.70 | 18.76 | - |
| true | ratio4 | universal | 100 | 89 % [81, 94] | 3.98 | 10.66 | - |
| true | ratio4 | pole_placement_design | 100 | 93 % [86, 97] | 5.79 | 9.22 | - |
| true | ratio4 | tyreus_luyben | 100 | 24 % [17, 33] | 13.40 | 28.97 | - |
| true | gravity2 | universal | 100 | 95 % [89, 98] | 4.66 | 7.99 | - |
| true | gravity2 | pole_placement_design | 100 | 0 % [0, 4] | 682.04 | 927.76 | - |
| true | gravity2 | tyreus_luyben | 100 | 58 % [48, 67] | 6.06 | 10.49 | - |

Fit provenance: {"train_seeds": [1000, 1023], "cases": 96, "objective_fitted": 3.48357781945723, "n_evals": 90, "date": "2026-12-06"}

Not covered: real motors, backlash, nonlinear friction, proprietary tools; zoo assumptions (`tuning/zoo.py`) apply.
