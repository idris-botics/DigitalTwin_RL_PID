"""Trapezoidal (bang-coast-bang) position reference with velocity and acceleration limits."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class Trapezoid:
    """Move from ``start`` to ``goal`` [rad] with |velocity| <= v_max [rad/s] and |acceleration| <= a_max [rad/s^2].
    Short moves never reach v_max (triangular profile). Calling it with t [s] returns (position, velocity, acceleration)."""
    start: float
    goal: float
    v_max: float
    a_max: float

    def __post_init__(self):
        if self.v_max <= 0 or self.a_max <= 0:
            raise ValueError("v_max and a_max must be positive")
        d = abs(self.goal - self.start)
        self.sign = 1.0 if self.goal >= self.start else -1.0
        self.v_peak = min(self.v_max, math.sqrt(d * self.a_max))
        self.t_acc = self.v_peak / self.a_max
        self.t_flat = (d - self.v_peak * self.t_acc) / self.v_peak if self.v_peak > 0 else 0.0
        self.duration = 2.0 * self.t_acc + self.t_flat

    def __call__(self, t: float):
        if t >= self.duration:
            return self.goal, 0.0, 0.0
        if t <= 0.0:
            return self.start, 0.0, 0.0
        a, ta, v = self.a_max, self.t_acc, self.v_peak
        if t < ta:
            s, vel, acc = 0.5 * a * t * t, a * t, a
        elif t < ta + self.t_flat:
            s, vel, acc = 0.5 * a * ta * ta + v * (t - ta), v, 0.0
        else:
            r = self.duration - t
            s, vel, acc = abs(self.goal - self.start) - 0.5 * a * r * r, a * r, -a
        return self.start + self.sign * s, self.sign * vel, self.sign * acc
