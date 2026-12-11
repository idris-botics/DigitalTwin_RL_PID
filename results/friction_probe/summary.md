# Experiment B11b: breakaway probe (amended) (simulation only, pre-validation)

50 held-out synthetic motors (zoo seeds 14000-14049) x inertia ratios 0/1/4; stick-slip friction, 1 deg of play, 2 samples of delay; encoder noise 1 and 3 counts; both directions.

## Pre-specified criteria (true breakaway share between 5 % and 40 % of stall torque)

- cases: 2700; both directions broke away: 100.0 % (need >= 99)
- estimate / truth: median 1.018 (need 0.95-1.15), 90th percentile 1.126 (need <= 1.30)
- joint travel: 95th percentile 3.0 deg (need <= 10), maximum 10.4 deg (need <= 30)
- estimates returned where the true breakaway is above 45 %: 0 of 300 (need 0)
- **all met: True**

## Per condition (descriptive)

| noise (counts) | sliding friction | breakaway / sliding | true breakaway | cases | found in both directions | estimate / truth median [p10, p90] | max travel deg |
|---|---|---|---|---|---|---|---|
| 1 | 0.02 | 1 | 0.02 | 150 | 100 % | 1.41 [1.21, 1.75] | 2.4 |
| 1 | 0.02 | 1.5 | 0.03 | 150 | 100 % | 1.12 [1.04, 1.28] | 2.9 |
| 1 | 0.02 | 3 | 0.06 | 150 | 100 % | 1.03 [1.01, 1.06] | 4.2 |
| 1 | 0.05 | 1 | 0.05 | 150 | 100 % | 1.17 [1.08, 1.30] | 2.4 |
| 1 | 0.05 | 1.5 | 0.075 | 150 | 100 % | 1.03 [1.01, 1.06] | 3.1 |
| 1 | 0.05 | 3 | 0.15 | 150 | 100 % | 1.01 [1.00, 1.01] | 6.0 |
| 1 | 0.1 | 1 | 0.1 | 150 | 100 % | 1.08 [1.04, 1.15] | 2.4 |
| 1 | 0.1 | 1.5 | 0.15 | 150 | 100 % | 1.01 [1.00, 1.02] | 3.9 |
| 1 | 0.1 | 3 | 0.3 | 150 | 100 % | 1.00 [1.00, 1.00] | 8.3 |
| 1 | 0.2 | 1 | 0.2 | 150 | 100 % | 1.04 [1.02, 1.08] | 2.4 |
| 1 | 0.2 | 1.5 | 0.3 | 150 | 100 % | 1.00 [1.00, 1.01] | 4.6 |
| 1 | 0.2 | 3 | 0.6 | 150 | 0 % | none found | 0.5 |
| 3 | 0.02 | 1 | 0.02 | 150 | 100 % | 1.41 [1.21, 1.75] | 3.8 |
| 3 | 0.02 | 1.5 | 0.03 | 150 | 100 % | 1.12 [1.04, 1.28] | 4.3 |
| 3 | 0.02 | 3 | 0.06 | 150 | 100 % | 1.03 [1.01, 1.06] | 6.1 |
| 3 | 0.05 | 1 | 0.05 | 150 | 100 % | 1.17 [1.08, 1.30] | 3.9 |
| 3 | 0.05 | 1.5 | 0.075 | 150 | 100 % | 1.03 [1.01, 1.06] | 4.8 |
| 3 | 0.05 | 3 | 0.15 | 150 | 100 % | 1.01 [1.00, 1.01] | 7.8 |
| 3 | 0.1 | 1 | 0.1 | 150 | 100 % | 1.08 [1.04, 1.15] | 3.7 |
| 3 | 0.1 | 1.5 | 0.15 | 150 | 100 % | 1.01 [1.00, 1.02] | 5.5 |
| 3 | 0.1 | 3 | 0.3 | 150 | 100 % | 1.00 [1.00, 1.00] | 10.4 |
| 3 | 0.2 | 1 | 0.2 | 150 | 100 % | 1.04 [1.02, 1.08] | 3.5 |
| 3 | 0.2 | 1.5 | 0.3 | 150 | 100 % | 1.00 [1.00, 1.01] | 6.8 |
| 3 | 0.2 | 3 | 0.6 | 150 | 0 % | none found | 1.5 |

Not covered: viscous or velocity-dependent friction, gravity loads, a real driver (dead band, PWM resolution), supply sag, temperature, real encoders (index glitches), real hardware.
