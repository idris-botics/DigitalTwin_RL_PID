# Version 2 controller and plant features

All **opt-in and off by default**, so the base twin, the pinned baseline numbers and the base-code oracle are unchanged. PRELIMINARY: simulation only.

| feature | switch | what it is | limits |
|---|---|---|---|
| Model feedforward | `build_twin_from_config(..., feedforward=FeedforwardModel.from_cfg(cfg, joint))` | voltage the nominal motor model needs for gravity, inertia, friction and back-EMF | only as good as the believed parameters and payload |
| Trapezoidal reference | `models.trajectory.Trapezoid`, pass `(position, velocity, acceleration)` to `DigitalTwin.step` | velocity- and acceleration-limited move | limits must suit the motor; a slow reference costs time |
| Derivative on measurement | `controller.derivative_on_measurement` | no D spike on a setpoint step | loses the reference-velocity part of D when following a trajectory |
| Bumpless Ki | `controller.bumpless_ki` | integrates `Ki*e`, so changing Ki mid-run does not step the output | different anti-windup state than v1 after a gain change |
| Direction-dependent efficiency | `gearbox.directional_efficiency` | a back-driving load reaches the motor as `tau*eta/N` | smooth transition; the static-friction interval at rest is not modelled |
| Backlash | `gearbox.backlash_deg` | kinematic play between gear train and joint | inertia stays coupled in the gap, no impacts, gravity does not press the joint to one face |

Not yet mirrored in `autotune_360/physics.js`, the batch trainer, or `tuning/export.py` (the exported C/Arduino code has no feedforward).

## Evaluation

`simulation/feedforward_study.py` tunes every controller with the same budget on validation scenarios and scores 200 held-out loaded steps whose plant differs from what the controller believes. Full tables: `results/feedforward_study/summary.md`.

**The pre-specified primary comparison came out against the new feature.** With a poorly known model (`datasheet` errors), PD + feedforward + trapezoid is *worse* than a well-tuned PID: median cost difference +0.040, 95 % CI [+0.026, +0.058], p = 0.017.

| | `identified` errors (model within about 10 %) | `datasheet` errors (model as uncertain as today) |
|---|---|---|
| PID: settled with overshoot <= 5 % | 98 % | 81 % |
| PD + feedforward | 100 % (95th-percentile settle 0.46 s against 0.56 s) | 73 % |
| PD + feedforward + trapezoid | 100 % | 74 % |
| median final error, PID / PD + feedforward | 0.01 / 0.14 deg | 0.01 / 0.44 deg |
| median peak current, PID / with trapezoid | 7.44 / 5.5 A | 7.44 / 6.0 A |

What this supports (simulation only):

- A well-tuned integrator removes the gravity error by itself. Feedforward is not needed for that.
- Feedforward is worth switching on only **after** the motor and payload are identified; there it matches PID in the median and tightens the tail. With today's datasheet uncertainty, use PID.
- A trapezoidal reference mainly buys lower peak current (about 20-27 %) for a small cost in the score.

Caveats: the tuned `Kp` and `Kd` sit at the search bounds (60 and 2) for most controllers, and the trapezoid limits drift to their maximum, so the bounds shape the result. Nothing was re-tuned after the test seeds were run.

## Using the feedforward

```python
from controllers.feedforward import FeedforwardModel
from models.factory import build_twin_from_config
from models.joint import Joint, JointParams
from models.motors import load_base_config
from models.trajectory import Trapezoid
import math

cfg = load_base_config()
joint = Joint(JointParams(payload_mass_kg=1.0, arm_length_m=0.1, gravity_on=True))
twin = build_twin_from_config(cfg, 15.0, 0.0, 0.3, joint=joint, feedforward=FeedforwardModel.from_cfg(cfg, joint))
move = Trapezoid(0.0, math.radians(90), v_max=3.0, a_max=15.0)
for k in range(2000):
    row = twin.step(*move(k * twin.dt))
```
