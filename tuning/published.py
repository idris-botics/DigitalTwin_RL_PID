"""Published PID tuning rules, applied to the position loop of a geared DC motor (simulation benchmark, PRE-VALIDATION).

The comparison with "existing solutions" in this repository means these re-implementable, published methods. Proprietary autotuners
(drive firmware, MATLAB/Simulink PID Tuner, vendor tools) are NOT reproduced and nothing is claimed about them.

Plant (``tuning.linear``, no gravity, so ``c = 0``): theta(s)/V(s) = K' / (s (tau s + 1)) with a digital delay theta_d, where
``K' = b / (N a)`` [rad/s per V] and ``tau = 1 / a``. All rules below return the parallel/ideal form used by ``controllers/pid.py``,
``(Kp, Ki, Kd)``, from the exact linear model. A real step test would give the same numbers up to measurement noise; the benchmark's
"datasheet" setting feeds the rules the plant implied by the datasheet-derived model instead.

* ``zn_closed_loop*``: Ziegler & Nichols (1942), ultimate-gain method, from Ku and Tu of the P-only loop (delay included);
  classic, "some overshoot" and "no overshoot" variants (Kc = 0.33 Ku / 0.2 Ku, Ti = Tu/2, Td = Tu/3).
* ``tyreus_luyben``: Tyreus & Luyben (1992), Kc = Ku/2.2, Ti = 2.2 Tu, Td = Tu/6.3.
* ``zn_reaction_curve``: Ziegler & Nichols (1942), open-loop reaction-curve method for an integrating process with slope R and
  apparent dead time L: Kc = 1.2/(R L), Ti = 2 L, Td = L/2. For this plant the tangent to the ramp meets the time axis at L = tau + theta_d.
* ``cohen_coon_integrating``: Cohen & Coon (1953) PID rule for a first-order-plus-dead-time process, in its integrating limit (tau -> infinity
  with K/tau = R): Kc = 4/(3 R L), Ti = 32 L/13, Td = 4 L/11.
* ``simc``: Skogestad (2003) SIMC rule for an integrating process with a lag, k'/(s (tau2 s + 1)) e^(-theta s): series PID with
  Kc = 1/(k' (tau_c + theta)), tau_I = 4 (tau_c + theta), tau_D = tau2, converted to the parallel form. ``simc_tight`` uses tau_c = theta (the
  paper's default for tight control); ``simc_spec`` uses tau_c = max(theta, 0.5 max_settling_s / 8), i.e. it aims at half the allowed settling time (the same margin convention as
  ``tuning.zoo.run_one``).

None of these rules knows about voltage saturation, current limits or encoder noise: that is part of what the benchmark measures.
"""

from __future__ import annotations

import math
from typing import Callable, Dict, Tuple

from tuning import analytic
from tuning.linear import LinearPlant
from tuning.loads import Load

Gains = Tuple[float, float, float]


def ideal(kc: float, ti: float, td: float) -> Gains:
    """Ideal (parallel) form Kp = Kc, Ki = Kc/Ti, Kd = Kc Td from Kc (1 + 1/(Ti s) + Td s)."""
    return kc, kc / ti, kc * td


def series_to_parallel(kc: float, ti: float, td: float) -> Gains:
    """Series form Kc (1 + 1/(Ti s)) (1 + Td s) -> (Kp, Ki, Kd) = (Kc (1 + Td/Ti), Kc/Ti, Kc Td)."""
    return kc * (1.0 + td / ti), kc / ti, kc * td


def integrating_parameters(plant: LinearPlant) -> Tuple[float, float, float, float]:
    """(R, tau, theta, L): ramp slope [rad/s per V], velocity lag [s], loop delay [s], apparent dead time L = tau + theta [s]."""
    if abs(plant.c) > 1e-9 * max(plant.a * plant.a, 1.0):
        raise ValueError("the reaction-curve rules need an integrating plant (no gravity stiffness)")
    r = plant.b / (plant.N * plant.a)
    tau = 1.0 / plant.a
    theta = plant.delay_s
    return r, tau, theta, tau + theta


def zn_closed_loop_ku(ku: float, tu: float) -> Gains:
    return ideal(0.6 * ku, tu / 2.0, tu / 8.0)


def zn_some_overshoot_ku(ku: float, tu: float) -> Gains:
    return ideal(0.33 * ku, tu / 2.0, tu / 3.0)


def zn_no_overshoot_ku(ku: float, tu: float) -> Gains:
    return ideal(0.2 * ku, tu / 2.0, tu / 3.0)


def tyreus_luyben_ku(ku: float, tu: float) -> Gains:
    return ideal(ku / 2.2, 2.2 * tu, tu / 6.3)


# the ultimate-gain rules as functions of the measured (Ku, Tu) only: what a relay-feedback autotuner feeds them
ULTIMATE_RULES: Dict[str, Callable[[float, float], Gains]] = {
    "zn_closed_loop": zn_closed_loop_ku, "zn_some_overshoot": zn_some_overshoot_ku, "zn_no_overshoot": zn_no_overshoot_ku, "tyreus_luyben": tyreus_luyben_ku}


def zn_closed_loop(plant: LinearPlant, spec: Load | None = None) -> Gains:
    return zn_closed_loop_ku(*analytic.ultimate_gain(plant))


def zn_some_overshoot(plant: LinearPlant, spec: Load | None = None) -> Gains:
    return zn_some_overshoot_ku(*analytic.ultimate_gain(plant))


def zn_no_overshoot(plant: LinearPlant, spec: Load | None = None) -> Gains:
    return zn_no_overshoot_ku(*analytic.ultimate_gain(plant))


def tyreus_luyben(plant: LinearPlant, spec: Load | None = None) -> Gains:
    return tyreus_luyben_ku(*analytic.ultimate_gain(plant))


def zn_reaction_curve(plant: LinearPlant, spec: Load | None = None) -> Gains:
    r, _, _, big_l = integrating_parameters(plant)
    return ideal(1.2 / (r * big_l), 2.0 * big_l, 0.5 * big_l)


def cohen_coon_integrating(plant: LinearPlant, spec: Load | None = None) -> Gains:
    r, _, _, big_l = integrating_parameters(plant)
    return ideal(4.0 / (3.0 * r * big_l), 32.0 * big_l / 13.0, 4.0 * big_l / 11.0)


def simc(plant: LinearPlant, tau_c: float) -> Gains:
    r, tau, theta, _ = integrating_parameters(plant)
    kc = 1.0 / (r * (tau_c + theta))
    return series_to_parallel(kc, 4.0 * (tau_c + theta), tau)


def simc_tight(plant: LinearPlant, spec: Load | None = None) -> Gains:
    return simc(plant, plant.delay_s)


def simc_spec(plant: LinearPlant, spec: Load) -> Gains:
    return simc(plant, max(plant.delay_s, 0.5 * spec.max_settling_s / 8.0))


def pole_placement_design(plant: LinearPlant, spec: Load) -> Gains:
    """This repository's analytic stage: pole placement aiming at half the allowed settling time, lowered until 45 deg / 6 dB margins hold (not a published rule)."""
    return tuple(float(g) for g in analytic.design(plant, settle_s=0.5 * spec.max_settling_s)["gains"])


PUBLISHED: Dict[str, Callable[[LinearPlant, Load], Gains]] = {
    "zn_closed_loop": zn_closed_loop,
    "zn_some_overshoot": zn_some_overshoot,
    "zn_no_overshoot": zn_no_overshoot,
    "tyreus_luyben": tyreus_luyben,
    "zn_reaction_curve": zn_reaction_curve,
    "cohen_coon_integrating": cohen_coon_integrating,
    "simc_tight": simc_tight,
    "simc_spec": simc_spec,
}
REPO: Dict[str, Callable[[LinearPlant, Load], Gains]] = {"pole_placement_design": pole_placement_design}
ALL = {**PUBLISHED, **REPO}


def gains_for(name: str, plant: LinearPlant, spec: Load) -> Gains:
    """Gains of one method; a rule that cannot be applied (non-finite or non-positive result) raises ``ValueError``."""
    g = ALL[name](plant, spec)
    if not all(math.isfinite(x) for x in g) or g[0] <= 0.0:
        raise ValueError(f"{name} gave unusable gains {g}")
    return tuple(float(x) for x in g)
