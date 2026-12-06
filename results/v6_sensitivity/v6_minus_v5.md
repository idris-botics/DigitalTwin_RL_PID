# Paired difference between two validation-selected policies (PRE-VALIDATION, simulation only)

Return of the policy in `v6_sensitivity` minus the policy in `v6_ref_v5`, same test scenarios, feasible only. Holm over the 3 regimes.

| regime | n | median difference [95 % CI] | mean difference | p (Wilcoxon) | p Holm |
|---|---|---|---|---|---|
| static | 195 | +0.140 [+0.118, +0.183] | +0.318 | 6.76e-31 | 2.03e-30 |
| changes | 180 | -0.004 [-0.072, +0.050] | +0.441 | 0.0758 | 0.0758 |
| ood | 186 | +0.016 [-0.021, +0.099] | +0.742 | 7.37e-05 | 0.000147 |
