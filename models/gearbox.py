"""Phase 5: fixed-ratio gearbox, ideal by default.

By default there is no backlash or compliance (master prompt section 7: "start simple") and efficiency only
matters when reflecting an output-side load torque back to the motor shaft; it has no effect while
tau_out = 0 (this build's bare-shaft scope). Version 2 adds two opt-in effects, both off by default:
direction-dependent efficiency and a kinematic backlash (`Backlash`). Torsional compliance is not modelled.
"""

import math
from dataclasses import dataclass


@dataclass
class GearboxParams:
    """Gear ratio N (motor turns per output turn) and efficiency used when reflecting load torque."""
    ratio: float             # N, motor turns per output turn. DATASHEET: 180
    efficiency: float = 1.0  # ESTIMATED (0.70-0.85 typical); only affects load reflection
    directional_efficiency: bool = False  # True: a load that back-drives the gearbox reaches the motor as tau*eta/N, not tau/(N*eta)
    backlash_rad: float = 0.0             # UNKNOWN, total output-side play (0 = none); see Backlash
    omega_eps: float = 0.01               # rad/s, width of the driving / back-driving transition


class Gearbox:
    """Fixed-ratio gearbox without compliance; backlash, if configured, is applied separately by `Backlash`."""
    def __init__(self, params: GearboxParams):
        self.p = params

    def output_speed(self, omega_m: float) -> float:
        """Output shaft speed [rad/s] from motor speed [rad/s]."""
        return omega_m / self.p.ratio

    def output_position(self, theta_m: float) -> float:
        """Output shaft angle [rad] from motor angle [rad]."""
        return theta_m / self.p.ratio

    def reflect_load_torque_to_motor(self, tau_out: float, omega_out: float | None = None) -> float:
        """tau_motor = tau_out / (N * eta). Unexercised while tau_out = 0."""
        if not self.p.directional_efficiency or omega_out is None or tau_out == 0.0:
            return tau_out / (self.p.ratio * self.p.efficiency)
        # +1: the load opposes the motion (the motor drives it, friction adds to its work); -1: the load drives the motor.
        s = math.tanh(omega_out / self.p.omega_eps) * math.copysign(1.0, tau_out)
        factor = 0.5 * (1.0 + s) / self.p.efficiency + 0.5 * (1.0 - s) * self.p.efficiency
        return tau_out * factor / self.p.ratio


class Backlash:
    """Kinematic play between the gear train and the joint: the joint stays put until a gear face reaches it.

    LIMITATIONS: inertia stays coupled inside the gap, there is no impact, and a gravity-loaded joint is not pressed to one face.
    It reproduces the dead zone an output-side encoder sees (hysteresis), not tooth dynamics. It UNDERSTATES hunting: the joint stops dead inside the gap
    instead of coasting; compare with tuning/backlash_check.py (two masses with a gap) before trusting a statement about limit cycles."""

    def __init__(self, width_rad: float):
        self.half = 0.5 * float(width_rad)
        self.position = 0.0

    def reset(self):
        self.position = 0.0

    def update(self, gear_position_rad: float) -> float:
        """Joint angle [rad] after the gear train has moved to ``gear_position_rad``."""
        self.position = min(max(self.position, gear_position_rad - self.half), gear_position_rad + self.half)
        return self.position
