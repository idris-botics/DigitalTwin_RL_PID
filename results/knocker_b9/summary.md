# Experiment B9: where does the knocker break? (simulation only, pre-validation; descriptive)

50 held-out synthetic motors (zoo seeds 11000-11049) x inertia ratios 0/1/4; B8 settings unchanged.

| condition | sliding friction | method | cases | meets spec [Wilson 95 %] | still moving at the end | median final error deg |
|---|---|---|---|---|---|---|
| base | 0.05 | none | 150 | 69 % [62, 76] | 0 % | 0.196 |
| base | 0.05 | knock | 150 | 89 % [83, 93] | 8 % | 0.130 |
| base | 0.05 | v2_true | 150 | 75 % [68, 82] | 6 % | 0.151 |
| base | 0.1 | none | 150 | 47 % [40, 55] | 0 % | 0.492 |
| base | 0.1 | knock | 150 | 85 % [79, 90] | 7 % | 0.192 |
| base | 0.1 | v2_true | 150 | 62 % [54, 69] | 15 % | 0.249 |
| base | 0.2 | none | 150 | 22 % [16, 29] | 0 % | 1.144 |
| base | 0.2 | knock | 150 | 75 % [68, 82] | 7 % | 0.208 |
| base | 0.2 | v2_true | 150 | 59 % [51, 66] | 16 % | 0.308 |
| breakaway 1.0 | 0.05 | none | 150 | 71 % [63, 77] | 0 % | 0.194 |
| breakaway 1.0 | 0.05 | knock | 150 | 91 % [85, 94] | 7 % | 0.130 |
| breakaway 1.0 | 0.05 | v2_true | 150 | 77 % [69, 83] | 5 % | 0.122 |
| breakaway 1.0 | 0.1 | none | 150 | 49 % [41, 57] | 0 % | 0.479 |
| breakaway 1.0 | 0.1 | knock | 150 | 85 % [79, 90] | 7 % | 0.193 |
| breakaway 1.0 | 0.1 | v2_true | 150 | 65 % [57, 72] | 15 % | 0.229 |
| breakaway 1.0 | 0.2 | none | 150 | 23 % [17, 31] | 0 % | 1.015 |
| breakaway 1.0 | 0.2 | knock | 150 | 77 % [70, 83] | 4 % | 0.208 |
| breakaway 1.0 | 0.2 | v2_true | 150 | 58 % [50, 66] | 12 % | 0.274 |
| breakaway 3.0 | 0.05 | none | 150 | 65 % [57, 72] | 0 % | 0.225 |
| breakaway 3.0 | 0.05 | knock | 150 | 85 % [79, 90] | 8 % | 0.129 |
| breakaway 3.0 | 0.05 | v2_true | 150 | 68 % [60, 75] | 9 % | 0.174 |
| breakaway 3.0 | 0.1 | none | 150 | 45 % [37, 53] | 0 % | 0.583 |
| breakaway 3.0 | 0.1 | knock | 150 | 85 % [78, 90] | 9 % | 0.191 |
| breakaway 3.0 | 0.1 | v2_true | 150 | 55 % [47, 63] | 19 % | 0.315 |
| breakaway 3.0 | 0.2 | none | 150 | 19 % [14, 26] | 0 % | 1.188 |
| breakaway 3.0 | 0.2 | knock | 150 | 33 % [26, 41] | 1 % | 0.763 |
| breakaway 3.0 | 0.2 | v2_true | 150 | 45 % [38, 53] | 18 % | 0.495 |
| noise 3 counts | 0.05 | none | 150 | 75 % [67, 81] | 1 % | 0.143 |
| noise 3 counts | 0.05 | knock | 150 | 90 % [84, 94] | 9 % | 0.130 |
| noise 3 counts | 0.05 | v2_true | 150 | 75 % [68, 82] | 7 % | 0.134 |
| noise 3 counts | 0.1 | none | 150 | 61 % [53, 68] | 0 % | 0.328 |
| noise 3 counts | 0.1 | knock | 150 | 85 % [79, 90] | 7 % | 0.172 |
| noise 3 counts | 0.1 | v2_true | 150 | 61 % [53, 69] | 15 % | 0.245 |
| noise 3 counts | 0.2 | none | 150 | 27 % [21, 35] | 1 % | 0.879 |
| noise 3 counts | 0.2 | knock | 150 | 76 % [69, 82] | 5 % | 0.229 |
| noise 3 counts | 0.2 | v2_true | 150 | 54 % [46, 62] | 20 % | 0.293 |

Not covered: gravity loads, velocity-dependent friction, a real driver and encoder, real hardware.
