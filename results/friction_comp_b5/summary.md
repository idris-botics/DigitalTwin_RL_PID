# Experiment B5: half-strength friction compensation (simulation only, pre-validation)

> **WITHDRAWN (2026-12-08):** this whole experiment is INVALID. The friction model used here is zero at rest, so the joint creeps onto its target. See `paper/decision_log.md` and `results/stick_slip_b6/`.

300 free-inertia cases = 100 held-out synthetic motors (zoo seeds 7000-7099) x inertia ratios 0/1/4; full twin with backlash, delay and noise.

## Primary (pre-specified): compensated minus none, share meeting the spec over true friction 5/10/20 % x declared/true 0.5/1/2 (motors as the unit)

| motors | case-level pairs | difference [95 % CI] | sign-flip p |
|---|---|---|---|
| 100 | 2700 | +14.2 pp [+10.6, +18.1] | 5e-05 |

## Per case (descriptive; the last row pair is the guard: friction declared but none present)

| true friction | declared | method | cases | meets spec [Wilson 95 %] | 90th pct overshoot % | 90th pct chatter (of V_max) |
|---|---|---|---|---|---|---|
| 0.05 | 0.025 | none | 300 | 86 % [81, 89] | 0.47 | 0.0501 |
| 0.05 | 0.025 | compensated | 300 | 92 % [88, 94] | 0.63 | 0.0551 |
| 0.05 | 0.05 | none | 300 | 86 % [81, 89] | 0.47 | 0.0501 |
| 0.05 | 0.05 | compensated | 300 | 93 % [90, 95] | 0.79 | 0.0577 |
| 0.05 | 0.1 | none | 300 | 86 % [81, 89] | 0.47 | 0.0501 |
| 0.05 | 0.1 | compensated | 300 | 94 % [90, 96] | 0.95 | 0.0623 |
| 0.1 | 0.05 | none | 300 | 76 % [71, 80] | 0.04 | 0.0512 |
| 0.1 | 0.05 | compensated | 300 | 83 % [79, 87] | 0.11 | 0.0583 |
| 0.1 | 0.1 | none | 300 | 76 % [71, 80] | 0.04 | 0.0512 |
| 0.1 | 0.1 | compensated | 300 | 92 % [88, 94] | 0.13 | 0.0635 |
| 0.1 | 0.2 | none | 300 | 76 % [71, 80] | 0.04 | 0.0512 |
| 0.1 | 0.2 | compensated | 300 | 95 % [92, 97] | 0.53 | 0.0728 |
| 0.2 | 0.1 | none | 300 | 62 % [56, 67] | 0.01 | 0.0508 |
| 0.2 | 0.1 | compensated | 300 | 74 % [68, 78] | 0.07 | 0.0609 |
| 0.2 | 0.2 | none | 300 | 62 % [56, 67] | 0.01 | 0.0508 |
| 0.2 | 0.2 | compensated | 300 | 83 % [78, 87] | 0.08 | 0.0736 |
| 0.2 | 0.4 | none | 300 | 62 % [56, 67] | 0.01 | 0.0508 |
| 0.2 | 0.4 | compensated | 300 | 95 % [92, 97] | 0.12 | 0.1026 |
| 0 | 0.05 | none | 300 | 93 % [90, 96] | 1.62 | 0.0517 |
| 0 | 0.05 | compensated | 300 | 90 % [86, 93] | 1.76 | 0.0566 |

Not covered: true stiction, velocity-dependent (Stribeck) friction, gravity loads, real hardware. The smooth friction model makes compensation easier than it will be on a real joint.
