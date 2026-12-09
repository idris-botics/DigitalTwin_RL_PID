"""Impulsive friction compensation ("knocker"): a short voltage pulse when the joint is stuck away from the target (simulation only, PRE-VALIDATION).

The idea is Hagglund's impulsive friction compensation (2002), written from its description. It needs no friction estimate: the PID acts as usual, and when the measured
angle has not moved for ``wait_s`` while the error is above ``band_rad``, a pulse of ``pulse_s`` seconds is added in the direction of the error. Each pulse that fails to
move the joint is followed by one ``growth`` times larger (up to ``max_volts``); a pulse that moves it leaves the amplitude as it was, and one that carries it across the
target (an overshoot beyond the band) divides it by ``growth``. The amplitude starts at ``start_volts`` again whenever the error is inside the band.

It is a stateful object with the call signature of the twin's ``feedforward`` hook, so it can be used there without changing the twin. Call ``reset()`` before reuse.
"""

from __future__ import annotations

from collections import deque


class Knocker:
    def __init__(self, dt: float, band_rad: float, move_tol_rad: float, start_volts: float, max_volts: float,
                 wait_s: float = 0.075, pulse_s: float = 0.01, growth: float = 2.0):
        if dt <= 0 or band_rad <= 0 or move_tol_rad <= 0 or start_volts <= 0 or max_volts < start_volts or growth <= 1.0:
            raise ValueError("invalid knocker settings")
        self.dt, self.band, self.tol = float(dt), float(band_rad), float(move_tol_rad)
        self.v0, self.vmax, self.growth = float(start_volts), float(max_volts), float(growth)
        self.n_wait, self.n_pulse = max(1, int(round(wait_s / dt))), max(1, int(round(pulse_s / dt)))
        self.reset()

    def reset(self) -> None:
        self._hist = deque(maxlen=self.n_wait + 1)
        self._amp = self.v0
        self._left = 0            # steps left in the running pulse
        self._sign = 0.0
        self._last_err_sign = 0.0
        self._cool = 0            # steps to wait after a pulse before judging "stuck" again

    def __call__(self, theta_meas: float, theta_ref: float, omega_ref: float = 0.0, alpha_ref: float = 0.0) -> float:
        err = theta_ref - theta_meas
        self._hist.append(theta_meas)
        if self._left > 0:
            self._left -= 1
            if self._left == 0:
                self._cool = self.n_wait
                self._hist.clear()
            return self._sign * self._amp
        if abs(err) <= self.band:
            self._amp = self.v0
            self._last_err_sign = 0.0
            return 0.0
        if self._cool > 0:
            self._cool -= 1
            return 0.0
        if len(self._hist) <= self.n_wait:
            return 0.0
        sign = 1.0 if err > 0 else -1.0
        if self._last_err_sign and sign != self._last_err_sign:      # crossed the target since the last pulse: it was too strong
            self._amp = max(self.v0, self._amp / self.growth)
        moved = abs(self._hist[-1] - self._hist[0]) > self.tol
        if moved:                                                    # still moving: let the PID work
            return 0.0
        amp = self._amp
        self._amp = min(self.vmax, self._amp * self.growth)
        self._sign, self._left, self._last_err_sign = sign, self.n_pulse, sign
        self._left -= 1
        return sign * amp

    @classmethod
    def standard(cls, dt: float, accuracy_rad: float, v_limit: float) -> "Knocker":
        """The settings fixed for experiment B8 (developed on training motors 1000-1011, none of them tuned on held-out motors); nothing depends on the motor or the friction.

        band 0.5 x accuracy limit, motion tolerance 0.25 x accuracy limit, start 2 % and cap 40 % of the voltage limit, 75 ms wait, 10 ms pulse, growth 2."""
        return cls(dt, band_rad=0.5 * accuracy_rad, move_tol_rad=0.25 * accuracy_rad, start_volts=0.02 * v_limit, max_volts=0.40 * v_limit)
