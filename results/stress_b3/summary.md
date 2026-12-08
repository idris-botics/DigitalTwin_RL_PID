# Experiment B3: stress test of the gains against unseen non-idealities (simulation only, pre-validation)

> **WITHDRAWN (2026-12-08):** the `friction` and `all` conditions and the third primary comparison are INVALID (the `ideal`, `backlash` and `latency` conditions stand). The friction model used here is zero at rest, so the joint creeps onto its target. See `paper/decision_log.md` and `results/stick_slip_b6/`.

400 cases = 100 held-out synthetic motors (zoo seeds 5000-5099) x load families ['ratio0', 'ratio1', 'ratio4', 'gravity2']; gains from the datasheet-derived LINEAR plant, judged in the full Python twin of the true motor. Friction 5% of stall torque, backlash 1 deg, +2 samples delay and 1 count rms noise.

## Primary (pre-specified): paired difference in the share of cases meeting the spec, exact McNemar, Holm over 3; interval by bootstrap over motors

| comparison | A minus B | cases | difference [95 % CI] | only A meets / only B meets | p | Holm p |
|---|---|---|---|---|---|---|
| all loads, all non-idealities | universal - tyreus_luyben | 400 | +68.0 pp [+61.8, +73.5] | 273 / 1 | 1.81e-80 | 5.44e-80 |
| free-inertia loads, all non-idealities | universal - pole_placement_design | 300 | +81.7 pp [+75.7, +87.3] | 245 / 0 | 3.54e-74 | 7.07e-74 |
| free-inertia loads, friction only: does declaring it help? | universal_declared - universal | 300 | -16.7 pp [-22.7, -11.0] | 6 / 56 | 2.97e-11 | 2.97e-11 |

## Meeting the spec per condition (descriptive)

| condition | loads | method | cases | meets spec [Wilson 95 %] | never settles | median overshoot % | median final error deg | median settling s |
|---|---|---|---|---|---|---|---|---|
| ideal | all loads | universal | 400 | 95 % [92, 97] | 0 % | 0.00 | 0.004 | 0.337 |
| ideal | all loads | universal_declared | 400 | 74 % [70, 78] | 0 % | 2.12 | 0.037 | 0.575 |
| ideal | all loads | pole_placement_design | 400 | 70 % [65, 74] | 25 % | 0.00 | 0.007 | 0.658 |
| ideal | all loads | tyreus_luyben | 400 | 52 % [47, 57] | 0 % | 4.12 | 0.002 | 0.350 |
| ideal | free-inertia | universal | 300 | 95 % [92, 97] | 0 % | 0.00 | 0.002 | 0.318 |
| ideal | free-inertia | universal_declared | 300 | 68 % [63, 73] | 0 % | 3.56 | 0.047 | 0.643 |
| ideal | free-inertia | pole_placement_design | 300 | 93 % [90, 96] | 0 % | 0.00 | 0.004 | 0.658 |
| ideal | free-inertia | tyreus_luyben | 300 | 49 % [43, 54] | 0 % | 5.03 | 0.002 | 0.307 |
| ideal | gravity arm | universal | 100 | 93 % [86, 97] | 0 % | 0.25 | 0.023 | 0.361 |
| ideal | gravity arm | universal_declared | 100 | 93 % [86, 97] | 0 % | 0.25 | 0.023 | 0.361 |
| ideal | gravity arm | pole_placement_design | 100 | 0 % [0, 4] | 100 % | 0.00 | 48.248 | nan |
| ideal | gravity arm | tyreus_luyben | 100 | 61 % [51, 70] | 1 % | 1.25 | 0.002 | 0.419 |
| friction | all loads | universal | 400 | 85 % [81, 88] | 1 % | 0.00 | 0.035 | 0.391 |
| friction | all loads | universal_declared | 400 | 73 % [68, 77] | 0 % | 1.90 | 0.093 | 0.631 |
| friction | all loads | pole_placement_design | 400 | 0 % [0, 2] | 78 % | 0.00 | 7.953 | 1.072 |
| friction | all loads | tyreus_luyben | 400 | 55 % [50, 60] | 0 % | 3.32 | 0.006 | 0.317 |
| friction | free-inertia | universal | 300 | 84 % [79, 88] | 1 % | 0.00 | 0.016 | 0.396 |
| friction | free-inertia | universal_declared | 300 | 67 % [62, 72] | 0 % | 3.06 | 0.091 | 0.740 |
| friction | free-inertia | pole_placement_design | 300 | 1 % [0, 2] | 71 % | 0.00 | 4.852 | 1.072 |
| friction | free-inertia | tyreus_luyben | 300 | 50 % [44, 56] | 0 % | 4.18 | 0.005 | 0.295 |
| friction | gravity arm | universal | 100 | 89 % [81, 94] | 0 % | 0.32 | 0.125 | 0.386 |
| friction | gravity arm | universal_declared | 100 | 89 % [81, 94] | 0 % | 0.32 | 0.125 | 0.386 |
| friction | gravity arm | pole_placement_design | 100 | 0 % [0, 4] | 100 % | 0.00 | 49.686 | nan |
| friction | gravity arm | tyreus_luyben | 100 | 71 % [61, 79] | 1 % | 0.70 | 0.010 | 0.415 |
| backlash | all loads | universal | 400 | 94 % [91, 96] | 0 % | 0.00 | 0.004 | 0.338 |
| backlash | all loads | universal_declared | 400 | 73 % [69, 77] | 0 % | 2.12 | 0.041 | 0.577 |
| backlash | all loads | pole_placement_design | 400 | 70 % [65, 74] | 25 % | 0.00 | 0.011 | 0.661 |
| backlash | all loads | tyreus_luyben | 400 | 33 % [28, 37] | 1 % | 4.16 | 0.529 | 0.393 |
| backlash | free-inertia | universal | 300 | 94 % [91, 96] | 0 % | 0.00 | 0.002 | 0.321 |
| backlash | free-inertia | universal_declared | 300 | 67 % [61, 72] | 0 % | 3.58 | 0.047 | 0.648 |
| backlash | free-inertia | pole_placement_design | 300 | 93 % [89, 95] | 0 % | 0.00 | 0.005 | 0.661 |
| backlash | free-inertia | tyreus_luyben | 300 | 34 % [29, 39] | 1 % | 4.95 | 0.526 | 0.340 |
| backlash | gravity arm | universal | 100 | 93 % [86, 97] | 0 % | 0.30 | 0.024 | 0.360 |
| backlash | gravity arm | universal_declared | 100 | 93 % [86, 97] | 0 % | 0.30 | 0.024 | 0.360 |
| backlash | gravity arm | pole_placement_design | 100 | 0 % [0, 4] | 100 % | 0.00 | 48.355 | nan |
| backlash | gravity arm | tyreus_luyben | 100 | 30 % [22, 40] | 1 % | 1.25 | 0.541 | 0.488 |
| latency | all loads | universal | 400 | 94 % [91, 96] | 1 % | 0.01 | 0.002 | 0.340 |
| latency | all loads | universal_declared | 400 | 74 % [70, 78] | 1 % | 2.14 | 0.029 | 0.575 |
| latency | all loads | pole_placement_design | 400 | 70 % [65, 74] | 25 % | 0.00 | 0.002 | 0.654 |
| latency | all loads | tyreus_luyben | 400 | 43 % [38, 48] | 2 % | 5.89 | 0.004 | 0.407 |
| latency | free-inertia | universal | 300 | 94 % [91, 96] | 1 % | 0.00 | 0.001 | 0.321 |
| latency | free-inertia | universal_declared | 300 | 68 % [63, 73] | 1 % | 3.49 | 0.040 | 0.641 |
| latency | free-inertia | pole_placement_design | 300 | 93 % [90, 96] | 0 % | 0.00 | 0.001 | 0.654 |
| latency | free-inertia | tyreus_luyben | 300 | 38 % [33, 44] | 2 % | 7.05 | 0.005 | 0.375 |
| latency | gravity arm | universal | 100 | 93 % [86, 97] | 0 % | 0.26 | 0.022 | 0.364 |
| latency | gravity arm | universal_declared | 100 | 93 % [86, 97] | 0 % | 0.26 | 0.022 | 0.364 |
| latency | gravity arm | pole_placement_design | 100 | 0 % [0, 4] | 100 % | 0.00 | 48.248 | nan |
| latency | gravity arm | tyreus_luyben | 100 | 58 % [48, 67] | 1 % | 2.36 | 0.003 | 0.448 |
| all | all loads | universal | 400 | 83 % [79, 87] | 2 % | 0.00 | 0.033 | 0.393 |
| all | all loads | universal_declared | 400 | 69 % [65, 74] | 1 % | 1.90 | 0.125 | 0.631 |
| all | all loads | pole_placement_design | 400 | 0 % [0, 2] | 78 % | 0.00 | 7.829 | 1.075 |
| all | all loads | tyreus_luyben | 400 | 15 % [12, 19] | 6 % | 5.05 | 0.395 | 0.465 |
| all | free-inertia | universal | 300 | 82 % [78, 86] | 2 % | 0.00 | 0.011 | 0.396 |
| all | free-inertia | universal_declared | 300 | 64 % [58, 69] | 1 % | 3.06 | 0.126 | 0.732 |
| all | free-inertia | pole_placement_design | 300 | 1 % [0, 2] | 71 % | 0.00 | 4.845 | 1.075 |
| all | free-inertia | tyreus_luyben | 300 | 8 % [5, 12] | 8 % | 6.35 | 0.456 | 0.454 |
| all | gravity arm | universal | 100 | 86 % [78, 91] | 0 % | 0.33 | 0.120 | 0.389 |
| all | gravity arm | universal_declared | 100 | 86 % [78, 91] | 0 % | 0.33 | 0.120 | 0.389 |
| all | gravity arm | pole_placement_design | 100 | 0 % [0, 4] | 100 % | 0.00 | 49.561 | nan |
| all | gravity arm | tyreus_luyben | 100 | 37 % [28, 47] | 1 % | 1.58 | 0.204 | 0.500 |

Not covered: true stiction, torque ripple, compliance, thermal effects, real hardware. The non-ideality sizes are assumptions, not measurements; zoo assumptions (`tuning/zoo.py`) apply.
