"""Phase 8: fixed-gain PID with voltage saturation, conditional-integration
anti-windup, and a filtered derivative term. Fixed discrete sample time
(matches the digital twin's control_loop_dt_s), per master prompt \xa715.
"""

from dataclasses import dataclass


@dataclass
class PIDParams:
    """Gains, sample time, output limits [V] and derivative-filter time constant [s] of the PID."""
    Kp: float
    Ki: float
    Kd: float
    dt: float
    output_min: float                    # V, physical supply limit: from the YAML (supply.V_rated), no default
    output_max: float
    derivative_filter_tau: float = 0.01  # s, ASSUMED, first-order filter on D term
    derivative_on_measurement: bool = False  # D acts on -d(measurement)/dt: a setpoint step gives no derivative kick
    bumpless_ki: bool = False                # integrate Ki*e (not e), so changing Ki mid-run does not step the output


class PID:
    """Fixed-gain PID with output saturation, conditional-integration anti-windup and a filtered derivative."""
    def __init__(self, params: PIDParams):
        self.p = params
        self.integral = 0.0
        self.prev_error = 0.0
        self.prev_measurement = None
        self.filtered_derivative = 0.0

    def reset(self):
        """Clear the integral, previous error and filtered-derivative state."""
        self.integral = 0.0
        self.prev_error = 0.0
        self.prev_measurement = None
        self.filtered_derivative = 0.0

    def step(self, error: float, measurement: float | None = None, feedforward: float = 0.0) -> float:
        """Return the saturated voltage command [V] for the current error [rad or deg, consistent with the gains].

        ``measurement`` is needed only with ``derivative_on_measurement``; ``feedforward`` [V] is added before saturation, so
        the anti-windup sees the total command. ``integral`` holds the integral of e, or of Ki*e with ``bumpless_ki``."""
        p = self.p

        if p.derivative_on_measurement:
            if measurement is None:
                raise ValueError("derivative_on_measurement needs the measurement")
            previous = measurement if self.prev_measurement is None else self.prev_measurement
            raw_derivative = -(measurement - previous) / p.dt
            self.prev_measurement = measurement
        else:
            raw_derivative = (error - self.prev_error) / p.dt
        alpha = p.dt / (p.derivative_filter_tau + p.dt)
        self.filtered_derivative += alpha * (raw_derivative - self.filtered_derivative)

        if p.bumpless_ki:
            tentative_integral = self.integral + p.Ki * error * p.dt
            i_term = tentative_integral
        else:
            tentative_integral = self.integral + error * p.dt
            i_term = p.Ki * tentative_integral
        u_unsat = p.Kp * error + i_term + p.Kd * self.filtered_derivative + feedforward

        if u_unsat > p.output_max:
            u = p.output_max
            if error > 0.0:            # integrating further would only deepen saturation
                tentative_integral = self.integral
        elif u_unsat < p.output_min:
            u = p.output_min
            if error < 0.0:
                tentative_integral = self.integral
        else:
            u = u_unsat

        self.integral = tentative_integral
        self.prev_error = error
        return u
