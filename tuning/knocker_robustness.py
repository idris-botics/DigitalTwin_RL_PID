"""Experiment B9: where does the knocker break? (simulation only, PRE-VALIDATION; descriptive, no adoption rule)

B8 used breakaway = 1.5 x sliding friction and 1 count rms of encoder noise, and a pulse cap of 40 % of the voltage limit. Here the same settings (unchanged) meet:
breakaway 1.0 and 3.0 x sliding friction (3.0 x 20 % = 60 % of stall torque, above what the cap can deliver), and 3 counts rms of encoder noise. Sliding friction 5, 10, 20 %;
methods none (PD), knock, v2_true (the adopted law told the true friction). The output only decides the wording of the warning in ``auto_tune``.

    python -m tuning.knocker_robustness --first-seed 11000 --n 50 --jobs 6 --out results/knocker_b9
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import math
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import List

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from controllers.knocker import Knocker  # noqa: E402
from tuning import benchmark, stiction, stress, universal  # noqa: E402

LEVELS = (0.05, 0.10, 0.20)
CONDITIONS = (("base", 1.5, 1.0), ("breakaway 1.0", 1.0, 1.0), ("breakaway 3.0", 3.0, 1.0), ("noise 3 counts", 1.5, 3.0))
METHODS = ("none", "knock", "v2_true")


def _case_rows(job) -> List[dict]:
    seed, fam, true_cfg, est_cfg, load = job
    params, _ = universal.load_fitted()
    plant = benchmark.linear_plant(est_cfg, load)
    stall = stress.stall_torque_out(est_cfg)
    vmax = est_cfg["supply"]["V_rated"]
    pd = universal.universal_gains(plant, load, params, integral_on_friction=False)
    rows = []
    for cond, breakaway, noise in CONDITIONS:
        stress.NOISE_COUNTS = noise
        for level in LEVELS:
            v2 = universal.universal_gains_v2(plant, dataclasses.replace(load, coulomb=level * stall), params, stall / vmax)
            runs = {"none": (pd, None), "knock": (pd, Knocker.standard(0.001, math.radians(load.accuracy_deg), vmax)), "v2_true": (v2, None)}
            for name, (g, ff) in runs.items():
                m = stiction.simulate(true_cfg, load, g, level, ff, seed, breakaway)
                rows.append(dict(seed=seed, family=fam, condition=cond, true_level=level, method=name, meets=int(stress.meets(m, load)),
                                 hunting=int(m["swing"] > load.accuracy_deg), **m))
    stress.NOISE_COUNTS = 1.0
    return rows


def evaluate(first_seed: int, n: int, jobs: int = 1) -> List[dict]:
    work = [c for c in benchmark.universal_cases(first_seed, n, families=stiction.FREE) if c[3] is not None]
    if jobs <= 1:
        return [r for job in work for r in _case_rows(job)]
    with ProcessPoolExecutor(jobs) as pool:
        return [r for rs in pool.map(_case_rows, work) for r in rs]


def render(rows: List[dict], meta: dict) -> str:
    L = ["# Experiment B9: where does the knocker break? (simulation only, pre-validation; descriptive)", "",
         f"{meta['motors']} held-out synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x inertia ratios 0/1/4; B8 settings unchanged.", "",
         "| condition | sliding friction | method | cases | meets spec [Wilson 95 %] | still moving at the end | median final error deg |", "|---|---|---|---|---|---|---|"]
    for cond, _, _ in CONDITIONS:
        for lv in LEVELS:
            for m in METHODS:
                rs = [r for r in rows if r["condition"] == cond and r["true_level"] == lv and r["method"] == m]
                if rs:
                    k, n = sum(r["meets"] for r in rs), len(rs)
                    lo, hi = benchmark.wilson(k, n)
                    L.append(f"| {cond} | {lv:g} | {m} | {n} | {k / n * 100:.0f} % [{lo * 100:.0f}, {hi * 100:.0f}] | {np.mean([r['hunting'] for r in rs]) * 100:.0f} % | {np.median([r['sse'] for r in rs]):.3f} |")
    L += ["", "Not covered: gravity loads, velocity-dependent friction, a real driver and encoder, real hardware."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=50)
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
    md = render(rows, dict(motors=a.n, first_seed=a.first_seed))
    (out / "summary.md").write_text(md, encoding="utf-8", newline="\n")
    print(md.encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
