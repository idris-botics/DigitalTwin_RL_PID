"""Fit the five meta-parameters of the universal tuner on TRAINING motors only (simulation, PRE-VALIDATION).

Each training case is (zoo motor, load family). The gains come from the plant derived from the published-style datasheet text only (what a user
has); they are judged on the TRUE nonlinear twin. Objective (minimised): mean over cases of  cost + 5 x violation  (``tuning.optimize``), with 60 for a
case where the law returns no gains. Nelder-Mead from the analytic-stage defaults. Test motors are never touched here.

    python -m tuning.fit_universal --first-seed 1000 --n 30 --max-evals 160
"""

from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

from tuning import benchmark, optimize  # noqa: E402
from tuning.universal import BOUNDS, DEFAULT, PARAMS_PATH, UniversalParams, clip, universal_gains  # noqa: E402

VIOLATION_WEIGHT = 5.0
FAILURE_COST = 60.0
TEST_MIN_SEED = 3000                      # the held-out range: the fit refuses to touch it


def training_cases(first_seed: int, n: int, families=benchmark.FAMILIES):
    out = []
    for seed, fam, true_cfg, est_cfg, load in benchmark.universal_cases(first_seed, n, families):
        if est_cfg is None:
            continue
        out.append(dict(seed=seed, family=fam, true_cfg=true_cfg, load=load, plant_est=benchmark.linear_plant(est_cfg, load),
                        ctxs=optimize.contexts(load), plants=optimize.plant_arrays(true_cfg, None, 1)))
    return out


def case_score(case: dict, params: UniversalParams) -> float:
    try:
        g = universal_gains(case["plant_est"], case["load"], params)
        if not np.all(np.isfinite(g)) or g[0] <= 0.0:
            return FAILURE_COST
    except (ValueError, ArithmeticError):
        return FAILURE_COST
    ev = optimize.evaluate(case["true_cfg"], case["load"], np.array([g]), case["ctxs"], case["plants"])
    return float(min(ev["cost"][0] + VIOLATION_WEIGHT * ev["violation"][0], FAILURE_COST))


def objective(params: UniversalParams, cases) -> float:
    return float(np.mean([case_score(c, params) for c in cases]))


def to_vector(p: UniversalParams):
    return np.array([np.log(p.settle_frac), p.zeta, p.min_pm_deg, p.min_gm_db, p.ki_ratio])


def from_vector(x) -> UniversalParams:
    return clip(UniversalParams(float(np.exp(x[0])), float(x[1]), float(x[2]), float(x[3]), float(x[4])))


FIT_START = UniversalParams(0.5, 1.0, 45.0, 6.0, 0.03)       # the analytic stage plus a small integral ratio for loaded joints


def fit(cases, start: UniversalParams = FIT_START, max_evals: int = 160, log=print) -> dict:
    trace = []

    def f(x):
        p = from_vector(x)
        v = objective(p, cases)
        trace.append((v, p))
        if len(trace) % 10 == 0:
            log(f"  eval {len(trace)}: best so far {min(t[0] for t in trace):.3f}", flush=True)
        return v

    x0 = to_vector(start)
    simplex = [x0] + [x0 + d for d in (np.array([-0.7, 0, 0, 0, 0]), np.array([0, 0.25, 0, 0, 0]), np.array([0, 0, -6.0, 0, 0]), np.array([0, 0, 0, -1.5, 0]), np.array([0, 0, 0, 0, 0.04]))]
    res = minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=max_evals, initial_simplex=np.array(simplex), xatol=1e-3, fatol=1e-3))
    best_v, best_p = min(trace, key=lambda t: t[0])
    return dict(params=best_p, objective=best_v, default_objective=objective(start, cases), n_evals=len(trace), converged=bool(res.success))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-seed", type=int, default=1000)
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--max-evals", type=int, default=160)
    ap.add_argument("--out", default=str(PARAMS_PATH))
    a = ap.parse_args(argv)
    if a.first_seed + a.n > TEST_MIN_SEED and a.first_seed < TEST_MIN_SEED + 1000:
        raise SystemExit(f"refusing to fit on seeds >= {TEST_MIN_SEED}: that range is the held-out test set")
    t0 = time.time()
    cases = training_cases(a.first_seed, a.n)
    print(f"{len(cases)} training cases ({a.n} motors); fitting...", flush=True)
    r = fit(cases, max_evals=a.max_evals)
    from simulation import rawlog

    prov = dict(train_seeds=[a.first_seed, a.first_seed + a.n - 1], families=list(benchmark.FAMILIES), cases=len(cases), objective_fitted=r["objective"],
                objective_default=r["default_objective"], n_evals=r["n_evals"], objective="mean(cost + 5*violation); 60 on failure; information=datasheet, judged on true twin",
                date=datetime.date.today().isoformat(), commit=rawlog.git_commit(), runtime_s=round(time.time() - t0, 1), bounds=BOUNDS)
    pathlib.Path(a.out).write_text(json.dumps(dict(params=r["params"].__dict__, provenance=prov), indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(dict(params=r["params"].__dict__, **{k: prov[k] for k in ("objective_fitted", "objective_default", "n_evals")}), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
