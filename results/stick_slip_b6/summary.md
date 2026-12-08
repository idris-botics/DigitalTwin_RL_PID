# Experiment B6: friction with stick-slip (simulation only, pre-validation)

100 held-out synthetic motors (zoo seeds 8000-8099); breakaway = 1.5 x sliding friction.

## Primary (pre-specified): share meeting the spec over sliding friction 5/10/20 % x declared/true 0.5/1/2, free-inertia loads (motors as the unit)

| comparison | motors | difference [95 % CI] | sign-flip p | Holm p |
|---|---|---|---|---|
| comp_half - none | 100 | +27.6 pp [+24.8, +30.4] | 5e-05 | 0.00015 |
| integral - none | 100 | +19.0 pp [+12.7, +25.4] | 5e-05 | 0.00015 |
| comp_full - comp_half | 100 | +13.8 pp [+11.9, +15.8] | 5e-05 | 0.00015 |

## Secondary (pre-specified): friction declared but absent, remedy minus none

| declared | remedy | difference [95 % CI] |
|---|---|---|
| 0.05 | integral | -29.3 pp [-37.3, -22.0] |
| 0.05 | comp_half | -7.7 pp [-11.7, -4.0] |
| 0.05 | comp_full | -21.0 pp [-28.7, -14.3] |
| 0.1 | integral | -29.3 pp [-37.3, -22.0] |
| 0.1 | comp_half | -21.0 pp [-28.7, -14.3] |
| 0.1 | comp_full | -38.0 pp [-46.3, -30.0] |
| 0.2 | integral | -29.3 pp [-37.3, -22.0] |
| 0.2 | comp_half | -38.0 pp [-46.3, -30.0] |
| 0.2 | comp_full | -54.3 pp [-63.0, -46.0] |

Pre-set rules give: {'restore_integral_branch': True, 'offer_compensation': True, 'compensation_fraction': 0.5}

## Per case (descriptive)

| sliding friction | declared | method | cases | meets spec [Wilson 95 %] | still moving at the end | median final error deg | 90th pct chatter (of V_max) |
|---|---|---|---|---|---|---|---|
| 0.05 | 0.025 | none | 300 | 54 % [49, 60] | 0 % | 0.267 | 0.0609 |
| 0.05 | 0.025 | integral | 300 | 66 % [60, 71] | 9 % | 0.123 | 0.0604 |
| 0.05 | 0.025 | comp_half | 300 | 65 % [59, 70] | 0 % | 0.208 | 0.0630 |
| 0.05 | 0.025 | comp_full | 300 | 73 % [68, 78] | 0 % | 0.161 | 0.0681 |
| 0.05 | 0.05 | none | 300 | 54 % [49, 60] | 0 % | 0.267 | 0.0609 |
| 0.05 | 0.05 | integral | 300 | 66 % [60, 71] | 9 % | 0.123 | 0.0604 |
| 0.05 | 0.05 | comp_half | 300 | 73 % [68, 78] | 0 % | 0.161 | 0.0681 |
| 0.05 | 0.05 | comp_full | 300 | 95 % [92, 97] | 0 % | 0.122 | 0.0783 |
| 0.05 | 0.1 | none | 300 | 54 % [49, 60] | 0 % | 0.267 | 0.0609 |
| 0.05 | 0.1 | integral | 300 | 66 % [60, 71] | 9 % | 0.123 | 0.0604 |
| 0.05 | 0.1 | comp_half | 300 | 95 % [92, 97] | 0 % | 0.122 | 0.0783 |
| 0.05 | 0.1 | comp_full | 300 | 94 % [91, 96] | 3 % | 0.081 | 0.0917 |
| 0.1 | 0.05 | none | 300 | 42 % [36, 47] | 0 % | 0.791 | 0.0581 |
| 0.1 | 0.05 | integral | 300 | 55 % [49, 61] | 15 % | 0.184 | 0.0575 |
| 0.1 | 0.05 | comp_half | 300 | 47 % [41, 53] | 0 % | 0.523 | 0.0640 |
| 0.1 | 0.05 | comp_full | 300 | 54 % [48, 60] | 0 % | 0.340 | 0.0729 |
| 0.1 | 0.1 | none | 300 | 42 % [36, 47] | 0 % | 0.791 | 0.0581 |
| 0.1 | 0.1 | integral | 300 | 55 % [49, 61] | 15 % | 0.184 | 0.0575 |
| 0.1 | 0.1 | comp_half | 300 | 54 % [48, 60] | 0 % | 0.340 | 0.0729 |
| 0.1 | 0.1 | comp_full | 300 | 96 % [93, 97] | 0 % | 0.206 | 0.0920 |
| 0.1 | 0.2 | none | 300 | 42 % [36, 47] | 0 % | 0.791 | 0.0581 |
| 0.1 | 0.2 | integral | 300 | 55 % [49, 61] | 15 % | 0.184 | 0.0575 |
| 0.1 | 0.2 | comp_half | 300 | 96 % [93, 97] | 0 % | 0.206 | 0.0920 |
| 0.1 | 0.2 | comp_full | 300 | 92 % [89, 95] | 6 % | 0.107 | 0.1341 |
| 0.2 | 0.1 | none | 300 | 19 % [15, 24] | 0 % | 1.809 | 0.0587 |
| 0.2 | 0.1 | integral | 300 | 52 % [46, 57] | 24 % | 0.345 | 0.0595 |
| 0.2 | 0.1 | comp_half | 300 | 29 % [24, 35] | 0 % | 1.365 | 0.0596 |
| 0.2 | 0.1 | comp_full | 300 | 42 % [36, 47] | 0 % | 0.935 | 0.0608 |
| 0.2 | 0.2 | none | 300 | 19 % [15, 24] | 0 % | 1.809 | 0.0587 |
| 0.2 | 0.2 | integral | 300 | 52 % [46, 57] | 24 % | 0.345 | 0.0595 |
| 0.2 | 0.2 | comp_half | 300 | 42 % [36, 47] | 0 % | 0.935 | 0.0608 |
| 0.2 | 0.2 | comp_full | 300 | 93 % [90, 96] | 0 % | 0.317 | 0.1162 |
| 0.2 | 0.4 | none | 300 | 19 % [15, 24] | 0 % | 1.809 | 0.0587 |
| 0.2 | 0.4 | integral | 300 | 52 % [46, 57] | 24 % | 0.345 | 0.0595 |
| 0.2 | 0.4 | comp_half | 300 | 93 % [90, 96] | 0 % | 0.317 | 0.1162 |
| 0.2 | 0.4 | comp_full | 300 | 79 % [74, 83] | 21 % | 0.143 | 0.1937 |
| 0 | 0.05 | none | 300 | 94 % [91, 96] | 4 % | 0.002 | 0.0617 |
| 0 | 0.05 | integral | 300 | 65 % [59, 70] | 4 % | 0.068 | 0.0602 |
| 0 | 0.05 | comp_half | 300 | 87 % [82, 90] | 23 % | 0.003 | 0.0677 |
| 0 | 0.05 | comp_full | 300 | 73 % [68, 78] | 40 % | 0.015 | 0.0727 |
| 0 | 0.1 | none | 300 | 94 % [91, 96] | 4 % | 0.002 | 0.0617 |
| 0 | 0.1 | integral | 300 | 65 % [59, 70] | 4 % | 0.068 | 0.0602 |
| 0 | 0.1 | comp_half | 300 | 73 % [68, 78] | 40 % | 0.015 | 0.0727 |
| 0 | 0.1 | comp_full | 300 | 56 % [51, 62] | 58 % | 0.370 | 0.0764 |
| 0 | 0.2 | none | 300 | 94 % [91, 96] | 4 % | 0.002 | 0.0617 |
| 0 | 0.2 | integral | 300 | 65 % [59, 70] | 4 % | 0.068 | 0.0602 |
| 0 | 0.2 | comp_half | 300 | 56 % [51, 62] | 58 % | 0.370 | 0.0764 |
| 0 | 0.2 | comp_full | 300 | 40 % [35, 46] | 67 % | 0.624 | 0.0825 |

## B3 again with stick-slip friction at 5 % (descriptive)

| condition | loads | method | cases | meets spec [Wilson 95 %] | still moving at the end | median final error deg |
|---|---|---|---|---|---|---|
| friction | all loads | universal | 400 | 58 % [54, 63] | 0 % | 0.245 |
| friction | all loads | universal_declared | 400 | 73 % [68, 77] | 5 % | 0.108 |
| friction | all loads | pole_placement_design | 400 | 0 % [0, 1] | 0 % | 9.535 |
| friction | all loads | tyreus_luyben | 400 | 54 % [49, 59] | 4 % | 0.023 |
| friction | free-inertia | universal | 300 | 47 % [41, 53] | 0 % | 0.501 |
| friction | free-inertia | universal_declared | 300 | 66 % [61, 71] | 7 % | 0.117 |
| friction | free-inertia | pole_placement_design | 300 | 0 % [0, 1] | 0 % | 5.873 |
| friction | free-inertia | tyreus_luyben | 300 | 48 % [43, 54] | 4 % | 0.027 |
| friction | gravity arm | universal | 100 | 93 % [86, 97] | 0 % | 0.078 |
| friction | gravity arm | universal_declared | 100 | 93 % [86, 97] | 0 % | 0.078 |
| friction | gravity arm | pole_placement_design | 100 | 0 % [0, 4] | 0 % | 51.312 |
| friction | gravity arm | tyreus_luyben | 100 | 70 % [60, 78] | 3 % | 0.014 |
| all | all loads | universal | 400 | 64 % [59, 68] | 0 % | 0.189 |
| all | all loads | universal_declared | 400 | 72 % [68, 76] | 7 % | 0.113 |
| all | all loads | pole_placement_design | 400 | 0 % [0, 1] | 0 % | 9.588 |
| all | all loads | tyreus_luyben | 400 | 15 % [12, 19] | 69 % | 0.433 |
| all | free-inertia | universal | 300 | 54 % [49, 60] | 0 % | 0.267 |
| all | free-inertia | universal_declared | 300 | 66 % [60, 71] | 9 % | 0.123 |
| all | free-inertia | pole_placement_design | 300 | 0 % [0, 1] | 1 % | 5.873 |
| all | free-inertia | tyreus_luyben | 300 | 9 % [7, 13] | 73 % | 0.477 |
| all | gravity arm | universal | 100 | 92 % [85, 96] | 2 % | 0.097 |
| all | gravity arm | universal_declared | 100 | 92 % [85, 96] | 2 % | 0.097 |
| all | gravity arm | pole_placement_design | 100 | 0 % [0, 4] | 0 % | 51.311 |
| all | gravity arm | tyreus_luyben | 100 | 31 % [23, 41] | 55 % | 0.270 |

Not covered: velocity-dependent (Stribeck) friction, position-dependent friction, compensation on gravity loads, real hardware.
