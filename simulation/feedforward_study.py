"""Does model feedforward and a trajectory reference improve a loaded joint when the model is wrong? (simulation only, PRE-VALIDATION)

Controllers, each tuned on the SAME validation scenarios with the SAME evaluation budget:

    pd            PD on the step reference
    pid           PID on the step reference (integral action: the honest baseline for removing gravity error)
    pd_ff         PD + gravity/model feedforward, step reference
    pid_ff        PID + feedforward, step reference
    pd_ff_traj    PD + feedforward following a trapezoidal reference (its velocity and acceleration limits are tuned too)
    pid_ff_traj   PID + feedforward + trapezoid

The feedforward believes the NOMINAL plant (active parameter set) and the nominal payload; the simulated plant and payload differ:

    identified    R, K, eta +-10 %, Jm, Bm +-30 %, payload +-5 %     (what bench identification might leave)
    datasheet     the legacy sensitivity ranges (R, K +-20 %, eta 0.4-1.0, Jm, Bm x/÷3), payload +-10 %

PRE-SPECIFIED (written before the test seeds were run): primary comparison pd_ff_traj minus pid at the `datasheet` level, paired
median difference of the cost on the held-out scenarios with a 95 % bootstrap CI and Wilcoxon p. Cost (lower is better) =
IAE to the final target / |target| + 2 * overshoot fraction + 5 * |final error| / |target| + settling time [s] (the horizon if never).
Validation scenarios: seeds 41000+. Test scenarios: seeds 120000+.

    python simulation/feedforward_study.py --out-dir results/feedforward_study [--workers 3] [--smoke]
"""

from __future__ import annotations

import argparse
import copy
import csv
import math
import pathlib
import sys
from multiprocessing import Pool

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

from controllers.feedforward import FeedforwardModel  # noqa: E402
from models.factory import build_twin_from_config  # noqa: E402
from models.feasibility import feasibility  # noqa: E402
from models.joint import Joint, JointParams  # noqa: E402
from models.motors import load_base_config  # noqa: E402
from models.trajectory import Trapezoid  # noqa: E402
from simulation import rawlog  # noqa: E402
from simulation.compare_controllers import bootstrap_ci, wilcoxon_p  # noqa: E402
from simulation.metrics import all_metrics  # noqa: E402
from simulation.sensitivity import from_unit, nominal, perturbed_cfg, ranges  # noqa: E402

VAL_SEED0, TEST_SEED0 = 41_000, 120_000
HORIZON = 2.0
CONTROLLERS = ("pd", "pid", "pd_ff", "pid_ff", "pd_ff_traj", "pid_ff_traj")
LEVELS = ("identified", "datasheet")
PRIMARY = ("datasheet", "pd_ff_traj", "pid")
BOUNDS = {"Kp": (2.0, 60.0), "Ki": (0.1, 200.0), "Kd": (0.05, 2.0), "v": (0.5, 7.0), "a": (2.0, 80.0)}


def param_names(ctrl: str):
    return ["Kp"] + (["Ki"] if ctrl.startswith("pid") else []) + ["Kd"] + (["v", "a"] if ctrl.endswith("traj") else [])


def scenario(cfg: dict, level: str, seed: int) -> dict:
    """A feasible loaded step (torque margin >= 1.5 on the nominal plant) with the true plant and payload of ``level``."""
    rng = np.random.default_rng(seed)
    while True:
        c = dict(mass=float(rng.uniform(0.1, 1.0)), length=float(rng.uniform(0.05, 0.15)), target=float(rng.uniform(30.0, 150.0)))
        if feasibility(cfg, c["mass"], c["length"], c["target"])["margin_path"] >= 1.5:
            break
    spec, nom = ranges(cfg), nominal(cfg)
    u = {k: float(rng.random()) for k in ("R", "Kt", "Jm", "Bm", "eta")}
    if level == "identified":
        f = {k: 1.0 + (2 * u[k] - 1.0) * (0.30 if k in ("Jm", "Bm") else 0.10) for k in u}
        plant = {"R": nom["R"] * f["R"], "Kt": nom["Kt"] * f["Kt"], "Ke": nom["Ke"] * f["Kt"], "Jm": nom["Jm"] * f["Jm"],
                 "Bm": nom["Bm"] * f["Bm"], "eta": min(nom["eta"] * f["eta"], 0.95)}
        dm = 0.05
    else:
        full = from_unit(spec, {**{p: 0.5 for p in spec}, **u})
        plant = {k: full[k] for k in ("R", "Jm", "Bm", "eta")}
        factor = full["Kt"] / nom["Kt"]
        plant.update(Kt=full["Kt"], Ke=nom["Ke"] * factor)
        dm = 0.10
    c["true_mass"] = c["mass"] * float(rng.uniform(1.0 - dm, 1.0 + dm))
    c["plant"] = plant
    c["seed"] = seed
    return c


def episode(cfg: dict, ctrl: str, x: dict, sc: dict) -> dict:
    joint = Joint(JointParams(payload_mass_kg=sc["true_mass"], arm_length_m=sc["length"], gravity_on=True))
    ff = None
    if "_ff" in ctrl:
        belief = Joint(JointParams(payload_mass_kg=sc["mass"], arm_length_m=sc["length"], gravity_on=True))
        ff = FeedforwardModel.from_cfg(cfg, belief)
    tw = build_twin_from_config(perturbed_cfg(cfg, sc["plant"]), x["Kp"], x.get("Ki", 0.0), x["Kd"], joint=joint, noise_counts=1.0,
                                seed=sc["seed"], delay_steps=1, feedforward=ff)
    goal = math.radians(sc["target"])
    traj = Trapezoid(0.0, goal, x["v"], x["a"]) if ctrl.endswith("traj") else None
    n = int(round(HORIZON / tw.dt))
    t, th, v, cur = np.empty(n), np.empty(n), np.empty(n), np.empty(n)
    for k in range(n):
        r, w, a = (goal, 0.0, 0.0) if traj is None else traj(k * tw.dt)
        row = tw.step(r, w, a)
        t[k], th[k], v[k], cur[k] = row["t"], row["theta_out"], row["V_cmd"], row["i_motor"]
    m = all_metrics(t, np.degrees(th), sc["target"], v, cur)
    settle = m["settle_s"] if math.isfinite(m["settle_s"]) else HORIZON
    sse = abs(m["sse_deg"])
    cost = m["iae_deg_s"] / sc["target"] + 2.0 * m["overshoot_pct"] / 100.0 + 5.0 * sse / sc["target"] + settle
    ok = math.isfinite(m["settle_s"]) and m["overshoot_pct"] <= 5.0
    return dict(cost=float(cost), settle=float(settle), sse=float(sse), overshoot=float(m["overshoot_pct"]), iae=float(m["iae_deg_s"]),
                peak_current=float(m["peak_current_A"]), success=int(ok))


def decode(ctrl: str, z: np.ndarray) -> dict:
    return {n: float(np.clip(math.exp(v), *BOUNDS[n])) for n, v in zip(param_names(ctrl), z)}


def tune(args):
    """Random search then Nelder-Mead in log-parameter space on the validation scenarios (same budget for every controller)."""
    level, ctrl, n_val, n_rand, n_nm = args
    cfg = load_base_config()
    scs = [scenario(cfg, level, VAL_SEED0 + i) for i in range(n_val)]
    names = param_names(ctrl)

    def score(z):
        x = decode(ctrl, z)
        return float(np.mean([episode(cfg, ctrl, x, s)["cost"] for s in scs]))

    rng = np.random.default_rng(7)
    lo = np.array([math.log(BOUNDS[n][0]) for n in names])
    hi = np.array([math.log(BOUNDS[n][1]) for n in names])
    cands = [rng.uniform(lo, hi) for _ in range(n_rand)]
    scores = [score(z) for z in cands]
    best = cands[int(np.argmin(scores))]
    res = minimize(score, best, method="Nelder-Mead",
                   options=dict(maxfev=n_nm, xatol=1e-3, fatol=1e-4,
                                initial_simplex=np.vstack([best] + [best + 0.35 * np.eye(len(best))[i] for i in range(len(best))])))
    z = res.x if res.fun < min(scores) else best
    out = dict(level=level, controller=ctrl, params=decode(ctrl, z), val_cost=score(z), evaluations=n_rand + res.nfev)
    print(level, ctrl, {k: round(v, 3) for k, v in out["params"].items()}, "val cost", round(out["val_cost"], 4), flush=True)
    return out


def evaluate(args):
    level, ctrl, params, n_test = args
    cfg = load_base_config()
    rows = []
    for i in range(n_test):
        r = episode(cfg, ctrl, params, scenario(cfg, level, TEST_SEED0 + i))
        rows.append(dict(level=level, controller=ctrl, seed=TEST_SEED0 + i, **r))
    return rows


def summarise(rows, tuned, n_val, n_test) -> str:
    md = ["# Feedforward and trajectory study (PRE-VALIDATION, simulated)", "",
          f"Gains tuned per controller and error level on {n_val} validation scenarios (seeds {VAL_SEED0}+) with equal budgets; evaluated once on "
          f"{n_test} held-out scenarios (seeds {TEST_SEED0}+). The feedforward believes the nominal plant and payload; the simulated ones differ. "
          "Lower cost is better. Pre-specified primary: pd_ff_traj minus pid, `datasheet` level.", ""]
    for level in LEVELS:
        by = {c: [r for r in rows if r["level"] == level and r["controller"] == c] for c in CONTROLLERS}
        base = np.array([r["cost"] for r in by["pid"]])
        md += [f"## Error level `{level}`", "",
               "| controller | tuned parameters | cost median | Δcost vs pid median [95 % CI] | p (Wilcoxon) | settle s (median) | final error deg (median) | "
               "overshoot % (mean) | settled with overshoot <= 5 % | peak current A (median) |", "|---|---|---|---|---|---|---|---|---|---|"]
        for c in CONTROLLERS:
            r = by[c]
            d = np.array([x["cost"] for x in r]) - base
            lo, hi = bootstrap_ci(d, np.median)
            p = next(t for t in tuned if t["level"] == level and t["controller"] == c)["params"]
            tag = " **(primary)**" if (level, c, "pid") == PRIMARY else ""
            md.append(f"| {c}{tag} | " + ", ".join(f"{k} {v:.3g}" for k, v in p.items()) + f" | {np.median([x['cost'] for x in r]):.3f} | "
                      + ("(reference)" if c == "pid" else f"{np.median(d):+.3f} [{lo:+.3f}, {hi:+.3f}]") + f" | "
                      + ("-" if c == "pid" else f"{wilcoxon_p(d):.2g}") + f" | {np.median([x['settle'] for x in r]):.3f} | "
                      f"{np.median([x['sse'] for x in r]):.2f} | {np.mean([x['overshoot'] for x in r]):.1f} | {100 * np.mean([x['success'] for x in r]):.0f} % | "
                      f"{np.median([x['peak_current'] for x in r]):.2f} |")
        md.append("")
    md.append("Unadjusted p-values outside the primary comparison. Nothing here is validated on hardware.")
    return "\n".join(md) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(ROOT / "results" / "feedforward_study"))
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--n-val", type=int, default=20)
    ap.add_argument("--n-test", type=int, default=200)
    ap.add_argument("--random", type=int, default=80)
    ap.add_argument("--nm", type=int, default=100)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args(argv)
    if a.smoke:
        a.n_val, a.n_test, a.random, a.nm = 2, 4, 3, 5
    out = pathlib.Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(lv, c, a.n_val, a.random, a.nm) for lv in LEVELS for c in CONTROLLERS]
    with Pool(a.workers) as pool:
        tuned = pool.map(tune, jobs, chunksize=1)
        rows = [r for block in pool.map(evaluate, [(t["level"], t["controller"], t["params"], a.n_test) for t in tuned], chunksize=1) for r in block]
    with open(out / "per_episode.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    import json

    (out / "tuned.json").write_text(json.dumps(tuned, indent=2) + "\n", encoding="utf-8", newline="\n")
    md = summarise(rows, tuned, a.n_val, a.n_test)
    (out / "summary.md").write_text(md, encoding="utf-8", newline="\n")
    rawlog.write_manifest(out, script="simulation/feedforward_study.py", args=dict(n_val=a.n_val, n_test=a.n_test, random=a.random, nm=a.nm, smoke=a.smoke),
                          seeds=[VAL_SEED0, TEST_SEED0], files=[out / "per_episode.csv", out / "summary.md", out / "tuned.json"])
    print(md.encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
