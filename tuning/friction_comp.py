"""Experiment B5: opt-in half-strength friction compensation (simulation only, PRE-VALIDATION).

Free-inertia loads, universal-law gains (datasheet plant, never changed by friction), judged in the full twin WITH 1 degree backlash, 2 extra samples of delay
and 1 count rms noise. ``none`` is the PID alone; ``compensated`` adds ``controllers.feedforward.FrictionCompensation`` with half the voltage of the DECLARED friction
(accuracy limit as linear zone). The declared friction is the true fraction of stall torque times an estimation factor (0.5, 1, 2), converted with the DATASHEET
motor constants. A guard case declares 5 % friction when there is none.

    python -m tuning.friction_comp --first-seed 7000 --n 100 --out results/friction_comp_b5
"""

from __future__ import annotations

import argparse
import copy
import csv
import math
import pathlib
import sys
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

LEVELS = (0.05, 0.10, 0.20)              # true friction, share of the true stall torque
FACTORS = (0.5, 1.0, 2.0)                # declared / true
GUARD = (0.0, 0.05)                      # (true level, declared level) when there is no friction at all
METHODS = ("none", "compensated")
FREE = ("ratio0", "ratio1", "ratio4")
CASES = tuple((lv, lv * f) for lv in LEVELS for f in FACTORS) + (GUARD,)


def simulate(true_cfg: dict, load, gains, level: float, ff, seed: int) -> Dict[str, float]:
    cfg = copy.deepcopy(true_cfg)
    cfg["gearbox"]["backlash_deg"] = stress.BACKLASH_DEG
    joint = Joint(JointParams(payload_mass_kg=load.payload_nominal_kg, arm_length_m=load.arm_length_m, tau_coulomb=level * stress.stall_torque_out(cfg)))
    tw = build_twin_from_config(cfg, *gains, joint=joint, feedforward=ff, delay_steps=stress.EXTRA_DELAY, noise_counts=stress.NOISE_COUNTS, seed=seed)
    n = int(round(cfg["simulation"]["run_duration_s"] / tw.dt))
    log = tw.run(math.radians(stress.TARGET_DEG), n)
    y = np.degrees(log["theta_out"])
    v = log["V_cmd"][-n // 10:]
    return dict(overshoot=float(overshoot_pct(y, stress.TARGET_DEG)), settle=float(settling_time(log["t"], y, stress.TARGET_DEG)),
                sse=float(np.mean(np.abs(y[-n // 10:] - stress.TARGET_DEG))), chatter=float(np.mean(np.abs(np.diff(v))) / cfg["supply"]["V_rated"]))


def compensator(est_cfg: dict, load, declared_level: float):
    """The compensation an engineer would build from the datasheet: declared friction torque and torque-per-volt, both from the DATASHEET model."""
    tau = declared_level * stress.stall_torque_out(est_cfg)
    tpv = stress.stall_torque_out(est_cfg) / est_cfg["supply"]["V_rated"]
    return FrictionCompensation(friction_compensation_volts(tau, tpv), math.radians(load.accuracy_deg))


def evaluate(first_seed: int, n: int, cases=CASES) -> List[dict]:
    params, _ = universal.load_fitted()
    rows = []
    done = 0
    for seed, fam, true_cfg, est_cfg, load in benchmark.universal_cases(first_seed, n, families=FREE):
        if est_cfg is None:
            continue
        gains = universal.universal_gains(benchmark.linear_plant(est_cfg, load), load, params)
        base_cache: Dict[float, Dict[str, float]] = {}
        for level, declared in cases:
            if level not in base_cache:
                base_cache[level] = simulate(true_cfg, load, gains, level, None, seed)
            for name in METHODS:
                m = base_cache[level] if name == "none" else simulate(true_cfg, load, gains, level, compensator(est_cfg, load, declared), seed)
                rows.append(dict(seed=seed, family=fam, level=f"{level:g}/{declared:g}", true_level=level, declared_level=declared, method=name, meets=int(stress.meets(m, load)), **m))
        done += 1
        if done % 40 == 0:
            print(f"  {done} cases", flush=True)
    return rows


def primary(rows: List[dict]) -> dict:
    """PRE-SPECIFIED: compensated minus none, share meeting the spec, pooled over the nine friction/estimate cases (the guard case is excluded)."""
    return compare([r for r in rows if r["true_level"] > 0], "compensated", "none")


def render(rows: List[dict], meta: dict) -> str:
    q = primary(rows)
    L = ["# Experiment B5: half-strength friction compensation (simulation only, pre-validation)", "",
         f"{meta['cases']} free-inertia cases = {meta['motors']} held-out synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x inertia ratios 0/1/4; full twin with backlash, delay and noise.", "",
         "## Primary (pre-specified): compensated minus none, share meeting the spec over true friction 5/10/20 % x declared/true 0.5/1/2 (motors as the unit)", "",
         "| motors | case-level pairs | difference [95 % CI] | sign-flip p |", "|---|---|---|---|",
         f"| {q['n_motors']} | {q['n_cases']} | {q['diff'] * 100:+.1f} pp [{q['lo'] * 100:+.1f}, {q['hi'] * 100:+.1f}] | {q['p']:.3g} |", "",
         "## Per case (descriptive; the last row pair is the guard: friction declared but none present)", "",
         "| true friction | declared | method | cases | meets spec [Wilson 95 %] | 90th pct overshoot % | 90th pct chatter (of V_max) |", "|---|---|---|---|---|---|---|"]
    for level, declared in CASES:
        for m in METHODS:
            rs = [r for r in rows if r["true_level"] == level and r["declared_level"] == declared and r["method"] == m]
            if not rs:
                continue
            k, n = sum(r["meets"] for r in rs), len(rs)
            lo, hi = benchmark.wilson(k, n)
            L.append(f"| {level:g} | {declared:g} | {m} | {n} | {k / n * 100:.0f} % [{lo * 100:.0f}, {hi * 100:.0f}] | {np.percentile([r['overshoot'] for r in rs], 90):.2f} | {np.percentile([r['chatter'] for r in rs], 90):.4f} |")
    L += ["", "Not covered: true stiction, velocity-dependent (Stribeck) friction, gravity loads, real hardware. The smooth friction model makes compensation easier than it will be on a real joint."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.first_seed < 7000:
        print("note: seeds below 7000 are training/development motors; the pre-specified held-out set is 7000-7099", file=sys.stderr)
    rows = evaluate(a.first_seed, a.n)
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
