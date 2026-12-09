"""Experiment B8: a friction-agnostic impulsive "knocker" against declared-friction remedies (simulation only, PRE-VALIDATION).

B6 and B7 showed that remedies which need a friction estimate are only as good as the estimate (integral action costs 29 points when the declared friction is not there, half
compensation 8, and the best of them still leaves 9-24 % of cases moving). The knocker (``controllers.knocker``; Hagglund's impulsive friction compensation, written from its
description) is told nothing about friction: it adds a short voltage pulse when the measured angle has not moved while the error is above half the accuracy limit.

Methods (stick-slip friction, backlash, delay and noise as B6/B7; free-inertia loads):
    none        universal law, PD, nothing declared
    knock       the same PD gains plus the knocker, nothing declared
    v2_true     the adopted law (``universal_gains_v2``) told the TRUE friction (the best a user who had measured it could do)
    v2_half     the same told half of the true friction
    comp_half   PD gains plus half-strength error-driven compensation, told the true friction

    python -m tuning.impulsive --first-seed 10000 --n 100 --jobs 4 --out results/knocker_b8
"""

from __future__ import annotations

import argparse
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

from controllers.knocker import Knocker  # noqa: E402
from tuning import benchmark, stiction, stress, universal  # noqa: E402
from tuning.friction_rule import compare  # noqa: E402

LEVELS = (0.02, 0.05, 0.10, 0.20, 0.0)      # true sliding friction, share of the true stall torque (0 = none)
METHODS = ("none", "knock", "v2_true", "v2_half", "comp_half")
MARGIN = 0.05                               # non-inferiority margin when there is no friction
HUNT_LIMIT = 0.15                           # largest tolerated rise in the share still moving at the end when there is no friction
DT = 0.001


def _case_rows(job) -> List[dict]:
    (seed, fam, true_cfg, est_cfg, load), levels = job
    params, _ = universal.load_fitted()
    plant = benchmark.linear_plant(est_cfg, load)
    stall = stress.stall_torque_out(est_cfg)
    vmax = est_cfg["supply"]["V_rated"]
    pd = universal.universal_gains(plant, load, params, integral_on_friction=False)
    rows: List[dict] = []
    for level in levels:
        def v2(share: float):
            return universal.universal_gains_v2(plant, dataclasses.replace(load, coulomb=share * level * stall), params, stall / vmax)

        runs = {"none": (pd, None),
                "knock": (pd, Knocker.standard(DT, math.radians(load.accuracy_deg), vmax))}
        if level > 0:
            runs["v2_true"] = (v2(1.0), None)
            runs["v2_half"] = (v2(0.5), None)
            runs["comp_half"] = (pd, stiction.compensator(est_cfg, load, level, 0.5))
        for name, (g, ff) in runs.items():
            m = stiction.simulate(true_cfg, load, g, level, ff, seed)
            rows.append(dict(seed=seed, family=fam, level=f"{level:g}", true_level=level, method=name, meets=int(stress.meets(m, load)),
                             hunting=int(m["swing"] > load.accuracy_deg), **m))
    return rows


def evaluate(first_seed: int, n: int, levels=LEVELS, jobs: int = 1) -> List[dict]:
    work = [(c, levels) for c in benchmark.universal_cases(first_seed, n, families=stiction.FREE) if c[3] is not None]
    if jobs <= 1:
        return [r for job in work for r in _case_rows(job)]
    with ProcessPoolExecutor(jobs) as pool:
        return [r for rs in pool.map(_case_rows, work) for r in rs]


def _present(rows):
    return [r for r in rows if r["true_level"] > 0]


def _absent(rows):
    return [r for r in rows if r["true_level"] == 0]


def primary(rows: List[dict]) -> List[dict]:
    """PRE-SPECIFIED (Holm over three): share meeting the spec, motors as the unit.
    (1) knock - none, friction present; (2) knock - v2_true, friction present; (3) knock - none, no friction."""
    out = [dict(compare(_present(rows), "knock", "none"), label="knock - none, friction present"),
           dict(compare(_present(rows), "knock", "v2_true"), label="knock - v2_true (friction known exactly), friction present"),
           dict(compare(_absent(rows), "knock", "none"), label="knock - none, no friction")]
    for q, h in zip(out, benchmark.holm([q["p"] for q in out])):
        q["p_holm"] = h
    return out


def hunting_guard(rows: List[dict]) -> dict:
    """PRE-SPECIFIED guard: the rise in the share still moving at the end (swing above the accuracy limit) caused by the knocker when there is no friction."""
    flip = [dict(r, meets=r["hunting"]) for r in _absent(rows)]
    return compare(flip, "knock", "none")


def decide(rows: List[dict]) -> dict:
    """Rule fixed before the held-out run: recommend the knocker for UNKNOWN friction only if (1) its lower bound is above 0, (3) its lower bound is above -MARGIN
    and the hunting rise is at most HUNT_LIMIT (point estimate)."""
    p1, _, p3 = primary(rows)
    g = hunting_guard(rows)
    return dict(recommend_for_unknown_friction=bool(p1["lo"] > 0 and p3["lo"] > -MARGIN and g["diff"] <= HUNT_LIMIT),
                beats_exactly_known_friction=bool(primary(rows)[1]["lo"] > 0))


def render(rows: List[dict], meta: dict) -> str:
    g = hunting_guard(rows)
    L = ["# Experiment B8: impulsive knocker vs declared-friction remedies (simulation only, pre-validation)", "",
         f"{meta['motors']} held-out synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x inertia ratios 0/1/4; stick-slip friction (breakaway 1.5 x sliding), backlash, delay, noise.", "",
         "## Primary (pre-specified): share meeting the spec, motors as the unit", "", "| comparison | motors | difference [95 % CI] | sign-flip p | Holm p |", "|---|---|---|---|---|"]
    L += [f"| {q['label']} | {q['n_motors']} | {q['diff'] * 100:+.1f} pp [{q['lo'] * 100:+.1f}, {q['hi'] * 100:+.1f}] | {q['p']:.3g} | {q['p_holm']:.3g} |" for q in primary(rows)]
    L += ["", f"Guard (pre-specified): rise in the share still moving at the end with no friction: {g['diff'] * 100:+.1f} pp [{g['lo'] * 100:+.1f}, {g['hi'] * 100:+.1f}] (limit {HUNT_LIMIT * 100:.0f} pp, point estimate)",
          "", f"Pre-set rules give: {decide(rows)}", "", "## Per friction level (descriptive)", "",
          "| sliding friction | method | cases | meets spec [Wilson 95 %] | still moving at the end | median final error deg |", "|---|---|---|---|---|---|"]
    for lv in LEVELS:
        for m in METHODS:
            rs = [r for r in rows if r["true_level"] == lv and r["method"] == m]
            if rs:
                k, n = sum(r["meets"] for r in rs), len(rs)
                lo, hi = benchmark.wilson(k, n)
                L.append(f"| {lv:g} | {m} | {n} | {k / n * 100:.0f} % [{lo * 100:.0f}, {hi * 100:.0f}] | {np.mean([r['hunting'] for r in rs]) * 100:.0f} % | {np.median([r['sse'] for r in rs]):.3f} |")
    L += ["", "Not covered: gravity loads, velocity-dependent friction, other breakaway ratios, a real driver and encoder, interaction with the gear play of a motor-side encoder, real hardware."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.first_seed < 10000:
        print("note: seeds below 10000 are training/development motors; the pre-specified held-out set is 10000-10099", file=sys.stderr)
    rows = evaluate(a.first_seed, a.n, jobs=a.jobs)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "per_case.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    md = render(rows, dict(motors=a.n, first_seed=a.first_seed))
    (out / "summary.md").write_text(md, encoding="utf-8", newline="\n")
    print(md.encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
