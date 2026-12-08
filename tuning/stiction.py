"""Experiment B6: the friction results of B3-B5 re-measured with a stick-slip model (simulation only, PRE-VALIDATION).

B3, B4 and B5 used the twin's smooth friction ``tau_c tanh(omega / eps)``, evaluated once per step. It is zero at zero speed, so it cannot hold a joint at rest and
the joint creeps onto the target. For a PD loop the true steady-state error under Coulomb friction is tau_c / (Kp x output torque per volt); on training motors
the smooth model showed about 1/15 of it, the stick-slip model here (``StictionMotor``, Karnopp-style) reproduces it.

Part 1 (free-inertia loads; backlash, delay and noise as B5): ``none`` (universal law, PD), ``integral`` (the law's friction branch, removed after B4),
``comp_half`` (what ``auto_tune`` offered after B5) and ``comp_full`` (full declared friction). Sliding friction 5 / 10 / 20 % of stall torque, declared / true
0.5 / 1 / 2, and guard cases that declare 5 / 10 / 20 % when there is none.
Part 2: B3's ``friction`` and ``all`` conditions again at 5 % with stick-slip, all four load families, the four B3 methods.

    python -m tuning.stiction --first-seed 8000 --n 100 --out results/stick_slip_b6
"""

from __future__ import annotations

import argparse
import copy
import csv
import dataclasses
import math
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from controllers.feedforward import FrictionCompensation, friction_compensation_volts  # noqa: E402
from models.factory import build_twin_from_config  # noqa: E402
from models.joint import Joint, JointParams  # noqa: E402
from simulation.metrics import overshoot_pct, settling_time  # noqa: E402
from tuning import benchmark, stress, universal  # noqa: E402
from tuning.friction_rule import compare  # noqa: E402

BREAKAWAY = 1.5                          # breakaway torque / sliding friction torque (ASSUMED; fixed before any held-out run; 1.0 is the sensitivity run)
LEVELS = (0.05, 0.10, 0.20)              # sliding friction, share of the true stall torque
FACTORS = (0.5, 1.0, 2.0)                # declared / true
GUARD_DECLARED = (0.05, 0.10, 0.20)      # declared when there is no friction at all
FREE = ("ratio0", "ratio1", "ratio4")
METHODS = ("none", "integral", "comp_half", "comp_full")
FRACTIONS = {"comp_half": 0.5, "comp_full": 1.0}
CASES = tuple((lv, lv * f) for lv in LEVELS for f in FACTORS) + tuple((0.0, d) for d in GUARD_DECLARED)
STRESS_CONDITIONS = ("friction", "all")


class StictionMotor:
    """Wraps a ``DCMotor`` (L = 0) with stick-slip friction at the motor shaft; the joint model must then carry no Coulomb term of its own.

    Stuck (zero speed): stays put while |motor torque - load torque| <= breakaway. Sliding: the sliding friction opposes the motion. A speed that changes sign
    within a step is set to zero, and the next step decides whether it sticks."""

    def __init__(self, motor, sliding_Nm: float, breakaway_Nm: float):
        if motor.p.L != 0.0:
            raise ValueError("StictionMotor assumes L = 0")
        self.motor, self.p = motor, motor.p
        self.sliding, self.breakaway = float(sliding_Nm), float(breakaway_Nm)

    def current(self, state, V):
        return self.motor.current(state, V)

    def step(self, state, dt: float, V: float, tau_load: float):
        omega = float(state[1])
        if omega == 0.0:
            drive = self.p.Kt * self.current(state, V) - tau_load
            if abs(drive) <= self.breakaway:
                return np.array([state[0], 0.0, state[2]])
            direction = math.copysign(1.0, drive)
        else:
            direction = math.copysign(1.0, omega)
        new = self.motor.step(state, dt, V, tau_load + direction * self.sliding)
        if new[1] * direction <= 0.0:
            new = np.array([new[0], 0.0, new[2] if omega != 0.0 else state[2]])
        return new


def simulate(true_cfg: dict, load, gains, level: float, ff, seed: int, breakaway: float = BREAKAWAY, extras: bool = True) -> Dict[str, float]:
    """One 90 degree step in the full twin with stick-slip joint friction ``level`` x stall torque; ``extras`` adds B3/B5's backlash, delay and noise."""
    cfg = copy.deepcopy(true_cfg)
    cfg["gearbox"]["backlash_deg"] = stress.BACKLASH_DEG if extras else 0.0
    joint = Joint(JointParams(payload_mass_kg=load.payload_nominal_kg, arm_length_m=load.arm_length_m, arm_mass_kg=load.arm_mass_kg, gravity_on=load.gravity))
    tw = build_twin_from_config(cfg, *gains, joint=joint, feedforward=ff, delay_steps=stress.EXTRA_DELAY if extras else 0,
                                noise_counts=stress.NOISE_COUNTS if extras else 0.0, seed=seed)
    if level > 0.0:
        sliding = tw.gearbox.reflect_load_torque_to_motor(level * stress.stall_torque_out(cfg))
        tw.motor = StictionMotor(tw.motor, sliding, breakaway * sliding)
    n = int(round(cfg["simulation"]["run_duration_s"] / tw.dt))
    log = tw.run(math.radians(stress.TARGET_DEG), n)
    y = np.degrees(log["theta_out"])
    v = log["V_cmd"][-n // 10:]
    tail = y[-n // 5:]
    return dict(overshoot=float(overshoot_pct(y, stress.TARGET_DEG)), settle=float(settling_time(log["t"], y, stress.TARGET_DEG)),
                sse=float(np.mean(np.abs(y[-n // 10:] - stress.TARGET_DEG))), chatter=float(np.mean(np.abs(np.diff(v))) / cfg["supply"]["V_rated"]),
                swing=float(tail.max() - tail.min()))


def compensator(est_cfg: dict, load, declared_level: float, fraction: float):
    """Compensation built as an engineer would: declared friction torque and torque-per-volt from the DATASHEET model."""
    stall = stress.stall_torque_out(est_cfg)
    volts = friction_compensation_volts(declared_level * stall, stall / est_cfg["supply"]["V_rated"], fraction)
    return FrictionCompensation(volts, math.radians(load.accuracy_deg))


def _row(part: str, seed: int, fam: str, level: str, true_level: float, declared: float, method: str, m: dict, load) -> dict:
    return dict(part=part, seed=seed, family=fam, level=level, true_level=true_level, declared_level=declared, method=method,
                meets=int(stress.meets(m, load)), hunting=int(m["swing"] > load.accuracy_deg), **m)


def _case_rows(job) -> List[dict]:
    (seed, fam, true_cfg, est_cfg, load), cases, breakaway, part2 = job
    params, _ = universal.load_fitted()
    plant = benchmark.linear_plant(est_cfg, load)
    rows: List[dict] = []
    if fam in FREE:
        pd = universal.universal_gains(plant, load, params)
        pi = universal.universal_gains(plant, dataclasses.replace(load, coulomb=1.0), params, integral_on_friction=True)
        cache: Dict[tuple, dict] = {}
        for level, declared in cases:
            for name in METHODS:
                if name in ("none", "integral"):                       # these do not depend on the declared value
                    if (level, name) not in cache:
                        cache[(level, name)] = simulate(true_cfg, load, pd if name == "none" else pi, level, None, seed, breakaway)
                    m = cache[(level, name)]
                else:
                    m = simulate(true_cfg, load, pd, level, compensator(est_cfg, load, declared, FRACTIONS[name]), seed, breakaway)
                rows.append(_row("remedy", seed, fam, f"{level:g}/{declared:g}", level, declared, name, m, load))
    if part2:
        level = stress.FRICTION_FRAC
        gains = stress.gains_for_methods(est_cfg, load, level * stress.stall_torque_out(true_cfg), params)
        for cond in STRESS_CONDITIONS:
            for name, g in gains.items():
                if g is None:
                    rows.append(dict(part="stress", seed=seed, family=fam, level=cond, true_level=level, declared_level=level, method=name, meets=0, hunting=0,
                                     overshoot=float("nan"), settle=float("nan"), sse=float("nan"), chatter=float("nan"), swing=float("nan")))
                    continue
                m = simulate(true_cfg, load, g, level, None, seed, breakaway, extras=cond == "all")
                rows.append(_row("stress", seed, fam, cond, level, level, name, m, load))
    return rows


def evaluate(first_seed: int, n: int, cases=CASES, breakaway: float = BREAKAWAY, part2: bool = True, jobs: int = 1) -> List[dict]:
    families = benchmark.FAMILIES if part2 else FREE
    work = [(c, cases, breakaway, part2) for c in benchmark.universal_cases(first_seed, n, families=families) if c[3] is not None]
    if jobs <= 1:
        return [r for job in work for r in _case_rows(job)]
    rows: List[dict] = []
    with ProcessPoolExecutor(jobs) as pool:
        for k, rs in enumerate(pool.map(_case_rows, work), 1):
            rows.extend(rs)
            if k % 50 == 0:
                print(f"  {k}/{len(work)} cases", flush=True)
    return rows


PRIMARY = (("comp_half", "none"), ("integral", "none"), ("comp_full", "comp_half"))


def primary(rows: List[dict]) -> List[dict]:
    """PRE-SPECIFIED: three differences in the share meeting the spec over the nine friction/estimate cases (guards excluded), motors as the unit, Holm."""
    rs = [r for r in rows if r["part"] == "remedy" and r["true_level"] > 0]
    out = [dict(compare(rs, a, b), a=a, b=b) for a, b in PRIMARY]
    for q, h in zip(out, benchmark.holm([q["p"] for q in out])):
        q["p_holm"] = h
    return out


def guards(rows: List[dict]) -> List[dict]:
    """PRE-SPECIFIED secondary: each remedy minus ``none`` when friction is declared but absent, per declared level."""
    out = []
    for d in GUARD_DECLARED:
        rs = [r for r in rows if r["part"] == "remedy" and r["true_level"] == 0 and r["declared_level"] == d]
        if rs:
            out += [dict(compare(rs, name, "none"), a=name, declared=d) for name in METHODS[1:]]
    return out


def decide(rows: List[dict]) -> dict:
    """The rules fixed before the held-out run (paper/decision_log.md, B6)."""
    half, integ, full_vs_half = primary(rows)
    full = compare([r for r in rows if r["part"] == "remedy" and r["true_level"] > 0], "comp_full", "none")
    guard = next((g for g in guards(rows) if g["a"] == "comp_full" and g["declared"] == 0.05), None)
    use_full = full_vs_half["lo"] > 0 and guard is not None and guard["diff"] >= -0.10
    return dict(restore_integral_branch=bool(integ["lo"] > 0),
                offer_compensation=bool(half["lo"] > 0 or full["lo"] > 0),
                compensation_fraction=1.0 if use_full else 0.5)


def render(rows: List[dict], meta: dict) -> str:
    L = ["# Experiment B6: friction with stick-slip (simulation only, pre-validation)", "",
         f"{meta['motors']} held-out synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}); breakaway = {meta['breakaway']:g} x sliding friction.", "",
         "## Primary (pre-specified): share meeting the spec over sliding friction 5/10/20 % x declared/true 0.5/1/2, free-inertia loads (motors as the unit)", "",
         "| comparison | motors | difference [95 % CI] | sign-flip p | Holm p |", "|---|---|---|---|---|"]
    L += [f"| {q['a']} - {q['b']} | {q['n_motors']} | {q['diff'] * 100:+.1f} pp [{q['lo'] * 100:+.1f}, {q['hi'] * 100:+.1f}] | {q['p']:.3g} | {q['p_holm']:.3g} |" for q in primary(rows)]
    L += ["", "## Secondary (pre-specified): friction declared but absent, remedy minus none", "", "| declared | remedy | difference [95 % CI] |", "|---|---|---|"]
    L += [f"| {g['declared']:g} | {g['a']} | {g['diff'] * 100:+.1f} pp [{g['lo'] * 100:+.1f}, {g['hi'] * 100:+.1f}] |" for g in guards(rows)]
    L += ["", f"Pre-set rules give: {decide(rows)}", "", "## Per case (descriptive)", "",
          "| sliding friction | declared | method | cases | meets spec [Wilson 95 %] | still moving at the end | median final error deg | 90th pct chatter (of V_max) |", "|---|---|---|---|---|---|---|---|"]

    def table(rs):
        k, n = sum(r["meets"] for r in rs), len(rs)
        lo, hi = benchmark.wilson(k, n)
        return f"{n} | {k / n * 100:.0f} % [{lo * 100:.0f}, {hi * 100:.0f}] | {np.mean([r['hunting'] for r in rs]) * 100:.0f} % | {np.nanmedian([r['sse'] for r in rs]):.3f} |"

    for level, declared in CASES:
        for m in METHODS:
            rs = [r for r in rows if r["part"] == "remedy" and r["true_level"] == level and r["declared_level"] == declared and r["method"] == m]
            if rs:
                L.append(f"| {level:g} | {declared:g} | {m} | {table(rs)} {np.percentile([r['chatter'] for r in rs], 90):.4f} |")
    stress_rows = [r for r in rows if r["part"] == "stress"]
    if stress_rows:
        L += ["", "## B3 again with stick-slip friction at 5 % (descriptive)", "",
              "| condition | loads | method | cases | meets spec [Wilson 95 %] | still moving at the end | median final error deg |", "|---|---|---|---|---|---|---|"]
        for cond in STRESS_CONDITIONS:
            for group, fams in (("all loads", FREE + ("gravity2",)), ("free-inertia", FREE), ("gravity arm", ("gravity2",))):
                for m in stress.METHODS:
                    rs = [r for r in stress_rows if r["level"] == cond and r["family"] in fams and r["method"] == m]
                    if rs:
                        L.append(f"| {cond} | {group} | {m} | {table(rs)}")
    L += ["", "Not covered: velocity-dependent (Stribeck) friction, position-dependent friction, compensation on gravity loads, real hardware."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--breakaway", type=float, default=BREAKAWAY)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--no-stress", action="store_true", help="part 1 only")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.first_seed < 8000:
        print("note: seeds below 8000 are training/development motors; the pre-specified held-out set is 8000-8099", file=sys.stderr)
    rows = evaluate(a.first_seed, a.n, breakaway=a.breakaway, part2=not a.no_stress, jobs=a.jobs)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "per_case.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    md = render(rows, dict(motors=a.n, first_seed=a.first_seed, breakaway=a.breakaway))
    (out / "summary.md").write_text(md, encoding="utf-8", newline="\n")
    print(md.encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
