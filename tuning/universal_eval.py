"""Evaluation of the universal tuner against the analytic stage and the best published rule (simulation only, PRE-VALIDATION).

Cases: zoo motors x load families (inertia ratios 0/1/4 and a gravity-loaded arm at feasibility margin 2), two information settings (``true`` plant, plant
derived from the ``datasheet`` text). Gains are judged on the TRUE nonlinear twin. Pre-specified in ``paper/decision_log.md`` (experiment U1).

    python -m tuning.universal_eval --choose-published --first-seed 1000 --n 24                  # TRAINING motors: which published rule is the comparator
    python -m tuning.universal_eval --first-seed 3000 --n 100 --comparator tyreus_luyben --out results/universal_u1   # held-out motors, run once

Robustness: the share of 4 perturbed plants (rotor inertia x 0.67 / 1.5 combined with motor constant x 0.8 / 1.25; the controller still uses the nominal
datasheet plant) in which the spec is met. It guards against gains that look good only because the model is right.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import pathlib
import statistics
import sys
from typing import Dict, List, Optional

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from tuning import benchmark, optimize, published  # noqa: E402
from tuning.universal import fitted_method, load_fitted  # noqa: E402

PERTURB = dict(Jm=np.array([0.67, 0.67, 1.5, 1.5]), K=np.array([0.8, 1.25, 0.8, 1.25]))


def robust_share(true_cfg: dict, load, gains) -> float:
    """Share of the 4 perturbed plants in which the spec is met (graded violation zero) for these gains."""
    plants = optimize.plant_arrays(true_cfg, PERTURB, 4)
    ev = optimize.evaluate(true_cfg, load, np.array([gains], float), optimize.contexts(load), plants)
    return float(ev["p_ok"][0])


def choose_published(first_seed: int, n: int) -> Dict[str, float]:
    """Median datasheet-information cost of every published rule on TRAINING cases; the lowest is the comparator."""
    cost: Dict[str, List[float]] = {k: [] for k in published.PUBLISHED}
    for seed, fam, true_cfg, est_cfg, load in benchmark.universal_cases(first_seed, n):
        if est_cfg is None:
            continue
        for r in benchmark.run_case(true_cfg, est_cfg, load, with_reference=False):
            if r["information"] == "datasheet" and r["method"] in cost and r["applied"] and math.isfinite(r["cost"]):
                cost[r["method"]].append(r["cost"])
    return {k: (statistics.median(v) if v else float("inf")) for k, v in cost.items()}


def evaluate(first_seed: int, n: int, comparator: str, params_path: Optional[str] = None) -> List[dict]:
    uni = fitted_method(pathlib.Path(params_path) if params_path else None)
    extra = {"universal": uni}
    rows = []
    done = 0
    for seed, fam, true_cfg, est_cfg, load in benchmark.universal_cases(first_seed, n):
        res = benchmark.run_case(true_cfg, est_cfg, load, with_reference=True, extra_methods=extra)
        for r in res:
            r = dict(seed=seed, family=fam, **r)
            r["robust"] = float("nan")
            if r["information"] == "datasheet" and r["method"] in ("universal", "pole_placement_design", comparator) and r["applied"]:
                r["robust"] = robust_share(true_cfg, load, (r["Kp"], r["Ki"], r["Kd"]))
            rows.append(r)
        done += 1
        if done % 40 == 0:
            print(f"  {done} cases", flush=True)
    return rows


def summarise(rows: List[dict], comparator: str) -> dict:
    out = {}
    keep = ("universal", "pole_placement_design", comparator)
    for info in ("datasheet", "true"):
        for fam in ("all",) + benchmark.FAMILIES:
            for m in keep:
                rs = [r for r in rows if r["information"] == info and r["method"] == m and (fam == "all" or r["family"] == fam)]
                if not rs:
                    continue
                n = len(rs)
                k = sum(r["meets"] for r in rs)
                lo, hi = benchmark.wilson(k, n)
                costs = [r["cost"] for r in rs if r["applied"] and math.isfinite(r["cost"])]
                rob = [r["robust"] for r in rs if math.isfinite(r["robust"])]
                out[(info, fam, m)] = dict(n=n, meets=k / n, lo=lo, hi=hi, median_cost=statistics.median(costs) if costs else float("nan"),
                                           p90_cost=float(np.percentile(costs, 90)) if costs else float("nan"), robust=statistics.mean(rob) if rob else float("nan"))
    return out


def render(rows: List[dict], comparator: str, meta: dict) -> str:
    params, prov = load_fitted()
    free = [r for r in rows if r["family"] != "gravity2"]
    grav = [r for r in rows if r["family"] == "gravity2"]
    ps = []
    # the analytic stage has no integral action, so it fails every gravity case by construction: it is compared on free-inertia loads only
    for label, subset, m in (("free-inertia loads", free, "pole_placement_design"), ("free-inertia loads", free, comparator), ("gravity arm", grav, comparator)):
        for q in benchmark.paired_against(subset, "universal", "datasheet", [m]):
            ps.append(dict(q, group=label))
    for q, a in zip(ps, benchmark.holm([q["p"] for q in ps])):
        q["p_holm"] = a
    L = ["# Universal tuner U1 (simulation only, pre-validation)", "",
         f"{meta['cases']} cases = {meta['motors']} held-out synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x load families {list(benchmark.FAMILIES)}; "
         f"judged on the TRUE nonlinear twin; comparators: the analytic stage (`pole_placement_design`, no integral action) and `{comparator}` (best published rule on the training motors). "
         f"Fitted parameters: {params}.", "",
         "## Primary (pre-specified): comparator cost minus universal cost, `datasheet` information, paired per case (positive = the comparator costs more)", "",
         "| loads | comparator | pairs | median difference [95 % CI] | mean | share of cases where the comparator costs more | p | Holm p (over 3) |", "|---|---|---|---|---|---|---|---|"]
    for q in ps:
        L.append(f"| {q['group']} | {q['method']} | {q['n']} | {q['median']:+.2f} [{q['lo']:+.2f}, {q['hi']:+.2f}] | {q['mean']:+.2f} | {q['share_costlier'] * 100:.0f} % | {q['p']:.3g} | {q['p_holm']:.3g} |")
    s = summarise(rows, comparator)
    L += ["", "## Meeting the spec, cost and robustness (descriptive)", "",
          "| information | family | method | cases | meets spec [Wilson 95 %] | median cost | 90th pct cost | robust share |", "|---|---|---|---|---|---|---|---|"]
    for (info, fam, m), v in s.items():
        L.append(f"| {info} | {fam} | {m} | {v['n']} | {v['meets'] * 100:.0f} % [{v['lo'] * 100:.0f}, {v['hi'] * 100:.0f}] | {v['median_cost']:.2f} | {v['p90_cost']:.2f} | "
                 f"{v['robust'] * 100:.0f} % |" if math.isfinite(v["robust"]) else f"| {info} | {fam} | {m} | {v['n']} | {v['meets'] * 100:.0f} % [{v['lo'] * 100:.0f}, {v['hi'] * 100:.0f}] | {v['median_cost']:.2f} | {v['p90_cost']:.2f} | - |")
    L += ["", "Fit provenance: " + json.dumps({k: prov.get(k) for k in ("train_seeds", "cases", "objective_fitted", "n_evals", "date")}),
          "", "Not covered: real motors, backlash, nonlinear friction, proprietary tools; zoo assumptions (`tuning/zoo.py`) apply."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--choose-published", action="store_true")
    ap.add_argument("--first-seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--comparator", default=None)
    ap.add_argument("--params", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    if a.choose_published:
        c = choose_published(a.first_seed, a.n)
        for k, v in sorted(c.items(), key=lambda kv: kv[1]):
            print(f"{k:24s} median cost {v:.3f}")
        print("comparator:", min(c, key=c.get))
        return 0
    if not a.comparator or not a.out:
        raise SystemExit("--comparator and --out are required for an evaluation run")
    if a.first_seed < 3000:
        print("note: seeds below 3000 are training/development motors; the pre-specified held-out set is 3000-3099", file=sys.stderr)
    rows = evaluate(a.first_seed, a.n, a.comparator, a.params)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "per_case.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    meta = dict(cases=len({(r["seed"], r["family"]) for r in rows}), motors=a.n, first_seed=a.first_seed)
    md = render(rows, a.comparator, meta)
    (out / "summary.md").write_text(md, encoding="utf-8", newline="\n")
    print(md.encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
