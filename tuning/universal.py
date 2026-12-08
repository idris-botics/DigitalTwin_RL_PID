"""The universal tuner: a defined, closed-form gain law with a handful of fitted meta-parameters (simulation only, PRE-VALIDATION).

Given the linear plant (``tuning.linear.LinearPlant``: from a datasheet-derived model, an identification or a CAD-derived load) and the task
(``tuning.loads.Load``) it returns PID gains by pole placement at the fastest bandwidth that keeps the requested stability margins:

    wn0 = 4 / (zeta * settle_frac * max_settling_s),   lowered by 10 % steps until phase margin >= min_pm_deg and gain margin >= min_gm_db

with Ki = ki_ratio * Kp * wn ONLY when the load is a gravity load (``Load.gravity``) or declares Coulomb friction, and Ki = 0 otherwise: an arm holding weight or a
joint with friction needs integral action to meet an accuracy spec, while for a frictionless free inertia it only adds overshoot (found on the training motors: a
single fixed ratio serves one family or the other, see paper/decision_log.md). The friction branch was removed after experiments B3 and B4 and restored after B6:
B3/B4 had used a friction model that cannot hold a joint at rest, and with stick-slip friction the branch meets the spec more often (``integral_on_friction=False``
gives the law without it). A declared friction that is not there costs: B6 measured 29 points fewer cases meeting the spec.
The five numbers ``UniversalParams`` are the ONLY fitted quantities. They are fitted once, on training motors, by
``tuning/fit_universal.py`` and stored with their provenance in ``tuning/universal_params.json``; the law itself has no motor- or load-specific
constants, so one parameter set serves every motor and load the plant model can describe ("universal" means that and nothing more: it is
not a claim about real hardware). ``DEFAULT`` is the analytic stage as benchmarked in B1 (settle_frac 0.5, 45 deg, 6 dB, no integral action).
"""

from __future__ import annotations

import dataclasses
import json
import math
import pathlib
from dataclasses import asdict, dataclass
from typing import Dict, Optional, Tuple

from tuning import analytic
from tuning.linear import LinearPlant
from tuning.loads import Load

PARAMS_PATH = pathlib.Path(__file__).with_name("universal_params.json")
Gains = Tuple[float, float, float]


@dataclass(frozen=True)
class UniversalParams:
    settle_frac: float = 0.5          # aimed settling time as a fraction of the task's allowed settling time
    zeta: float = 1.0                 # damping of the placed poles
    min_pm_deg: float = 45.0
    min_gm_db: float = 6.0
    ki_ratio: float = 0.0             # Ki = ki_ratio * Kp * wn, applied only to gravity loads

    def as_vector(self):
        return [self.settle_frac, self.zeta, self.min_pm_deg, self.min_gm_db, self.ki_ratio]

    @classmethod
    def from_vector(cls, v) -> "UniversalParams":
        return cls(*(float(x) for x in v))


DEFAULT = UniversalParams()
# Margin floors (35 deg, 4 dB) are a robustness judgement made BEFORE any test motor was run: a first fit with floors of 20 deg / 2 dB pinned every parameter
# to its bound and bought its training gain with almost no margin against model error (see paper/decision_log.md). They are not tuned.
BOUNDS = dict(settle_frac=(0.05, 1.0), zeta=(0.5, 1.5), min_pm_deg=(35.0, 70.0), min_gm_db=(4.0, 12.0), ki_ratio=(0.0, 0.5))


def clip(p: UniversalParams) -> UniversalParams:
    d = asdict(p)
    return UniversalParams(**{k: min(max(v, BOUNDS[k][0]), BOUNDS[k][1]) for k, v in d.items()})


def universal_gains(plant: LinearPlant, spec: Load, params: UniversalParams = DEFAULT, *, integral_on_friction: bool = True) -> Gains:
    p = clip(params)
    loaded = bool(spec.gravity or (integral_on_friction and spec.coulomb > 0.0))
    r = analytic.design(plant, settle_s=p.settle_frac * spec.max_settling_s, min_pm_deg=p.min_pm_deg, min_gm_db=p.min_gm_db, zeta=p.zeta,
                        ki_ratio=p.ki_ratio if loaded else 0.0)
    return tuple(float(g) for g in r["gains"])


def load_fitted(path: Optional[pathlib.Path] = None) -> Tuple[UniversalParams, Dict]:
    """The fitted parameters and their provenance; ``DEFAULT`` and an empty provenance when nothing has been fitted yet."""
    path = pathlib.Path(path) if path else PARAMS_PATH
    if not path.exists():
        return DEFAULT, {}
    d = json.loads(path.read_text(encoding="utf-8"))
    return UniversalParams(**d["params"]), d.get("provenance", {})


def fitted_method(path: Optional[pathlib.Path] = None):
    params, _ = load_fitted(path)
    return lambda plant, spec: universal_gains(plant, spec, params)


def friction_error_rad(kp: float, torque_per_volt_Nm: float, tau_coulomb_Nm: float) -> float:
    """Output-angle error [rad] at which the proportional torque just equals the friction torque: tau_c / (Kp x output torque per volt)."""
    return tau_coulomb_Nm / max(kp * torque_per_volt_Nm, 1e-12)


def universal_gains_v2(plant: LinearPlant, spec: Load, params: UniversalParams, torque_per_volt_Nm: float) -> Gains:
    """The law as used when friction is declared (adopted by experiment B7): integral action only if the friction would otherwise leave too large an error.

    Gravity loads: as ``universal_gains`` (integral action on). Free-inertia loads: design WITHOUT integral action, then switch it on only if the declared Coulomb
    friction would leave an error above the accuracy limit (``friction_error_rad`` > ``spec.accuracy_deg``). No fitted number. ``torque_per_volt_Nm`` is the output
    stall torque divided by the supply voltage, eta N Kt / R. It was first rejected during B4 on a friction model that B6 showed to be wrong. B7: with friction
    present it is about as good as always adding integral action on average, better when the friction is absent, and WORSE when the friction is under-declared,
    so declare the upper estimate."""
    if spec.gravity:
        return universal_gains(plant, spec, params)
    free = dataclasses.replace(spec, coulomb=0.0)
    g = universal_gains(plant, free, params)
    if spec.coulomb > 0.0 and math.degrees(friction_error_rad(g[0], torque_per_volt_Nm, spec.coulomb)) > spec.accuracy_deg:
        return universal_gains(plant, spec, params, integral_on_friction=True)
    return g
