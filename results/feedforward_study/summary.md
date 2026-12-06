# Feedforward and trajectory study (PRE-VALIDATION, simulated)

Gains tuned per controller and error level on 20 validation scenarios (seeds 41000+) with equal budgets; evaluated once on 200 held-out scenarios (seeds 120000+). The feedforward believes the nominal plant and payload; the simulated ones differ. Lower cost is better. Pre-specified primary: pd_ff_traj minus pid, `datasheet` level.

## Error level `identified`

| controller | tuned parameters | cost median | Δcost vs pid median [95 % CI] | p (Wilcoxon) | settle s (median) | final error deg (median) | overshoot % (mean) | settled with overshoot <= 5 % | peak current A (median) |
|---|---|---|---|---|---|---|---|---|---|
| pd | Kp 60, Kd 1.76 | 2.330 | +1.760 [+1.710, +1.803] | 3.2e-27 | 2.000 | 2.00 | 0.3 | 37 % | 7.44 |
| pid | Kp 60, Ki 175, Kd 2 | 0.546 | (reference) | - | 0.345 | 0.01 | 1.6 | 98 % | 7.44 |
| pd_ff | Kp 54, Kd 2 | 0.482 | -0.002 [-0.008, +0.002] | 0.00075 | 0.297 | 0.14 | 0.8 | 100 % | 7.44 |
| pid_ff | Kp 54, Ki 0.178, Kd 2 | 0.482 | -0.002 [-0.008, +0.002] | 0.00072 | 0.297 | 0.14 | 0.8 | 100 % | 7.44 |
| pd_ff_traj | Kp 60, Kd 2, v 5.84, a 80 | 0.513 | +0.033 [+0.022, +0.041] | 0.75 | 0.314 | 0.13 | 0.7 | 100 % | 5.53 |
| pid_ff_traj | Kp 60, Ki 0.1, Kd 2, v 7, a 78 | 0.487 | +0.008 [+0.002, +0.014] | 0.089 | 0.295 | 0.13 | 0.7 | 100 % | 5.44 |

## Error level `datasheet`

| controller | tuned parameters | cost median | Δcost vs pid median [95 % CI] | p (Wilcoxon) | settle s (median) | final error deg (median) | overshoot % (mean) | settled with overshoot <= 5 % | peak current A (median) |
|---|---|---|---|---|---|---|---|---|---|
| pd | Kp 60, Kd 1.92 | 2.362 | +1.640 [+1.565, +1.721] | 2.5e-27 | 2.000 | 2.07 | 1.3 | 32 % | 7.45 |
| pid | Kp 60, Ki 166, Kd 2 | 0.644 | (reference) | - | 0.420 | 0.01 | 2.7 | 81 % | 7.44 |
| pd_ff | Kp 60, Kd 2 | 0.643 | +0.008 [-0.007, +0.017] | 0.3 | 0.384 | 0.44 | 2.4 | 73 % | 7.44 |
| pid_ff | Kp 60, Ki 119, Kd 1.78 | 0.677 | +0.014 [-0.000, +0.027] | 4e-05 | 0.432 | 0.03 | 4.3 | 70 % | 7.47 |
| pd_ff_traj **(primary)** | Kp 60, Kd 2, v 7, a 80 | 0.660 | +0.040 [+0.026, +0.058] | 0.017 | 0.395 | 0.44 | 2.1 | 74 % | 5.97 |
| pid_ff_traj | Kp 60, Ki 0.1, Kd 2, v 7, a 80 | 0.660 | +0.040 [+0.026, +0.058] | 0.017 | 0.395 | 0.43 | 2.1 | 74 % | 5.97 |

Unadjusted p-values outside the primary comparison. Nothing here is validated on hardware.
