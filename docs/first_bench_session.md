# First bench session: the shortest path from simulation to evidence

Everything this project reports is from simulation. This page is the shortest ordered list of measurements that would change that, about three hours with a current-limited supply and a way to log time, voltage and encoder counts. It adds nothing to `docs/validation_plan.md`: it picks the tests that decide the most and puts them in the order that avoids wasted work. Do section 3 of the validation plan (safety) first, and stop whenever anything looks wrong.

## Order

| step | test | time | why it comes here | what to send back |
|---|---|---|---|---|
| 1 | **T0** where is the encoder | 2 min | decides whether every backlash and hunting result applies | one line: "counts follow the rocking" or "counts stay still" |
| 2 | **T1a** counts per output turn | 10 min | checks the 9360 the whole tuning assumes | the ten counts |
| 3 | **T2** locked rotor at 0.5, 1, 2 V (2 s each, 60 s cool-down) | 20 min | winding resistance and torque per ampere: the datasheet's torque is the largest unknown | V, i and arm force for each step, arm length |
| 4 | **T7b** breakaway probe, 5 runs per direction (`docs/friction_probe.md`) | 30 min | the one number the friction results depend on | the log file; the `analyze` output |
| 5 | **T3** no-load speed at 3, 6, 9, 12 V | 20 min | Ke, so the plant gain is measured, not read from a datasheet | speed (from counts over 1 s), V, i |
| 6 | closed-loop step of 30 degrees with the `auto_tune` gains, 5 repeats, then the same with the knocker if the joint stops short (`python -m tuning.export_knocker`) | 45 min | the first comparison of a prediction with a measurement | the logs, and the `auto_tune --json` report that made the gains |

Stop after any step and send what you have: steps 1 and 4 alone are worth having.

## Logging

Any logger will do. CSV with the columns `t_s`, `v_applied_V` (voltage measured at the motor terminals, signed), `theta_counts` and, if you have it, `i_A`; one file per session, runs told apart by a `run_id` column (`docs/validation_plan.md` section 6). Time stamps must be the sample times, not the time the line was printed. 1 kHz is enough; 500 Hz is acceptable for the probe.

## Reading the first closed-loop step

The prediction in the `auto_tune` report is from the datasheet-derived plant. A measured rise time, overshoot or settling time that differs by more than the report's uncertainty intervals is the finding, not a failure: it says which of T2/T3 to repeat. Do not tune the gains on the bench to "make it look right" before sending the logs; that hides the information.

## Not covered

Anything with gravity (measure with the arm horizontal first), temperature rise over long runs, supply sag under load, a real driver's dead band. The probe and the knocker's pulses are mechanical shocks: use the travel limits.
