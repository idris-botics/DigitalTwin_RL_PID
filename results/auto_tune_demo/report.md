# Universal tuning report: synthetic_datasheet / arm_1kg_10cm (simulation only, PRE-VALIDATION)

**Gains (parallel PID):** Kp = 26.7996, Ki = 90.7511, Kd = 0.835989

- Linear loop: stable = True, phase margin 47.8 deg, gain margin 16.4 dB, crossover 82.4 rad/s.
- Predicted on the datasheet-derived twin for a step: overshoot 3.83 % (limit 5), settling 0.476 s (limit 1), final error 0.006 deg (limit 0.5), peak current 13.13 A. Spec met on the nominal model: **True**.
- Share of 4 perturbed plants (rotor inertia x 0.67 / 1.5 with motor constant x 0.8 / 1.25) in which the spec still holds: **100 %**.

## What this rests on

- Load: loads file loads/arm_1kg_10cm.yaml.
- Motor model derived from the datasheet text; parameter intervals the datasheet leaves open: R: 0.4341 .. 0.4799; K: 0.01478 .. 0.01735; eta: 0.522 .. 0.638; Bm: 3.291e-06 .. 3.291e-05; tau_c: 0 .. 0.005808; Jm: 5.882e-07 .. 5.294e-06; L: 0 .. 0.005.
- ASSUMED answers to the questions the datasheet could not settle: {'stall_current': 'stall', 'stall_torque': 'theoretical'} (confirm them).
- Universal law parameters {'settle_frac': 0.05, 'zeta': 1.1229888408662683, 'min_pm_deg': 46.12786843847778, 'min_gm_db': 10.030157789896581, 'ki_ratio': 0.06520513142669582}, fitted on synthetic zoo motors [1000, 1023]; in simulation it met the spec in 93-97 % of held-out zoo cases (U1, B2) versus about half for the best published rule. That is not a statement about this motor.

## Warnings

- the step drives the current to 13.1 A, about the stall current (13.1 A): the driver or supply must tolerate it, or add a current limit or a ramped reference

## Before using on hardware

Not validated on hardware. Check sign conventions, limits and the voltage cap; start with the motor free and low voltage; re-tune after a bench test (a short pulse test identifying the motor's two plant coefficients is available in simulation as `tuning.identify`, in the B2 zoo study, with idealised tests, tuning from the identified plant instead of the datasheet plant made no practical difference to the median cost (spec met in 97 % of cases against 96 %; 100 % against 94 % with no added load inertia). A real motor with friction can be further from its datasheet.)
