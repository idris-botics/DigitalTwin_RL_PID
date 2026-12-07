"""Experiment B4: should the universal law add integral action for declared Coulomb friction? (simulation only, PRE-VALIDATION).

B3 found that the law's friction branch (integral action whenever Coulomb friction is declared) hurts at 5 % friction. B4 compares, on free-inertia loads and over a
range of friction sizes: ``undeclared`` (never integral action), ``always`` (the law as it is when friction is declared) and ``conditional``
(``universal.universal_gains_v2``: integral action only when the predicted friction error exceeds the accuracy limit). Gains come from the datasheet plant, the declared
friction is the stated fraction of the DATASHEET stall torque, the joint's true friction is the same fraction of the TRUE stall torque; runs are in the full twin.

    python -m tuning.friction_rule --first-seed 6000 --n 100 --out results/friction_b4
"""

from __future__ import annotations

import argparse
import copy
import csv
import dataclasses
import math
import pathlib
import statistics
import sys
from typing import Dict, List

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from models.factory import build_twin_from_config  # noqa: E402
from models.joint import Joint, JointParams  # noqa: E402
from simulation.metrics import overshoot_pct, settling_time  # noqa: E402
from tuning import benchmark, stress, universal  # noqa: E402

LEVELS = (0.0, 0.02, 0.05, 0.10, 0.20)
METHODS = ("undeclared", "always", "conditional")
FREE = ("ratio0", "ratio1", "ratio4")


def gains(est_cfg: dict, load, level: float, params) -> Dict[str, tuple]:
    plant = benchmark.linear_plant(est_cfg, load)
    tau = level * stress.stall_torque_out(est_cfg)
    declared = dataclasses.replace(load, coulomb=tau)
    tpv = stress.stall_torque_out(est_cfg) / est_cfg["supply"]["V_rated"]
    return {"undeclared": universal.universal_gains(plant, load, params), "always": universal.universal_gains(plant, declared, params, integral_on_friction=True),
            "conditional": universal.universal_gains_v2(plant, declared, params, tpv)}


def simulate(true_cfg: dict, load, g, level: float) -> Dict[str, float]:
    cfg = copy.deepcopy(true_cfg)
    joint = Joint(JointParams(payload_mass_kg=load.payload_nominal_kg, arm_length_m=load.arm_length_m, arm_mass_kg=load.arm_mass_kg, gravity_on=load.gravity,
                              tau_coulomb=level * stress.stall_torque_out(cfg)))
    tw = build_twin_from_config(cfg, *g, joint=joint)
    n = int(round(cfg["simulation"]["run_duration_s"] / tw.dt))
    log = tw.run(math.radians(stress.TARGET_DEG), n)
    y = np.degrees(log["theta_out"])
    return dict(overshoot=float(overshoot_pct(y, stress.TARGET_DEG)), settle=float(settling_time(log["t"], y, stress.TARGET_DEG)),
                sse=float(np.mean(np.abs(y[-n // 10:] - stress.TARGET_DEG))))


def evaluate(first_seed: int, n: int, levels=LEVELS) -> List[dict]:
    params, _ = universal.load_fitted()
    rows = []
    done = 0
    for seed, fam, true_cfg, est_cfg, load in benchmark.universal_cases(first_seed, n, families=FREE):
        if est_cfg is None:
            continue
        for level in levels:
            g = gains(est_cfg, load, level, params)
            cache: Dict[tuple, Dict[str, float]] = {}
            for name in METHODS:
                k = tuple(g[name])
                if k not in cache:
                    cache[k] = simulate(true_cfg, load, k, level)
                m = cache[k]
                rows.append(dict(seed=seed, family=fam, level=level, method=name, meets=int(stress.meets(m, load)), Kp=k[0], Ki=k[1], Kd=k[2], **m))
        done += 1
        if done % 40 == 0:
            print(f"  {done} cases", flush=True)
    return rows


def compare(rows: List[dict], a: str, b: str, levels=None) -> dict:
    """Spec-met share of ``a`` minus ``b`` pooled over friction levels, paired per (motor, family, level); interval and p by bootstrap / sign-flip over MOTORS."""
    key = lambda r: (r["seed"], r["family"], r["level"])
    pick = lambda m: {key(r): r["meets"] for r in rows if r["method"] == m and (levels is None or r["level"] in levels)}
    ra, rb = pick(a), pick(b)
    common = sorted(set(ra) & set(rb))
    motors = sorted({k[0] for k in common})
    d = np.array([np.mean([ra[k] - rb[k] for k in common if k[0] == s]) for s in motors])
    rng = np.random.default_rng(0)
    boots = d[rng.integers(0, len(d), (4000, len(d)))].mean(axis=1)
    flips = (rng.choice((-1.0, 1.0), (20000, len(d))) * d).mean(axis=1)
    p = float((np.sum(np.abs(flips) >= abs(d.mean()) - 1e-12) + 1) / (len(flips) + 1))
    return dict(n_motors=len(motors), n_cases=len(common), diff=float(d.mean()), lo=float(np.percentile(boots, 2.5)), hi=float(np.percentile(boots, 97.5)), p=p)


CONFIRM_LEVELS = (0.02, 0.10, 0.20)          # 0.05 was already tested in B3


def primary(rows: List[dict]) -> List[dict]:
    """PRE-SPECIFIED: removing the friction branch (``undeclared``) minus the law as it was (``always``), pooled over ``CONFIRM_LEVELS``."""
    return [dict(compare(rows, "undeclared", "always", CONFIRM_LEVELS), a="undeclared", b="always")]


def render(rows: List[dict], meta: dict) -> str:
    L = ["# Experiment B4: integral action for declared friction (simulation only, pre-validation)", "",
         f"{meta['cases']} free-inertia cases = {meta['motors']} held-out synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x inertia ratios 0/1/4, at friction levels {list(LEVELS)} of stall torque; full twin.", "",
         "## Primary (pre-specified): share meeting the spec, never-integral minus always-integral for declared friction, pooled over friction 2/10/20 %; motors are the unit (sign-flip p)", "",
         "| comparison | motors | cases x levels | difference [95 % CI] | p |", "|---|---|---|---|---|"]
    for q in primary(rows):
        L.append(f"| {q['a']} - {q['b']} | {q['n_motors']} | {q['n_cases']} | {q['diff'] * 100:+.1f} pp [{q['lo'] * 100:+.1f}, {q['hi'] * 100:+.1f}] | {q['p']:.3g} |")
    L += ["", "## Per friction level (descriptive)", "", "| friction | method | cases | meets spec [Wilson 95 %] | share with integral action | median overshoot % | median final error deg |", "|---|---|---|---|---|---|---|"]
    for lv in LEVELS:
        for m in METHODS:
            rs = [r for r in rows if r["level"] == lv and r["method"] == m]
            if not rs:
                continue
            k, n = sum(r["meets"] for r in rs), len(rs)
            lo, hi = benchmark.wilson(k, n)
            L.append(f"| {lv:g} | {m} | {n} | {k / n * 100:.0f} % [{lo * 100:.0f}, {hi * 100:.0f}] | {np.mean([r['Ki'] > 0 for r in rs]) * 100:.0f} % | "
                     f"{statistics.median(r['overshoot'] for r in rs):.2f} | {statistics.median(r['sse'] for r in rs):.3f} |")
    L += ["", "Not covered: true stiction, gravity loads (unchanged by this rule), real hardware."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.first_seed < 6000:
        print("note: seeds below 6000 are training/development motors; the pre-specified held-out set is 6000-6099", file=sys.stderr)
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
