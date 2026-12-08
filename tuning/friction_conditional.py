"""Experiment B7: add integral action for declared friction only when the predicted error needs it? (simulation only, PRE-VALIDATION)

The restored law (``always``) switches integral action on for any declared Coulomb friction. ``conditional`` (``universal.universal_gains_v2``, written for B4 and
unchanged) does so only if the PD loop's predicted error tau_c / (Kp x torque per volt) exceeds the accuracy limit. It was rejected during B4 on a friction model
that B6 showed to be wrong. Stick-slip friction, backlash, delay and noise as B6 part 1; gains and the prediction use the DATASHEET motor and the DECLARED friction.

    python -m tuning.friction_conditional --first-seed 9000 --n 100 --out results/conditional_b7
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from tuning import benchmark, stiction, stress, universal  # noqa: E402
from tuning.friction_rule import compare  # noqa: E402

LEVELS = (0.02, 0.05, 0.10, 0.20)        # sliding friction, share of the true stall torque
FACTORS = (0.5, 1.0, 2.0)                # declared / true
ABSENT = (0.02, 0.05, 0.10, 0.20)        # declared when there is no friction at all
CASES = tuple((lv, lv * f) for lv in LEVELS for f in FACTORS) + tuple((0.0, d) for d in ABSENT)
METHODS = ("none", "always", "conditional")
MARGIN = 0.05                            # non-inferiority margin of the first primary comparison


def gains(est_cfg: dict, load, declared_level: float, params) -> Dict[str, tuple]:
    plant = benchmark.linear_plant(est_cfg, load)
    stall = stress.stall_torque_out(est_cfg)
    declared = dataclasses.replace(load, coulomb=declared_level * stall)
    return {"none": universal.universal_gains(plant, load, params, integral_on_friction=False),
            "always": universal.universal_gains(plant, declared, params),
            "conditional": universal.universal_gains_v2(plant, declared, params, stall / est_cfg["supply"]["V_rated"])}


def _case_rows(job) -> List[dict]:
    (seed, fam, true_cfg, est_cfg, load), cases = job
    params, _ = universal.load_fitted()
    cache: Dict[tuple, dict] = {}
    rows = []
    for level, declared in cases:
        for name, g in gains(est_cfg, load, declared, params).items():
            if (level, g) not in cache:
                cache[(level, g)] = stiction.simulate(true_cfg, load, g, level, None, seed)
            m = cache[(level, g)]
            rows.append(dict(seed=seed, family=fam, level=f"{level:g}/{declared:g}", true_level=level, declared_level=declared, method=name, integral=int(g[1] > 0),
                             meets=int(stress.meets(m, load)), hunting=int(m["swing"] > load.accuracy_deg), **m))
    return rows


def evaluate(first_seed: int, n: int, cases=CASES, jobs: int = 1) -> List[dict]:
    work = [(c, cases) for c in benchmark.universal_cases(first_seed, n, families=stiction.FREE) if c[3] is not None]
    if jobs <= 1:
        return [r for job in work for r in _case_rows(job)]
    with ProcessPoolExecutor(jobs) as pool:
        return [r for rs in pool.map(_case_rows, work) for r in rs]


def primary(rows: List[dict]) -> List[dict]:
    """PRE-SPECIFIED: conditional minus always, share meeting the spec, (1) friction present, (2) friction declared but absent; motors as the unit, Holm."""
    out = [dict(compare([r for r in rows if r["true_level"] > 0], "conditional", "always"), label="friction present"),
           dict(compare([r for r in rows if r["true_level"] == 0], "conditional", "always"), label="friction declared but absent")]
    for q, h in zip(out, benchmark.holm([q["p"] for q in out])):
        q["p_holm"] = h
    return out


def decide(rows: List[dict]) -> bool:
    """Adopt the conditional rule only if it is not worse than ``always`` by more than ``MARGIN`` with friction present AND better with friction absent."""
    present, absent = primary(rows)
    return bool(present["lo"] > -MARGIN and absent["lo"] > 0)


def render(rows: List[dict], meta: dict) -> str:
    L = ["# Experiment B7: conditional integral action for declared friction (simulation only, pre-validation)", "",
         f"{meta['motors']} held-out synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x inertia ratios 0/1/4; stick-slip friction, backlash, delay and noise.", "",
         "## Primary (pre-specified): conditional minus always, share meeting the spec", "", "| cases | motors | difference [95 % CI] | sign-flip p | Holm p |", "|---|---|---|---|---|"]
    L += [f"| {q['label']} | {q['n_motors']} | {q['diff'] * 100:+.1f} pp [{q['lo'] * 100:+.1f}, {q['hi'] * 100:+.1f}] | {q['p']:.3g} | {q['p_holm']:.3g} |" for q in primary(rows)]
    L += ["", f"Pre-set rule (adopt the conditional branch): **{decide(rows)}**", "", "## Per case (descriptive)", "",
          "| sliding friction | declared | method | cases | with integral action | meets spec [Wilson 95 %] | still moving at the end |", "|---|---|---|---|---|---|---|"]
    for level, declared in CASES:
        for m in METHODS:
            rs = [r for r in rows if r["true_level"] == level and r["declared_level"] == declared and r["method"] == m]
            if not rs:
                continue
            k, n = sum(r["meets"] for r in rs), len(rs)
            lo, hi = benchmark.wilson(k, n)
            L.append(f"| {level:g} | {declared:g} | {m} | {n} | {np.mean([r['integral'] for r in rs]) * 100:.0f} % | {k / n * 100:.0f} % [{lo * 100:.0f}, {hi * 100:.0f}] | {np.mean([r['hunting'] for r in rs]) * 100:.0f} % |")
    L += ["", "Not covered: gravity loads (both rules give them integral action), velocity-dependent friction, real hardware."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.first_seed < 9000:
        print("note: seeds below 9000 are training/development motors; the pre-specified held-out set is 9000-9099", file=sys.stderr)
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
