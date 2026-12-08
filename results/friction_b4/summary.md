# Experiment B4: integral action for declared friction (simulation only, pre-validation)

> **WITHDRAWN (2026-12-08):** this whole experiment is INVALID. The friction model used here is zero at rest, so the joint creeps onto its target. See `paper/decision_log.md` and `results/stick_slip_b6/`.

300 free-inertia cases = 100 held-out synthetic motors (zoo seeds 6000-6099) x inertia ratios 0/1/4, at friction levels [0.0, 0.02, 0.05, 0.1, 0.2] of stall torque; full twin.

## Primary (pre-specified): share meeting the spec, never-integral minus always-integral for declared friction, pooled over friction 2/10/20 %; motors are the unit (sign-flip p)

| comparison | motors | cases x levels | difference [95 % CI] | p |
|---|---|---|---|---|
| undeclared - always | 100 | 900 | +15.7 pp [+11.8, +19.8] | 5e-05 |

## Per friction level (descriptive)

| friction | method | cases | meets spec [Wilson 95 %] | share with integral action | median overshoot % | median final error deg |
|---|---|---|---|---|---|---|
| 0 | undeclared | 300 | 94 % [90, 96] | 0 % | 0.00 | 0.002 |
| 0 | always | 300 | 94 % [90, 96] | 0 % | 0.00 | 0.002 |
| 0 | conditional | 300 | 94 % [90, 96] | 0 % | 0.00 | 0.002 |
| 0.02 | undeclared | 300 | 93 % [90, 96] | 0 % | 0.00 | 0.006 |
| 0.02 | always | 300 | 66 % [60, 71] | 100 % | 3.49 | 0.055 |
| 0.02 | conditional | 300 | 84 % [79, 88] | 22 % | 0.00 | 0.011 |
| 0.05 | undeclared | 300 | 84 % [79, 87] | 0 % | 0.00 | 0.016 |
| 0.05 | always | 300 | 65 % [60, 70] | 100 % | 3.10 | 0.088 |
| 0.05 | conditional | 300 | 72 % [66, 76] | 44 % | 0.00 | 0.028 |
| 0.1 | undeclared | 300 | 66 % [60, 71] | 0 % | 0.00 | 0.038 |
| 0.1 | always | 300 | 54 % [48, 60] | 100 % | 2.85 | 0.138 |
| 0.1 | conditional | 300 | 59 % [53, 64] | 60 % | 2.23 | 0.074 |
| 0.2 | undeclared | 300 | 55 % [49, 60] | 0 % | 0.00 | 0.133 |
| 0.2 | always | 300 | 47 % [41, 53] | 100 % | 2.41 | 0.234 |
| 0.2 | conditional | 300 | 47 % [42, 53] | 80 % | 2.41 | 0.140 |

Not covered: true stiction, gravity loads (unchanged by this rule), real hardware.
