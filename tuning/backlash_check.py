"""Model check: gear play. DEVELOPMENT diagnostic on training motors, not a confirmatory experiment (simulation only, PRE-VALIDATION).

Two questions about every result that was run with backlash on:

1. Is the twin's kinematic play (``models.gearbox.Backlash``: the joint simply stays put inside the gap, the motor keeps feeling the load inertia) a fair stand-in
   for two masses with a gap? ``TwoMassMotor`` integrates rotor and load separately with a stiff, damped, push-only contact; in the gap the load coasts.
2. What changes if the encoder sits on the MOTOR shaft instead of the output shaft? The project assumes the output shaft; the datasheet's "base motor CPR
   13 x 4 = 52" (9360 = 52 x 180) points to the motor shaft. This must be checked on the physical motor.

Hand calculation for (2): the encoder then sees the gear train, not the joint. After an approach from one side the joint trails the gear train by half the play, and
no gain can see or remove that: final joint error = half the play + the loop's own error.

    python -m tuning.backlash_check --first-seed 1000 --n 24 --out results/backlash_check
"""

from __future__ import annotations

import argparse
import csv
import math
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from models.factory import build_twin_from_config  # noqa: E402
from models.gearbox import Backlash  # noqa: E402
from models.joint import Joint, JointParams  # noqa: E402
from simulation.metrics import overshoot_pct, settling_time  # noqa: E402
from tuning import benchmark, published, stress, universal  # noqa: E402

FAMILIES = ("ratio1", "ratio4")          # a massless load (ratio0) has no motion of its own to check
PLAY_DEG = 1.0                           # the play used in B3 and B5-B7
PENETRATION_DEG = 0.05                   # contact compression at stall torque (ASSUMED stiffness)
CONTACT_ZETA = 0.5                       # contact damping ratio (ASSUMED)
METHODS = ("universal", "tyreus_luyben")
VARIANTS = (("kinematic", "output"), ("two_mass", "output"), ("kinematic", "motor"), ("two_mass", "motor"))


class TwoMassMotor:
    """A ``DCMotor`` (L = 0, rotor inertia only) driving a separate load inertia through a gap. Angles of the load and the contact are at the output shaft."""

    def __init__(self, motor, ratio: float, load_inertia: float, play_rad: float, stiffness: float, damping: float):
        if motor.p.L != 0.0:
            raise ValueError("TwoMassMotor assumes L = 0")
        self.motor, self.p = motor, motor.p
        self.ratio, self.J, self.half = float(ratio), float(load_inertia), 0.5 * float(play_rad)
        self.k, self.c = float(stiffness), float(damping)
        self.theta, self.omega = 0.0, 0.0                 # load
        reduced = 1.0 / (1.0 / self.J + 1.0 / (self.p.Jm * self.ratio ** 2))
        self.contact_rad_s = math.sqrt(self.k / reduced)

    def contact_torque(self, theta_m: float, omega_m: float, theta: float, omega: float) -> float:
        """Torque on the load; the teeth only push, never pull."""
        gap = theta_m / self.ratio - theta
        rate = omega_m / self.ratio - omega
        if gap > self.half:
            return max(0.0, self.k * (gap - self.half) + self.c * rate)
        if gap < -self.half:
            return min(0.0, self.k * (gap + self.half) + self.c * rate)
        return 0.0

    def current(self, state, V):
        return self.motor.current(state, V)

    def step(self, state, dt: float, V: float, tau_load: float):
        """Semi-implicit Euler sub-steps; ``tau_load`` (motor side) is applied to the rotor."""
        p = self.p
        n = max(1, int(math.ceil(dt * max(self.contact_rad_s, (p.Kt * p.Ke / p.R + p.Bm) / p.Jm) * 20.0)))
        h = dt / n
        omega_m, theta_m = float(state[1]), float(state[2])
        theta, omega = self.theta, self.omega
        damping_m = p.Kt * p.Ke / p.R + p.Bm
        for _ in range(n):
            tau = self.contact_torque(theta_m, omega_m, theta, omega)
            omega_m += h * (p.Kt * V / p.R - damping_m * omega_m - tau_load - tau / self.ratio) / p.Jm
            omega += h * tau / self.J
            theta_m += h * omega_m
            theta += h * omega
        self.theta, self.omega = theta, omega
        return np.array([state[0], omega_m, theta_m])


class _LoadSide:
    """Gives the twin the load angle through the interface of ``Backlash``."""

    def __init__(self, motor: TwoMassMotor):
        self.motor = motor

    @property
    def position(self) -> float:
        return self.motor.theta

    def reset(self):
        self.motor.theta, self.motor.omega = 0.0, 0.0

    def update(self, gear_position_rad: float) -> float:
        return self.motor.theta


def build(cfg: dict, load, gains, play_deg: float, model: str, encoder: str, *, seed: int = 0, delay_steps: int = 0, noise_counts: float = 0.0,
          penetration_deg: float = PENETRATION_DEG, zeta: float = CONTACT_ZETA):
    """A twin of a free-inertia load with ``play_deg`` of gear play, modelled ``kinematic`` or ``two_mass``, with the encoder on the ``output`` or ``motor`` shaft."""
    inertia = load.payload_nominal_kg * load.arm_length_m ** 2
    play = math.radians(play_deg)
    joint = Joint(JointParams(payload_mass_kg=load.payload_nominal_kg, arm_length_m=load.arm_length_m)) if model == "kinematic" else Joint(JointParams())
    tw = build_twin_from_config(cfg, *gains, joint=joint, delay_steps=delay_steps, noise_counts=noise_counts, seed=seed)
    if model == "kinematic":
        tw.backlash = Backlash(play) if play > 0.0 else None
    else:
        reduced = 1.0 / (1.0 / inertia + 1.0 / (tw.motor.p.Jm * tw.gearbox.p.ratio ** 2))
        stiffness = stress.stall_torque_out(cfg) / math.radians(penetration_deg)
        two = TwoMassMotor(tw.motor, tw.gearbox.p.ratio, inertia, play, stiffness, 2.0 * zeta * math.sqrt(stiffness * reduced))
        tw.motor, tw.backlash = two, _LoadSide(two)
    if encoder == "motor":
        read = tw.encoder.read
        tw.encoder.read = lambda _joint_angle: read(tw.gearbox.output_position(tw.state.motor_state[2]))
    return tw


def simulate(cfg: dict, load, gains, play_deg: float, model: str, encoder: str, **kw) -> Dict[str, float]:
    tw = build(cfg, load, gains, play_deg, model, encoder, **kw)
    n = int(round(cfg["simulation"]["run_duration_s"] / tw.dt))
    log = tw.run(math.radians(stress.TARGET_DEG), n)
    y = np.degrees(log["theta_out"])
    tail = y[-n // 5:]
    return dict(overshoot=float(overshoot_pct(y, stress.TARGET_DEG)), settle=float(settling_time(log["t"], y, stress.TARGET_DEG)),
                sse=float(np.mean(np.abs(y[-n // 10:] - stress.TARGET_DEG))), swing=float(tail.max() - tail.min()))


def _case_rows(job) -> List[dict]:
    seed, fam, true_cfg, est_cfg, load = job
    params, _ = universal.load_fitted()
    plant = benchmark.linear_plant(est_cfg, load)
    gains = {"universal": universal.universal_gains(plant, load, params), "tyreus_luyben": published.gains_for("tyreus_luyben", plant, load)}
    rows = []
    for method, g in gains.items():
        for play in (0.0, PLAY_DEG):
            for model, encoder in VARIANTS:
                m = simulate(true_cfg, load, g, play, model, encoder, seed=seed, delay_steps=stress.EXTRA_DELAY, noise_counts=stress.NOISE_COUNTS)
                rows.append(dict(seed=seed, family=fam, method=method, play_deg=play, model=model, encoder=encoder, meets=int(stress.meets(m, load)),
                                 moving=int(m["swing"] > load.accuracy_deg), **m))
    return rows


def evaluate(first_seed: int, n: int, jobs: int = 1) -> List[dict]:
    work = [c for c in benchmark.universal_cases(first_seed, n, families=FAMILIES) if c[3] is not None]
    if jobs <= 1:
        return [r for job in work for r in _case_rows(job)]
    with ProcessPoolExecutor(jobs) as pool:
        return [r for rs in pool.map(_case_rows, work) for r in rs]


def render(rows: List[dict], meta: dict) -> str:
    L = ["# Model check: gear play (DEVELOPMENT diagnostic on training motors, simulation only, pre-validation)", "",
         f"{meta['cases']} cases = {meta['motors']} TRAINING motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x inertia ratios 1 and 4; delay and noise as B3. "
         "Not pre-specified, not held out: it says whether the model matters, not how well a tuner does.", "",
         "| method | play deg | play model | encoder on | meets spec | still moving at the end | median final error deg | median overshoot % |", "|---|---|---|---|---|---|---|---|"]
    for method in METHODS:
        for play in (0.0, PLAY_DEG):
            for model, encoder in VARIANTS:
                rs = [r for r in rows if r["method"] == method and r["play_deg"] == play and r["model"] == model and r["encoder"] == encoder]
                if rs:
                    L.append(f"| {method} | {play:g} | {model} | {encoder} | {np.mean([r['meets'] for r in rs]) * 100:.0f} % | {np.mean([r['moving'] for r in rs]) * 100:.0f} % | "
                             f"{np.median([r['sse'] for r in rs]):.3f} | {np.median([r['overshoot'] for r in rs]):.2f} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-seed", type=int, default=1000)
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    rows = evaluate(a.first_seed, a.n, jobs=a.jobs)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "per_case.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    md = render(rows, dict(cases=len({(r["seed"], r["family"]) for r in rows}), motors=a.n, first_seed=a.first_seed))
    (out / "summary.md").write_text(md, encoding="utf-8", newline="\n")
    print(md.encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
