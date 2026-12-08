# Experiment B6: friction with stick-slip (simulation only, pre-validation)

100 held-out synthetic motors (zoo seeds 8000-8099); breakaway = 1 x sliding friction.

## Primary (pre-specified): share meeting the spec over sliding friction 5/10/20 % x declared/true 0.5/1/2, free-inertia loads (motors as the unit)

| comparison | motors | difference [95 % CI] | sign-flip p | Holm p |
|---|---|---|---|---|
| comp_half - none | 100 | +28.4 pp [+25.6, +31.3] | 5e-05 | 0.00015 |
| integral - none | 100 | +20.6 pp [+14.0, +27.3] | 5e-05 | 0.00015 |
| comp_full - comp_half | 100 | +13.4 pp [+11.4, +15.4] | 5e-05 | 0.00015 |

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
| 0.05 | 0.025 | none | 300 | 56 % [50, 61] | 0 % | 0.255 | 0.0612 |
| 0.05 | 0.025 | integral | 300 | 66 % [60, 71] | 10 % | 0.087 | 0.0598 |
| 0.05 | 0.025 | comp_half | 300 | 66 % [60, 71] | 0 % | 0.197 | 0.0650 |
| 0.05 | 0.025 | comp_full | 300 | 76 % [71, 80] | 0 % | 0.155 | 0.0656 |
| 0.05 | 0.05 | none | 300 | 56 % [50, 61] | 0 % | 0.255 | 0.0612 |
| 0.05 | 0.05 | integral | 300 | 66 % [60, 71] | 10 % | 0.087 | 0.0598 |
| 0.05 | 0.05 | comp_half | 300 | 76 % [71, 80] | 0 % | 0.155 | 0.0656 |
| 0.05 | 0.05 | comp_full | 300 | 95 % [92, 97] | 0 % | 0.115 | 0.0797 |
| 0.05 | 0.1 | none | 300 | 56 % [50, 61] | 0 % | 0.255 | 0.0612 |
| 0.05 | 0.1 | integral | 300 | 66 % [60, 71] | 10 % | 0.087 | 0.0598 |
| 0.05 | 0.1 | comp_half | 300 | 95 % [92, 97] | 0 % | 0.115 | 0.0797 |
| 0.05 | 0.1 | comp_full | 300 | 94 % [91, 96] | 2 % | 0.078 | 0.0932 |
| 0.1 | 0.05 | none | 300 | 42 % [37, 48] | 0 % | 0.734 | 0.0595 |
| 0.1 | 0.05 | integral | 300 | 56 % [51, 62] | 16 % | 0.137 | 0.0574 |
| 0.1 | 0.05 | comp_half | 300 | 48 % [43, 54] | 0 % | 0.493 | 0.0635 |
| 0.1 | 0.05 | comp_full | 300 | 57 % [51, 62] | 0 % | 0.329 | 0.0724 |
| 0.1 | 0.1 | none | 300 | 42 % [37, 48] | 0 % | 0.734 | 0.0595 |
| 0.1 | 0.1 | integral | 300 | 56 % [51, 62] | 16 % | 0.137 | 0.0574 |
| 0.1 | 0.1 | comp_half | 300 | 57 % [51, 62] | 0 % | 0.329 | 0.0724 |
| 0.1 | 0.1 | comp_full | 300 | 96 % [94, 98] | 0 % | 0.192 | 0.0907 |
| 0.1 | 0.2 | none | 300 | 42 % [37, 48] | 0 % | 0.734 | 0.0595 |
| 0.1 | 0.2 | integral | 300 | 56 % [51, 62] | 16 % | 0.137 | 0.0574 |
| 0.1 | 0.2 | comp_half | 300 | 96 % [94, 98] | 0 % | 0.192 | 0.0907 |
| 0.1 | 0.2 | comp_full | 300 | 92 % [89, 95] | 6 % | 0.102 | 0.1329 |
| 0.2 | 0.1 | none | 300 | 20 % [16, 25] | 0 % | 1.659 | 0.0608 |
| 0.2 | 0.1 | integral | 300 | 57 % [51, 62] | 25 % | 0.284 | 0.0613 |
| 0.2 | 0.1 | comp_half | 300 | 31 % [26, 36] | 0 % | 1.202 | 0.0606 |
| 0.2 | 0.1 | comp_full | 300 | 42 % [37, 48] | 0 % | 0.783 | 0.0618 |
| 0.2 | 0.2 | none | 300 | 20 % [16, 25] | 0 % | 1.659 | 0.0608 |
| 0.2 | 0.2 | integral | 300 | 57 % [51, 62] | 25 % | 0.284 | 0.0613 |
| 0.2 | 0.2 | comp_half | 300 | 42 % [37, 48] | 0 % | 0.783 | 0.0618 |
| 0.2 | 0.2 | comp_full | 300 | 97 % [94, 98] | 0 % | 0.274 | 0.1253 |
| 0.2 | 0.4 | none | 300 | 20 % [16, 25] | 0 % | 1.659 | 0.0608 |
| 0.2 | 0.4 | integral | 300 | 57 % [51, 62] | 25 % | 0.284 | 0.0613 |
| 0.2 | 0.4 | comp_half | 300 | 97 % [94, 98] | 0 % | 0.274 | 0.1253 |
| 0.2 | 0.4 | comp_full | 300 | 79 % [74, 83] | 21 % | 0.137 | 0.1995 |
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

Not covered: velocity-dependent (Stribeck) friction, position-dependent friction, compensation on gravity loads, real hardware.
