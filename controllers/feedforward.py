"""Model-based voltage feedforward: the voltage the motor model says is needed to follow a reference and to hold the load.

    w_m = N w_ref,  a_m = N a_ref
    i   = (J a_m + Bm w_m + tau_load / (N eta)) / Kt          J = Jm + J_load / N^2
    V   = R i + Ke w_m
    tau_load = gravity(theta_meas) + friction(w_ref)

Gravity is evaluated at the MEASURED angle (it cancels the load where the arm is), inertia and friction at the reference.
The parameters are what the controller BELIEVES; the plant may differ. PRELIMINARY: not validated on hardware.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

G = 9.81


@dataclass
class FeedforwardModel:
    """The controller's belief about the plant (SI, load quantities on the output shaft)."""
    R: float
    Kt: float
    Ke: float
    Jm: float
    Bm: float
    N: float
    eta: float
    J_load: float = 0.0              # kg*m^2 about the output shaft
    gravity_moment: float = 0.0      # kg*m: m_payload*L + m_arm*L_cg (0 = no gravity)
    B_joint: float = 0.0             # N*m*s/rad
    tau_coulomb: float = 0.0         # N*m
    omega_eps: float = 0.01          # rad/s

    @classmethod
    def from_cfg(cls, cfg: dict, joint=None) -> "FeedforwardModel":
        """Belief taken from the active parameter set of ``cfg`` and, if given, a ``models.joint.Joint``."""
        sc = cfg["simulation"]["active_electrical_scenario"]
        d, e = cfg["base_motor"]["derived"][sc], cfg["base_motor"]["estimated"]
        kw = dict(R=d["R_ohm"], Kt=d["Kt_Nm_per_A"], Ke=d["Ke_V_s_per_rad"], Jm=e["Jm_kgm2"], Bm=d.get("Bm_Nms_per_rad", e["Bm_Nms_per_rad"]),
                  N=cfg["gearbox"]["ratio"], eta=d.get("gearbox_efficiency", cfg["gearbox"]["efficiency"]))
        if joint is not None:
            p = joint.p
            kw.update(J_load=joint.output_inertia(), gravity_moment=joint.gravity_moment(), B_joint=p.B_joint, tau_coulomb=p.tau_coulomb,
                      omega_eps=p.omega_eps)
        return cls(**kw)

    def __call__(self, theta_meas: float, theta_ref: float, omega_ref: float = 0.0, alpha_ref: float = 0.0) -> float:
        tau = self.gravity_moment * G * math.sin(theta_meas) + self.B_joint * omega_ref
        if self.tau_coulomb:
            tau += self.tau_coulomb * math.tanh(omega_ref / self.omega_eps)
        w_m, a_m = self.N * omega_ref, self.N * alpha_ref
        J = self.Jm + self.J_load / self.N ** 2
        i = (J * a_m + self.Bm * w_m + tau / (self.N * self.eta)) / self.Kt
        return self.R * i + self.Ke * w_m
