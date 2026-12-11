# Breakaway probe: measure static friction with a voltage ramp and the encoder

Status: **simulation only; never run on hardware** (PRE-VALIDATION). Everything in `docs/validation_plan.md` section 3 (safety setup) applies first, and the person running the rig may stop at any time.

## What it measures, and why

With the armature inductance negligible, the motor torque at standstill is proportional to the terminal voltage: stall torque x V / V_rated. The voltage at which a stuck joint first moves is therefore its **breakaway torque as a share of the motor's stall torque**, with no current sensor and no datasheet value. Breakaway torque is at least the sliding friction torque, so the share is an **upper bound to declare** to `auto_tune` (B7: declare the upper estimate), and it tells whether the knocker's pulse cap (40 % of the voltage limit) can break the joint away at all (B9: the knocker held up to a breakaway share of 0.30 and failed at 0.60).

It measures what holds the joint at rest as seen at the encoder: static friction of the motor, the gearbox and the load together, plus any gravity torque and cable drag. Use a **horizontal, free-inertia** load (no gravity moment about the axis); with a gravity load the result also contains the gravity torque.

## Procedure

1. Safety first: current-limited supply (at or below the driver rating), hard stops or travel limits at +-30 degrees from the start, an emergency stop within reach, the motor-housing temperature watched. Run with the joint free to turn and the load as it will be used.
2. Log at 1 kHz (or the control rate): `t_s`, the voltage actually applied at the motor terminals `v_applied_V` (signed), and the output-shaft angle `theta_counts` (or `theta_deg`). One file may hold several runs, separated by a `run_id` column.
3. One run: 0.2 s at 0 V; then ramp the voltage up at **2 % of the voltage rating per second** (0.24 V/s on 12 V) until the 20-sample mean of the angle has moved by 0.1 degree or 3 encoder counts, whichever is more; that voltage is the breakaway; set the voltage to 0. If the joint has not moved at **40 % of the voltage rating**, stop (not found). The reference state machine is `tuning.friction_probe.FrictionProbe`.
4. Repeat 5 times in each direction (10 runs), alternating directions so the joint returns to where it started. Let the motor cool between runs if it warms.
5. Analyse: `python -m tuning.friction_probe analyze log.csv --v-rated 12 --counts-per-rev 9360` (`--v-rated` is the voltage rating that defines the stall torque used in the tuning, normally the supply voltage).

## Reading the result

- `breakaway share`: the median over the runs that moved; `spread`: the largest deviation from it. A large spread (more than a third of the share) means the friction depends on position or on how long the joint has rested; take more runs at several positions and use the highest value.
- Declare at most that share of the stall torque as Coulomb friction in the load file (the load tool takes the torque in N m: share x stall torque at the output).
- Not found (no motion up to 40 %): the static friction, a jam, or a holding torque exceeds what the probe and the knocker can deliver. Find the cause before tuning; do not raise the cap casually (pulses are a mechanical shock).
- In simulation (B11) the estimate was within a few per cent of the truth, high rather than low (the ramp and the joint's acceleration are slightly late). That says nothing about a real driver: a driver dead band, PWM resolution, supply sag, brush or gear stick, or temperature will move it.

## What it does not do

It does not measure sliding (running) friction, viscous friction or any velocity dependence. A first attempt to read sliding friction from the stop voltage of a ramp-down was dropped in development: the joint runs away after breakaway when breakaway is much above sliding (up to 40 degrees of travel in simulation), and the stop voltage lags the true value by an amount that grows with the load inertia. A safe way to measure it needs a speed loop at low speed; that is not built.
