# Experiment B7: conditional integral action for declared friction (simulation only, pre-validation)

100 held-out synthetic motors (zoo seeds 9000-9099) x inertia ratios 0/1/4; stick-slip friction, backlash, delay and noise.

## Primary (pre-specified): conditional minus always, share meeting the spec

| cases | motors | difference [95 % CI] | sign-flip p | Holm p |
|---|---|---|---|---|
| friction present | 100 | -0.2 pp [-1.9, +1.6] | 0.829 | 0.829 |
| friction declared but absent | 100 | +3.5 pp [+2.1, +5.1] | 5e-05 | 0.0001 |

Pre-set rule (adopt the conditional branch): **True**

## Per case (descriptive)

| sliding friction | declared | method | cases | with integral action | meets spec [Wilson 95 %] | still moving at the end |
|---|---|---|---|---|---|---|
| 0.02 | 0.01 | none | 300 | 0 % | 79 % [74, 83] | 0 % |
| 0.02 | 0.01 | always | 300 | 100 % | 74 % [68, 78] | 1 % |
| 0.02 | 0.01 | conditional | 300 | 5 % | 81 % [77, 85] | 0 % |
| 0.02 | 0.02 | none | 300 | 0 % | 79 % [74, 83] | 0 % |
| 0.02 | 0.02 | always | 300 | 100 % | 74 % [68, 78] | 1 % |
| 0.02 | 0.02 | conditional | 300 | 18 % | 85 % [81, 89] | 0 % |
| 0.02 | 0.04 | none | 300 | 0 % | 79 % [74, 83] | 0 % |
| 0.02 | 0.04 | always | 300 | 100 % | 74 % [68, 78] | 1 % |
| 0.02 | 0.04 | conditional | 300 | 35 % | 77 % [72, 81] | 1 % |
| 0.05 | 0.025 | none | 300 | 0 % | 60 % [55, 66] | 0 % |
| 0.05 | 0.025 | always | 300 | 100 % | 74 % [69, 79] | 5 % |
| 0.05 | 0.025 | conditional | 300 | 23 % | 69 % [64, 74] | 4 % |
| 0.05 | 0.05 | none | 300 | 0 % | 60 % [55, 66] | 0 % |
| 0.05 | 0.05 | always | 300 | 100 % | 74 % [69, 79] | 5 % |
| 0.05 | 0.05 | conditional | 300 | 42 % | 77 % [72, 81] | 5 % |
| 0.05 | 0.1 | none | 300 | 0 % | 60 % [55, 66] | 0 % |
| 0.05 | 0.1 | always | 300 | 100 % | 74 % [69, 79] | 5 % |
| 0.05 | 0.1 | conditional | 300 | 60 % | 75 % [69, 79] | 5 % |
| 0.1 | 0.05 | none | 300 | 0 % | 36 % [31, 42] | 0 % |
| 0.1 | 0.05 | always | 300 | 100 % | 65 % [59, 70] | 11 % |
| 0.1 | 0.05 | conditional | 300 | 42 % | 54 % [48, 59] | 9 % |
| 0.1 | 0.1 | none | 300 | 0 % | 36 % [31, 42] | 0 % |
| 0.1 | 0.1 | always | 300 | 100 % | 65 % [59, 70] | 11 % |
| 0.1 | 0.1 | conditional | 300 | 60 % | 67 % [61, 72] | 11 % |
| 0.1 | 0.2 | none | 300 | 0 % | 36 % [31, 42] | 0 % |
| 0.1 | 0.2 | always | 300 | 100 % | 65 % [59, 70] | 11 % |
| 0.1 | 0.2 | conditional | 300 | 79 % | 65 % [60, 70] | 11 % |
| 0.2 | 0.1 | none | 300 | 0 % | 16 % [12, 21] | 0 % |
| 0.2 | 0.1 | always | 300 | 100 % | 56 % [50, 61] | 23 % |
| 0.2 | 0.1 | conditional | 300 | 60 % | 41 % [36, 47] | 21 % |
| 0.2 | 0.2 | none | 300 | 0 % | 16 % [12, 21] | 0 % |
| 0.2 | 0.2 | always | 300 | 100 % | 56 % [50, 61] | 23 % |
| 0.2 | 0.2 | conditional | 300 | 79 % | 56 % [50, 62] | 23 % |
| 0.2 | 0.4 | none | 300 | 0 % | 16 % [12, 21] | 0 % |
| 0.2 | 0.4 | always | 300 | 100 % | 56 % [50, 61] | 23 % |
| 0.2 | 0.4 | conditional | 300 | 97 % | 56 % [50, 61] | 23 % |
| 0 | 0.02 | none | 300 | 0 % | 92 % [88, 95] | 1 % |
| 0 | 0.02 | always | 300 | 100 % | 71 % [65, 76] | 3 % |
| 0 | 0.02 | conditional | 300 | 18 % | 83 % [78, 87] | 3 % |
| 0 | 0.05 | none | 300 | 0 % | 92 % [88, 95] | 1 % |
| 0 | 0.05 | always | 300 | 100 % | 71 % [65, 76] | 3 % |
| 0 | 0.05 | conditional | 300 | 42 % | 72 % [67, 77] | 3 % |
| 0 | 0.1 | none | 300 | 0 % | 92 % [88, 95] | 1 % |
| 0 | 0.1 | always | 300 | 100 % | 71 % [65, 76] | 3 % |
| 0 | 0.1 | conditional | 300 | 60 % | 71 % [65, 76] | 3 % |
| 0 | 0.2 | none | 300 | 0 % | 92 % [88, 95] | 1 % |
| 0 | 0.2 | always | 300 | 100 % | 71 % [65, 76] | 3 % |
| 0 | 0.2 | conditional | 300 | 79 % | 71 % [65, 76] | 3 % |

Not covered: gravity loads (both rules give them integral action), velocity-dependent friction, real hardware.
