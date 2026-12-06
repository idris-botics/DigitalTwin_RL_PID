"""Simulated bench tests that replace the datasheet plant by a measured one (simulation only, PRE-VALIDATION).

Two tests, both run on the TRUE linear plant of a zoo motor (``tuning.linear.LinearPlant``) in discrete time, with what a real test would face:
exact zero-order-hold sampling at the control period, one sample of command latency (plus any extra driver delay), voltage saturation, additive
measurement noise and encoder quantisation. They do NOT include friction, backlash or the electrical pole (the zoo's true plants have none), so
identification here is an UPPER BOUND on what a bench test buys; hardware will do worse.

* ``step_identification``: a short train of alternating voltage pulses (amplitude ``amp_frac`` x V_max), then an output-error least-squares fit of
  the two plant coefficients ``b`` and ``a`` of  theta'' + a theta' = (b/N) V  (gravity stiffness ``c`` is taken from the load description, it is zero at a
  90 degree target). The starting point is the datasheet plant, which also sizes the pulses; the fit is log-parametrised and bounded.
* ``relay_test``: Astrom-Hagglund relay feedback with hysteresis around the rest position. The oscillation gives the ultimate gain and period (describing
  function: Ku = 4 d / (pi sqrt(A^2 - eps^2))) that the Ziegler-Nichols and Tyreus-Luyben rules consume, without any plant model.

    plant_hat, info = step_identification(true_plant, datasheet_plant, rng)
    ku, tu, info = relay_test(true_plant, rng)
"""

from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import numpy as np
from scipy.linalg import expm
from scipy.optimize import least_squares
from scipy.signal import lfilter, ss2tf

from tuning.linear import LinearPlant

AMP_FRAC = 0.3                       # largest test voltage as a fraction of V_max
AMP_MIN_FRAC = 0.05
TRAVEL_RAD = 0.5                     # the joint may not move further than this during the test (predicted with the datasheet plant)
PULSE_SIGNS = (1, 1, -1, -1, 1, -1, -1, 1)
REST_S = 0.05                        # rest before the test, used to remove the encoder offset


@dataclass(frozen=True)
class BenchNoise:
    """Measurement imperfection: additive Gaussian noise (in encoder counts, rms) added before quantisation."""
    sigma_lsb: float = 0.5


def _discrete_model(b: float, a: float, c: float, N: float, dt: float):
    """Exact ZOH discretisation of theta'' + a theta' + c theta = (b/N) u, output theta: numerator/denominator for ``lfilter``."""
    A = np.array([[0.0, 1.0], [-c, -a]])
    B = np.array([[0.0], [b / N]])
    M = np.zeros((3, 3))
    M[:2, :2], M[:2, 2:] = A * dt, B * dt
    E = expm(M)
    Ad, Bd = E[:2, :2], E[:2, 2:]
    num, den = ss2tf(Ad, Bd, np.array([[1.0, 0.0]]), np.zeros((1, 1)))
    return num[0], den


def respond(plant: LinearPlant, u: np.ndarray, *, b: Optional[float] = None, a: Optional[float] = None) -> np.ndarray:
    """Output angle [rad] sampled at the control period for the command sequence ``u`` [V] (latency of one sample plus ``delay_steps - 1.5`` extra)."""
    num, den = _discrete_model(plant.b if b is None else b, plant.a if a is None else a, plant.c, plant.N, plant.dt)
    extra = int(round(plant.delay_steps - 1.5))
    delayed = np.concatenate([np.zeros(1 + extra), np.clip(u, -plant.V_max, plant.V_max)])[: len(u)]
    return lfilter(num, den, delayed)


def measure(theta: np.ndarray, plant: LinearPlant, rng: np.random.Generator, noise: BenchNoise) -> np.ndarray:
    """Encoder reading: additive noise, then quantisation to the output-shaft resolution."""
    x = theta + rng.normal(0.0, noise.sigma_lsb * plant.lsb_rad, size=theta.shape)
    return np.round(x / plant.lsb_rad) * plant.lsb_rad


def pulse_command(plant: LinearPlant, plant_hint: LinearPlant, amp_frac: float = AMP_FRAC) -> Tuple[np.ndarray, float]:
    """Pulse train sized from the HINT plant (the datasheet one): each pulse lasts about three of its velocity time constants (0.05-0.5 s)."""
    tp = float(np.clip(3.0 / plant_hint.a, 0.05, 0.5))
    n = max(int(round(tp / plant.dt)), 1)
    rest = int(round(REST_S / plant.dt))
    u = np.concatenate([np.zeros(rest)] + [np.full(n, s * amp_frac * plant.V_max) for s in PULSE_SIGNS] + [np.zeros(n)])
    return u, tp


def test_amplitude(plant_like: LinearPlant, hint: LinearPlant) -> float:
    """Largest amplitude fraction (<= AMP_FRAC, >= AMP_MIN_FRAC) whose pulse train stays within TRAVEL_RAD on the HINT plant (the engineer's expectation)."""
    u, _ = pulse_command(plant_like, hint, 1.0)
    swing = float(np.max(np.abs(respond(dataclasses.replace(plant_like, b=hint.b, a=hint.a, c=hint.c), u))))
    return float(np.clip(TRAVEL_RAD / max(swing, 1e-12), AMP_MIN_FRAC, AMP_FRAC))


def step_identification(true_plant: LinearPlant, hint: LinearPlant, rng: np.random.Generator, noise: BenchNoise = BenchNoise()) -> Tuple[LinearPlant, Dict[str, float]]:
    """Run the pulse test on ``true_plant`` and fit (b, a), starting from the ``hint`` (datasheet) plant. Returns the fitted plant and a diagnostics dict."""
    amp_frac = test_amplitude(true_plant, hint)
    u, tp = pulse_command(true_plant, hint, amp_frac)
    y = measure(respond(true_plant, u), true_plant, rng, noise)
    rest = int(round(REST_S / true_plant.dt))
    y = y - float(np.mean(y[:rest]))

    # the fitting model shares the sampling, latency and gravity stiffness (known to the engineer: they come from the controller and the load
    # description), but starts from the hint's b and a, never the true ones
    fit_plant = dataclasses.replace(true_plant, b=hint.b, a=hint.a, c=hint.c)

    def resid(p):
        return respond(fit_plant, u, b=math.exp(p[0]), a=math.exp(p[1])) - y

    x0 = np.log([hint.b, hint.a])
    lo, hi = x0 - math.log(30.0), x0 + math.log(30.0)
    sol = least_squares(resid, x0, bounds=(lo, hi), x_scale=1.0, method="trf")
    b_hat, a_hat = float(math.exp(sol.x[0])), float(math.exp(sol.x[1]))
    swing = float(np.max(np.abs(y)))
    info = dict(pulse_s=tp, amp_frac=amp_frac, duration_s=len(u) * true_plant.dt, peak_rad=swing, swing_lsb=swing / true_plant.lsb_rad,
                b_ratio=b_hat / true_plant.b, a_ratio=a_hat / true_plant.a, rms_resid_lsb=float(np.sqrt(np.mean(sol.fun ** 2)) / true_plant.lsb_rad),
                at_bound=int(bool(np.any(np.isclose(sol.x, lo)) or np.any(np.isclose(sol.x, hi)))))
    return dataclasses.replace(hint, b=b_hat, a=a_hat), info


def relay_test(true_plant: LinearPlant, rng: np.random.Generator, noise: BenchNoise = BenchNoise(), duration_s: float = 4.0,
               amp_fracs: Tuple[float, ...] = (0.3, 0.6, 1.0), min_cycles: int = 6) -> Tuple[float, float, Dict[str, float]]:
    """Relay feedback about the rest position. Returns (Ku, Tu, info); raises ``ValueError`` when no usable oscillation is found.

    The relay amplitude steps up through ``amp_fracs`` x V_max until the output swing is at least 6 LSB. Hysteresis is 2 LSB (noise band). The first
    third of the run is discarded (transient); Tu is the mean interval between like switches, A the mean half peak-to-peak output of the rest."""
    n = int(round(duration_s / true_plant.dt))
    eps = 2.0 * true_plant.lsb_rad
    last = "no oscillation"
    for frac in amp_fracs:
        d = frac * true_plant.V_max
        extra = int(round(true_plant.delay_steps - 1.5))
        buf = [0.0] * (1 + extra)                                   # command pipeline (latency)
        # simulate sample by sample: the relay needs the measured output
        A = np.array([[0.0, 1.0], [-true_plant.c, -true_plant.a]])
        Bv = np.array([0.0, true_plant.b / true_plant.N])
        M = np.zeros((3, 3))
        M[:2, :2], M[:2, 2] = A * true_plant.dt, Bv * true_plant.dt
        E = expm(M)
        Ad, Bd = E[:2, :2], E[:2, 2]
        x = np.zeros(2)
        state = 1.0
        ys = np.empty(n)
        sw = []                                                      # (index, new state)
        noise_draw = rng.normal(0.0, noise.sigma_lsb * true_plant.lsb_rad, size=n)
        for k in range(n):
            ys[k] = round((x[0] + noise_draw[k]) / true_plant.lsb_rad) * true_plant.lsb_rad
            if state > 0 and ys[k] > eps:
                state = -1.0
                sw.append((k, state))
            elif state < 0 and ys[k] < -eps:
                state = 1.0
                sw.append((k, state))
            buf.append(state * d)
            x = Ad @ x + Bd * float(np.clip(buf.pop(0), -true_plant.V_max, true_plant.V_max))
        sw_late = [s for s in sw if s[0] >= n // 3]
        pos = [i for i, st in sw_late if st < 0]                    # like switches (to -d)
        if len(pos) < min_cycles + 1:
            last = f"only {max(len(pos) - 1, 0)} cycles at {frac:g} V_max"
            continue
        tu = float(np.mean(np.diff(pos))) * true_plant.dt
        seg = ys[n // 3:]
        amp = 0.5 * float(np.mean(np.sort(seg)[-max(len(seg) // 50, 1):]) - np.mean(np.sort(seg)[:max(len(seg) // 50, 1)]))
        if amp < 6.0 * true_plant.lsb_rad or amp <= eps:
            last = f"swing {amp / true_plant.lsb_rad:.1f} LSB at {frac:g} V_max"
            continue
        ku = 4.0 * d / (math.pi * math.sqrt(amp ** 2 - eps ** 2))
        return float(ku), tu, dict(amp_frac=frac, cycles=len(pos) - 1, amp_lsb=amp / true_plant.lsb_rad, tu_s=tu)
    raise ValueError(f"relay test failed: {last}")
