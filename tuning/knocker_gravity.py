"""Experiment B10: the knocker on gravity-loaded arms (simulation only, PRE-VALIDATION).

B8/B9 covered free-inertia loads only; gravity loads already get integral action from the universal law and were left out ("not offered"). Here the law's gains (with integral action,
independent of any declared friction) are used as they are, with and without the B8 knocker added, on a horizontal arm whose holding torque is 1/2 or 1/4 of the torque the motor can
deliver (``benchmark.make_gravity_load``), stick-slip friction (breakaway 1.5 x sliding), backlash, delay and noise as B6-B8.

    python -m tuning.knocker_gravity --first-seed 12000 --n 100 --jobs 6 --out results/knocker_b10
"""

from __future__ import annotations

import argparse
import csv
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
from tuning.friction_rule import compare  # noqa: E402

LEVELS = (0.02, 0.05, 0.10, 0.20, 0.0)
MARGINS = (2.0, 4.0)
METHODS = ("law", "law_knock")
MARGIN = 0.05
HUNT_LIMIT = 0.15


def _case_rows(job) -> List[dict]:
    seed, true_cfg, est_cfg, levels = job
    params, _ = universal.load_fitted()
    vmax = est_cfg["supply"]["V_rated"]
    rows = []
    for margin in MARGINS:
        load = benchmark.make_gravity_load(true_cfg, margin)
        gains = universal.universal_gains(benchmark.linear_plant(est_cfg, load), load, params)
        for level in levels:
            for name in METHODS:
                ff = Knocker.standard(0.001, math.radians(load.accuracy_deg), vmax) if name == "law_knock" else None
                m = stiction.simulate(true_cfg, load, gains, level, ff, seed)
                rows.append(dict(seed=seed, family=f"gravity{margin:g}", level=f"{level:g}", true_level=level, method=name, meets=int(stress.meets(m, load)),
                                 hunting=int(m["swing"] > load.accuracy_deg), Ki=gains[1], **m))
    return rows


def evaluate(first_seed: int, n: int, levels=LEVELS, jobs: int = 1) -> List[dict]:
    work = [(seed, t, e, levels) for seed, _, t, e, _ in benchmark.universal_cases(first_seed, n, families=("ratio0",)) if e is not None]
    if jobs <= 1:
        return [r for job in work for r in _case_rows(job)]
    with ProcessPoolExecutor(jobs) as pool:
        return [r for rs in pool.map(_case_rows, work) for r in rs]


def primary(rows: List[dict]) -> List[dict]:
    """PRE-SPECIFIED (Holm over two): share meeting the spec, law_knock - law, motors as the unit: (1) friction present, (2) no friction."""
    out = [dict(compare([r for r in rows if r["true_level"] > 0], "law_knock", "law"), label="friction present"),
           dict(compare([r for r in rows if r["true_level"] == 0], "law_knock", "law"), label="no friction")]
    for q, h in zip(out, benchmark.holm([q["p"] for q in out])):
        q["p_holm"] = h
    return out


def hunting_guard(rows: List[dict]) -> dict:
    return compare([dict(r, meets=r["hunting"]) for r in rows if r["true_level"] == 0], "law_knock", "law")


def decide(rows: List[dict]) -> dict:
    """Rule fixed before the held-out run: offer the knocker on gravity loads if (1) has its lower bound above 0, (2) above -MARGIN, and the hunting rise is at most HUNT_LIMIT (point estimate)."""
    p1, p2 = primary(rows)
    return dict(offer_on_gravity_loads=bool(p1["lo"] > 0 and p2["lo"] > -MARGIN and hunting_guard(rows)["diff"] <= HUNT_LIMIT))


def render(rows: List[dict], meta: dict) -> str:
    g = hunting_guard(rows)
    L = ["# Experiment B10: the knocker on gravity-loaded arms (simulation only, pre-validation)", "",
         f"{meta['motors']} held-out synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x holding-torque margins 2 and 4; stick-slip friction, backlash, delay, noise.", "",
         "## Primary (pre-specified): share meeting the spec, law with knocker minus law, motors as the unit", "", "| cases | motors | difference [95 % CI] | sign-flip p | Holm p |", "|---|---|---|---|---|"]
    L += [f"| {q['label']} | {q['n_motors']} | {q['diff'] * 100:+.1f} pp [{q['lo'] * 100:+.1f}, {q['hi'] * 100:+.1f}] | {q['p']:.3g} | {q['p_holm']:.3g} |" for q in primary(rows)]
    L += ["", f"Guard (pre-specified): rise in the share still moving at the end with no friction: {g['diff'] * 100:+.1f} pp [{g['lo'] * 100:+.1f}, {g['hi'] * 100:+.1f}] (limit {HUNT_LIMIT * 100:.0f} pp, point estimate)",
          "", f"Pre-set rule gives: {decide(rows)}", "", "## Per case (descriptive)", "",
          "| arm | sliding friction | method | cases | meets spec [Wilson 95 %] | still moving at the end | median final error deg |", "|---|---|---|---|---|---|---|"]
    for margin in MARGINS:
        for lv in LEVELS:
            for m in METHODS:
                rs = [r for r in rows if r["family"] == f"gravity{margin:g}" and r["true_level"] == lv and r["method"] == m]
                if rs:
                    k, n = sum(r["meets"] for r in rs), len(rs)
                    lo, hi = benchmark.wilson(k, n)
                    L.append(f"| margin {margin:g} | {lv:g} | {m} | {n} | {k / n * 100:.0f} % [{lo * 100:.0f}, {hi * 100:.0f}] | {np.mean([r['hunting'] for r in rs]) * 100:.0f} % | {np.median([r['sse'] for r in rs]):.3f} |")
    L += ["", "Not covered: other arm lengths and target angles, velocity-dependent friction, a real driver and encoder, real hardware."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.first_seed < 12000:
        print("note: seeds below 12000 are training/development motors; the pre-specified held-out set is 12000-12099", file=sys.stderr)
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
