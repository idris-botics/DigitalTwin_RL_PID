# Experiment B10: the knocker on gravity-loaded arms (simulation only, pre-validation)

100 held-out synthetic motors (zoo seeds 12000-12099) x holding-torque margins 2 and 4; stick-slip friction, backlash, delay, noise.

## Primary (pre-specified): share meeting the spec, law with knocker minus law, motors as the unit

| cases | motors | difference [95 % CI] | sign-flip p | Holm p |
|---|---|---|---|---|
| friction present | 100 | +7.0 pp [+5.0, +9.1] | 5e-05 | 0.0001 |
| no friction | 100 | -0.5 pp [-1.5, +0.0] | 1 | 1 |

Guard (pre-specified): rise in the share still moving at the end with no friction: +7.0 pp [+3.0, +11.5] (limit 15 pp, point estimate)

Pre-set rule gives: {'offer_on_gravity_loads': True}

## Per case (descriptive)

| arm | sliding friction | method | cases | meets spec [Wilson 95 %] | still moving at the end | median final error deg |
|---|---|---|---|---|---|---|
| margin 2 | 0.02 | law | 100 | 97 % [92, 99] | 1 % | 0.038 |
| margin 2 | 0.02 | law_knock | 100 | 97 % [92, 99] | 4 % | 0.071 |
| margin 2 | 0.05 | law | 100 | 95 % [89, 98] | 3 % | 0.073 |
| margin 2 | 0.05 | law_knock | 100 | 97 % [92, 99] | 0 % | 0.080 |
| margin 2 | 0.1 | law | 100 | 80 % [71, 87] | 1 % | 0.086 |
| margin 2 | 0.1 | law_knock | 100 | 87 % [79, 92] | 0 % | 0.118 |
| margin 2 | 0.2 | law | 100 | 84 % [76, 90] | 7 % | 0.080 |
| margin 2 | 0.2 | law_knock | 100 | 86 % [78, 91] | 5 % | 0.093 |
| margin 2 | 0 | law | 100 | 96 % [90, 98] | 5 % | 0.049 |
| margin 2 | 0 | law_knock | 100 | 96 % [90, 98] | 10 % | 0.068 |
| margin 4 | 0.02 | law | 100 | 96 % [90, 98] | 3 % | 0.054 |
| margin 4 | 0.02 | law_knock | 100 | 99 % [95, 100] | 9 % | 0.103 |
| margin 4 | 0.05 | law | 100 | 87 % [79, 92] | 8 % | 0.077 |
| margin 4 | 0.05 | law_knock | 100 | 97 % [92, 99] | 8 % | 0.131 |
| margin 4 | 0.1 | law | 100 | 73 % [64, 81] | 21 % | 0.151 |
| margin 4 | 0.1 | law_knock | 100 | 91 % [84, 95] | 1 % | 0.117 |
| margin 4 | 0.2 | law | 100 | 68 % [58, 76] | 3 % | 0.174 |
| margin 4 | 0.2 | law_knock | 100 | 82 % [73, 88] | 7 % | 0.185 |
| margin 4 | 0 | law | 100 | 99 % [95, 100] | 3 % | 0.044 |
| margin 4 | 0 | law_knock | 100 | 98 % [93, 99] | 12 % | 0.075 |

Not covered: other arm lengths and target angles, velocity-dependent friction, a real driver and encoder, real hardware.
