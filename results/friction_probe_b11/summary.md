# Experiment B11: breakaway probe (simulation only, pre-validation)

50 held-out synthetic motors (zoo seeds 13000-13049) x inertia ratios 0/1/4; stick-slip friction, 1 deg of play, 2 samples of delay; encoder noise 1 and 3 counts; both directions.

## Pre-specified criteria (true breakaway share between 5 % and 40 % of stall torque)

- cases: 2700; both directions broke away: 100.0 % (need >= 99)
- estimate / truth: median 1.015 (need 0.95-1.15), 90th percentile 1.105 (need <= 1.30)
- joint travel: 95th percentile 3.3 deg (need <= 10), maximum 9.8 deg (need <= 30)
- estimates returned where the true breakaway is above 45 %: 3 of 300 (need 0)
- **all met: False**

## Per condition (descriptive)

| noise (counts) | sliding friction | breakaway / sliding | true breakaway | cases | found in both directions | estimate / truth median [p10, p90] | max travel deg |
|---|---|---|---|---|---|---|---|
| 1 | 0.02 | 1 | 0.02 | 150 | 100 % | 1.32 [1.19, 1.61] | 2.6 |
| 1 | 0.02 | 1.5 | 0.03 | 150 | 100 % | 1.08 [1.04, 1.20] | 3.0 |
| 1 | 0.02 | 3 | 0.06 | 150 | 100 % | 1.02 [1.01, 1.05] | 4.7 |
| 1 | 0.05 | 1 | 0.05 | 150 | 100 % | 1.13 [1.08, 1.24] | 2.5 |
| 1 | 0.05 | 1.5 | 0.075 | 150 | 100 % | 1.02 [1.01, 1.05] | 3.4 |
| 1 | 0.05 | 3 | 0.15 | 150 | 100 % | 1.00 [1.00, 1.01] | 7.0 |
| 1 | 0.1 | 1 | 0.1 | 150 | 100 % | 1.06 [1.04, 1.12] | 2.7 |
| 1 | 0.1 | 1.5 | 0.15 | 150 | 100 % | 1.01 [1.00, 1.02] | 4.4 |
| 1 | 0.1 | 3 | 0.3 | 150 | 100 % | 1.00 [1.00, 1.00] | 9.8 |
| 1 | 0.2 | 1 | 0.2 | 150 | 100 % | 1.03 [1.02, 1.06] | 2.8 |
| 1 | 0.2 | 1.5 | 0.3 | 150 | 100 % | 1.00 [1.00, 1.01] | 5.9 |
| 1 | 0.2 | 3 | 0.6 | 150 | 0 % | none found | 0.6 |
| 3 | 0.02 | 1 | 0.02 | 150 | 100 % | 1.32 [1.20, 1.61] | 3.6 |
| 3 | 0.02 | 1.5 | 0.03 | 150 | 100 % | 1.08 [1.04, 1.20] | 4.0 |
| 3 | 0.02 | 3 | 0.06 | 150 | 100 % | 1.02 [1.01, 1.05] | 6.3 |
| 3 | 0.05 | 1 | 0.05 | 150 | 100 % | 1.13 [1.08, 1.24] | 3.3 |
| 3 | 0.05 | 1.5 | 0.075 | 150 | 100 % | 1.02 [1.01, 1.05] | 4.7 |
| 3 | 0.05 | 3 | 0.15 | 150 | 100 % | 1.01 [1.00, 1.01] | 8.4 |
| 3 | 0.1 | 1 | 0.1 | 150 | 100 % | 1.06 [1.04, 1.12] | 3.4 |
| 3 | 0.1 | 1.5 | 0.15 | 150 | 100 % | 1.01 [1.00, 1.02] | 5.4 |
| 3 | 0.1 | 3 | 0.3 | 150 | 100 % | 1.00 [1.00, 1.00] | 9.2 |
| 3 | 0.2 | 1 | 0.2 | 150 | 100 % | 1.03 [1.02, 1.06] | 3.7 |
| 3 | 0.2 | 1.5 | 0.3 | 150 | 100 % | 1.00 [1.00, 1.01] | 6.2 |
| 3 | 0.2 | 3 | 0.6 | 150 | 2 % | 0.42 [0.42, 0.42] | 1.8 |

Not covered: viscous or velocity-dependent friction, gravity loads, a real driver (dead band, PWM resolution), supply sag, temperature, real encoders (index glitches), real hardware.
