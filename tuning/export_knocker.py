"""Export the PD (or law) gains together with the impulsive knocker as controller code (simulation only, PRE-VALIDATION).

``auto_tune`` offers the knocker (B8-B10) for a joint whose friction is unknown, but until now only the plain PID could be exported. This module writes the PID and the knocker as one
Python module, one C header and one Arduino-style sketch, from the ``knocker`` and ``export_inputs`` entries of an ``auto_tune`` JSON report:

    python -m tuning.auto_tune --datasheet motor.txt --load loads/bare_shaft.yaml --json report.json
    python -m tuning.export_knocker report.json --format py --out controller.py

The Python module embeds the source of ``controllers.knocker.Knocker`` itself and a PID with the feedforward input of ``controllers.pid.PID``, so ``tests/test_export_knocker.py``
requires it to give bit-identical output to the simulated controller. The C and Arduino versions are a hand port of the same logic and are NOT compiled or run here (no compiler
available): compile them with warnings on, and compare their output with the Python module on a recorded measurement sequence before connecting a motor.
"""

from __future__ import annotations

import argparse
import inspect
import json
import pathlib
import sys
from types import SimpleNamespace
from typing import Optional

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from controllers.knocker import Knocker  # noqa: E402
from tuning.export import _header  # noqa: E402

LABEL = "UNIVERSAL LAW + IMPULSIVE KNOCKER (datasheet only, simulation-checked only)"


def _check(report: dict) -> tuple:
    kn, ex = report.get("knocker"), report.get("export_inputs")
    if not kn or not ex or "band_rad" not in kn:
        raise ValueError("the report has no knocker / export_inputs entries: run the current tuning.auto_tune")
    g = kn["pd_gains"]
    return kn, ex, (float(g["Kp"]), float(g["Ki"]), float(g["Kd"]))


def _head(report: dict, comment: str, date: Optional[str], gains) -> str:
    ex = report["export_inputs"]
    rec = SimpleNamespace(tier=SimpleNamespace(label=LABEL), motor_id=ex["motor_id"], profile_hash="n/a (datasheet text)", load_id=ex["load_id"], gains=gains,
                          winner="universal law, PD on free-inertia loads (B8) and the law with Ki on gravity loads (B10)")
    extra = ["The knocker pulses when the joint is stuck short of the target; it has been simulated only (B8-B10, docs/friction_probe.md for the limits). Not validated on hardware.",
             "Use it only if the friction is unknown; with known friction the integral law is the adopted choice (B7/B8)."]
    return _header(rec, comment, date) + "\n" + "\n".join(f"{comment} {x}" for x in extra)


def n_steps(dt: float, seconds: float) -> int:
    return max(1, int(round(seconds / dt)))


def to_python(report: dict, date: Optional[str] = None) -> str:
    kn, ex, (kp, ki, kd) = _check(report)
    knocker_src = inspect.getsource(Knocker)
    return f'''{_head(report, "#", date, (kp, ki, kd))}
# Per control step (every DT seconds, encoder read first):
#     ff = KNOCKER(theta_meas, theta_ref)                      # volts added before the saturation
#     v = CONTROLLER.step(theta_ref - theta_meas, theta_meas, ff)
# Call CONTROLLER.reset() and KNOCKER.reset() whenever the motor is (re-)enabled.
from collections import deque

KP, KI, KD = {kp!r}, {ki!r}, {kd!r}
DT = {ex["dt_s"]!r}            # control period [s]
TAU_F = {ex["tau_f_s"]!r}        # derivative filter time constant [s]
V_MAX = {ex["v_max"]!r}       # output saturation [V]
BAND_RAD, MOVE_TOL_RAD = {kn["band_rad"]!r}, {kn["move_tol_rad"]!r}
START_V, MAX_V, WAIT_S, PULSE_S, GROWTH = {kn["start_volts"]!r}, {kn["max_volts"]!r}, {kn["wait_s"]!r}, {kn["pulse_s"]!r}, {kn["growth"]!r}


class Controller:
    """Fixed-gain PID with filtered derivative, conditional-integration anti-windup and a feedforward input (same as controllers/pid.py)."""

    def __init__(self, kp=KP, ki=KI, kd=KD, dt=DT, tau_f=TAU_F, v_max=V_MAX):
        self.kp, self.ki, self.kd, self.dt, self.tau_f = kp, ki, kd, dt, tau_f
        self.v_min, self.v_max = -v_max, v_max
        self.reset()

    def reset(self):
        self.integral = 0.0
        self.prev_error = 0.0
        self.filtered_derivative = 0.0

    def step(self, error, measurement=None, feedforward=0.0):
        raw = (error - self.prev_error) / self.dt
        alpha = self.dt / (self.tau_f + self.dt)
        self.filtered_derivative += alpha * (raw - self.filtered_derivative)
        tentative = self.integral + error * self.dt
        u_unsat = self.kp * error + self.ki * tentative + self.kd * self.filtered_derivative + feedforward
        if u_unsat > self.v_max:
            u = self.v_max
            if error > 0.0:
                tentative = self.integral
        elif u_unsat < self.v_min:
            u = self.v_min
            if error < 0.0:
                tentative = self.integral
        else:
            u = u_unsat
        self.integral = tentative
        self.prev_error = error
        return u


{knocker_src}

CONTROLLER = Controller()
KNOCKER = Knocker(DT, BAND_RAD, MOVE_TOL_RAD, START_V, MAX_V, WAIT_S, PULSE_S, GROWTH)
'''


def _c_defines(report: dict) -> str:
    kn, ex, (kp, ki, kd) = _check(report)
    return f"""#define KP      {kp!r}
#define KI      {ki!r}
#define KD      {kd!r}
#define DT_S    {ex["dt_s"]!r}    /* control period [s] */
#define TAU_F_S {ex["tau_f_s"]!r}   /* derivative filter time constant [s] */
#define V_MAX   {ex["v_max"]!r}  /* output saturation [V] */
#define KN_BAND_RAD  {kn["band_rad"]!r}      /* no pulses inside this error band [rad] */
#define KN_TOL_RAD   {kn["move_tol_rad"]!r}  /* moved less than this in the wait window = stuck [rad] */
#define KN_START_V   {kn["start_volts"]!r}   /* first pulse amplitude [V] */
#define KN_MAX_V     {kn["max_volts"]!r}     /* pulse amplitude cap [V] */
#define KN_GROWTH    {kn["growth"]!r}
#define KN_N_WAIT    {n_steps(ex["dt_s"], kn["wait_s"])}   /* samples the joint must stay still */
#define KN_N_PULSE   {n_steps(ex["dt_s"], kn["pulse_s"])}   /* samples per pulse */"""


def to_c(report: dict, date: Optional[str] = None) -> str:
    _, _, gains = _check(report)
    return f'''{_head(report, "//", date, gains)}
// Portable C (C99). NOT COMPILED OR RUN where it was generated: compile with warnings on and compare with the Python module before use.
// Uses double; on a microcontroller without an FPU use float. Sample at exactly DT_S (hardware timer), read the encoder before computing.
// Per control step:  ff = knocker_step(&kn, theta_meas, theta_ref);  v = pid_step(&pid, theta_ref - theta_meas, ff);
// Call pid_reset and knocker_reset whenever the motor is (re-)enabled.
#ifndef DTRL_PID_H
#define DTRL_PID_H

#include <math.h>

{_c_defines(report)}

typedef struct {{ double integral, prev_error, filtered_derivative; }} pid_state_t;

static inline void pid_reset(pid_state_t *s) {{ s->integral = 0.0; s->prev_error = 0.0; s->filtered_derivative = 0.0; }}

/* error in radians (target - measured output angle); ff in volts is added before the saturation; returns the voltage command [V]. */
static inline double pid_step(pid_state_t *s, double error, double ff) {{
    const double alpha = DT_S / (TAU_F_S + DT_S);
    const double raw = (error - s->prev_error) / DT_S;
    s->filtered_derivative += alpha * (raw - s->filtered_derivative);
    double tentative = s->integral + error * DT_S;
    const double u_unsat = KP * error + KI * tentative + KD * s->filtered_derivative + ff;
    double u;
    if (u_unsat > V_MAX)      {{ u = V_MAX;  if (error > 0.0) tentative = s->integral; }}
    else if (u_unsat < -V_MAX) {{ u = -V_MAX; if (error < 0.0) tentative = s->integral; }}
    else                       {{ u = u_unsat; }}
    s->integral = tentative;
    s->prev_error = error;
    return u;
}}

/* Impulsive knocker (controllers/knocker.py): a short voltage pulse when the measured angle has not moved for KN_N_WAIT samples while the error is above the band. */
typedef struct {{
    double hist[KN_N_WAIT + 1];   /* ring buffer of the last KN_N_WAIT + 1 measured angles */
    int count, head;              /* samples held; index of the next write (= the oldest once the buffer is full) */
    double amp, sign, last_err_sign;
    int left, cool;               /* samples left in the running pulse; samples to wait after a pulse */
}} knocker_t;

static inline void knocker_reset(knocker_t *k) {{
    k->count = 0; k->head = 0; k->amp = KN_START_V; k->sign = 0.0; k->last_err_sign = 0.0; k->left = 0; k->cool = 0;
}}

/* returns the voltage to add to the PID output [V] */
static inline double knocker_step(knocker_t *k, double theta_meas, double theta_ref) {{
    const double err = theta_ref - theta_meas;
    k->hist[k->head] = theta_meas;
    k->head = (k->head + 1) % (KN_N_WAIT + 1);
    if (k->count < KN_N_WAIT + 1) k->count++;
    if (k->left > 0) {{
        k->left--;
        if (k->left == 0) {{ k->cool = KN_N_WAIT; k->count = 0; k->head = 0; }}
        return k->sign * k->amp;
    }}
    if (fabs(err) <= KN_BAND_RAD) {{ k->amp = KN_START_V; k->last_err_sign = 0.0; return 0.0; }}
    if (k->cool > 0) {{ k->cool--; return 0.0; }}
    if (k->count <= KN_N_WAIT) return 0.0;
    const double sign = (err > 0.0) ? 1.0 : -1.0;
    if (k->last_err_sign != 0.0 && sign != k->last_err_sign) {{      /* crossed the target since the last pulse: it was too strong */
        k->amp = k->amp / KN_GROWTH;
        if (k->amp < KN_START_V) k->amp = KN_START_V;
    }}
    const double oldest = k->hist[k->head];
    const double newest = k->hist[(k->head + KN_N_WAIT) % (KN_N_WAIT + 1)];
    if (fabs(newest - oldest) > KN_TOL_RAD) return 0.0;              /* still moving: let the PID work */
    const double amp = k->amp;
    k->amp = amp * KN_GROWTH;
    if (k->amp > KN_MAX_V) k->amp = KN_MAX_V;
    k->sign = sign; k->last_err_sign = sign;
    k->left = KN_N_PULSE - 1;
    return sign * amp;
}}

#endif
'''


def to_arduino(report: dict, date: Optional[str] = None) -> str:
    _, ex, gains = _check(report)
    return f'''{_head(report, "//", date, gains)}
// Arduino-style sketch skeleton. NOT COMPILED. The encoder, driver pins and PWM mapping are placeholders you must adapt:
// ENABLE THE MOTOR ONLY with a current limit, hard stops and an emergency stop in place (docs/validation_plan.md section 3).
// A pulse is a deliberate voltage kick of up to KN_MAX_V: check that the rig tolerates it (and the supply, and the driver) before enabling.
#include "dtrl_pid.h"   // the C header generated alongside this sketch (python -m tuning.export_knocker report.json --format c)

const double COUNTS_PER_REV = {ex["output_cpr"]};        // OUTPUT-shaft counts per revolution
const double SUPPLY_V = {ex["supply_V"]!r};        // PWM full scale; the voltage limit is V_MAX in dtrl_pid.h
volatile long encoderCounts = 0;           // update from your quadrature interrupt
bool enabled = false;                      // the motor stays OFF until a deliberate command of yours sets this
pid_state_t pid;
knocker_t knocker;
double targetDeg = 90.0;
unsigned long nextTick;

void setup() {{
  pid_reset(&pid);
  knocker_reset(&knocker);
  // pinMode(...), attachInterrupt(...), PWM setup, motor driver ENABLE stays LOW until a handshake
  nextTick = micros();
}}

void loop() {{
  if ((long)(micros() - nextTick) >= 0) {{
    nextTick += (unsigned long)(DT_S * 1e6);
    noInterrupts();                                               // a 4-byte read is not atomic on 8-bit boards
    long counts = encoderCounts;                                  // read first, then compute
    interrupts();
    if (!enabled) {{
      pid_reset(&pid);                                            // no stored integral, derivative or pulse history when re-enabled
      knocker_reset(&knocker);
      // writeMotor(0.0);
      return;
    }}
    // angle 0 = wherever the shaft was at power-up (with gravity: start with the arm hanging)
    double angle = counts * 2.0 * 3.14159265358979 / COUNTS_PER_REV;
    double target = targetDeg * 3.14159265358979 / 180.0;
    double ff = knocker_step(&knocker, angle, target);
    double v = pid_step(&pid, target - angle, ff);
    double duty = v / SUPPLY_V;                                   // -1 .. 1 ; map to PWM + direction pin for your H-bridge
    // writeMotor(duty);
  }}
}}
'''


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="auto_tune JSON report -> controller code with the impulsive knocker (simulation only)")
    ap.add_argument("report", help="JSON written by tuning.auto_tune --json")
    ap.add_argument("--format", choices=("py", "c", "arduino"), required=True)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    report = json.loads(pathlib.Path(a.report).read_text(encoding="utf-8"))
    try:
        text = {"py": to_python, "c": to_c, "arduino": to_arduino}[a.format](report)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if a.out:
        pathlib.Path(a.out).write_text(text, encoding="utf-8", newline="\n")
        print("wrote", a.out)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
