# Experiment B8: impulsive knocker vs declared-friction remedies (simulation only, pre-validation)

100 held-out synthetic motors (zoo seeds 10000-10099) x inertia ratios 0/1/4; stick-slip friction (breakaway 1.5 x sliding), backlash, delay, noise.

## Primary (pre-specified): share meeting the spec, motors as the unit

| comparison | motors | difference [95 % CI] | sign-flip p | Holm p |
|---|---|---|---|---|
| knock - none, friction present | 100 | +37.3 pp [+32.9, +41.7] | 5e-05 | 0.00015 |
| knock - v2_true (friction known exactly), friction present | 100 | +20.8 pp [+15.5, +26.4] | 5e-05 | 0.00015 |
| knock - none, no friction | 100 | +0.3 pp [+0.0, +1.0] | 1 | 1 |

Guard (pre-specified): rise in the share still moving at the end with no friction: +9.3 pp [+5.0, +14.3] (limit 15 pp, point estimate)

Pre-set rules give: {'recommend_for_unknown_friction': True, 'beats_exactly_known_friction': True}

## Per friction level (descriptive)

| sliding friction | method | cases | meets spec [Wilson 95 %] | still moving at the end | median final error deg |
|---|---|---|---|---|---|
| 0.02 | none | 300 | 82 % [77, 86] | 0 % | 0.079 |
| 0.02 | knock | 300 | 94 % [91, 96] | 3 % | 0.069 |
| 0.02 | v2_true | 300 | 83 % [78, 87] | 1 % | 0.074 |
| 0.02 | v2_half | 300 | 82 % [77, 86] | 1 % | 0.074 |
| 0.02 | comp_half | 300 | 92 % [88, 95] | 1 % | 0.068 |
| 0.05 | none | 300 | 64 % [58, 69] | 0 % | 0.260 |
| 0.05 | knock | 300 | 90 % [86, 93] | 7 % | 0.129 |
| 0.05 | v2_true | 300 | 72 % [67, 77] | 10 % | 0.146 |
| 0.05 | v2_half | 300 | 69 % [64, 74] | 6 % | 0.165 |
| 0.05 | comp_half | 300 | 79 % [74, 84] | 0 % | 0.171 |
| 0.1 | none | 300 | 36 % [31, 42] | 0 % | 0.732 |
| 0.1 | knock | 300 | 83 % [78, 87] | 12 % | 0.207 |
| 0.1 | v2_true | 300 | 56 % [50, 62] | 17 % | 0.217 |
| 0.1 | v2_half | 300 | 46 % [40, 51] | 16 % | 0.327 |
| 0.1 | comp_half | 300 | 61 % [56, 67] | 0 % | 0.351 |
| 0.2 | none | 300 | 14 % [10, 18] | 0 % | 1.606 |
| 0.2 | knock | 300 | 79 % [74, 83] | 3 % | 0.204 |
| 0.2 | v2_true | 300 | 51 % [45, 57] | 30 % | 0.368 |
| 0.2 | v2_half | 300 | 41 % [35, 46] | 26 % | 0.480 |
| 0.2 | comp_half | 300 | 33 % [28, 39] | 0 % | 0.758 |
| 0 | none | 300 | 93 % [89, 95] | 5 % | 0.002 |
| 0 | knock | 300 | 93 % [90, 95] | 14 % | 0.002 |

Not covered: gravity loads, velocity-dependent friction, other breakaway ratios, a real driver and encoder, interaction with the gear play of a motor-side encoder, real hardware.
