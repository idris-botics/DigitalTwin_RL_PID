"""Experiment B3: do the gains survive non-idealities their design never saw? (simulation only, PRE-VALIDATION)

Gains are computed exactly as in U1 (from the datasheet-derived LINEAR plant, which knows nothing about friction, backlash or extra latency) and judged in the
full Python twin (``models.digital_twin``) of the TRUE motor under added non-idealities:

    ideal        none (baseline; the twin agrees with the batch simulator used by U1/B2)
    friction     joint Coulomb friction = 5 % of the true motor's output stall torque (smooth-sign model, no true stiction)
    backlash     1.0 degree of gear play (the encoder reads the joint side)
    latency      2 extra control samples of command delay and 1 count rms of encoder noise
    all          the three together

Methods: the universal tuner (``universal``; and ``universal_declared``, the same law told that the joint has Coulomb friction, which switches its integral action on for
free-inertia loads), the analytic stage (``pole_placement_design``) and Tyreus-Luyben from the datasheet plant. A case meets the spec when overshoot <= limit, the
response stays in the 2 % band from the settling limit on, and the mean absolute error over the last 10 % of the run <= the accuracy limit.

    python -m tuning.stress --first-seed 5000 --n 100 --out results/stress_b3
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
from typing import Dict, List, Optional

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from models.factory import build_twin_from_config  # noqa: E402
from models.joint import Joint, JointParams  # noqa: E402
from simulation.metrics import overshoot_pct, settling_time  # noqa: E402
from tuning import benchmark, published, universal  # noqa: E402

FRICTION_FRAC = 0.05
BACKLASH_DEG = 1.0
EXTRA_DELAY = 2
NOISE_COUNTS = 1.0
CONDITIONS = ("ideal", "friction", "backlash", "latency", "all")
METHODS = ("universal", "universal_declared", "pole_placement_design", "tyreus_luyben")
TARGET_DEG = 90.0


def stall_torque_out(cfg: dict) -> float:
    """Output-side stall torque [N m] of the configured motor: eta N Kt V / R."""
    d = cfg["base_motor"]["derived"][cfg["simulation"]["active_electrical_scenario"]]
    return cfg["gearbox"]["efficiency"] * cfg["gearbox"]["ratio"] * d["Kt_Nm_per_A"] * cfg["supply"]["V_rated"] / d["R_ohm"]


def gains_for_methods(est_cfg: dict, load, friction_nm: float, params=None) -> Dict[str, Optional[tuple]]:
    """Gains of every method from the datasheet plant; ``None`` when a method cannot be applied."""
    params = params or universal.load_fitted()[0]
    plant = benchmark.linear_plant(est_cfg, load)
    out: Dict[str, Optional[tuple]] = {}
    for name in METHODS:
        try:
            if name == "universal":
                g = universal.universal_gains(plant, load, params)
            elif name == "universal_declared":
                g = universal.universal_gains(plant, dataclasses.replace(load, coulomb=friction_nm), params, integral_on_friction=True)
            else:
                g = published.gains_for(name, plant, load)
            g = tuple(float(x) for x in g)
            out[name] = g if all(math.isfinite(x) for x in g) and g[0] > 0 else None
        except (ValueError, ArithmeticError):
            out[name] = None
    return out


def simulate(true_cfg: dict, load, gains, condition: str, seed: int) -> Dict[str, float]:
    """One step response in the full twin under ``condition``."""
    cfg = copy.deepcopy(true_cfg)
    friction = stall_torque_out(cfg) * FRICTION_FRAC if condition in ("friction", "all") else 0.0
    cfg["gearbox"]["backlash_deg"] = BACKLASH_DEG if condition in ("backlash", "all") else 0.0
    late = condition in ("latency", "all")
    joint = Joint(JointParams(payload_mass_kg=load.payload_nominal_kg, arm_length_m=load.arm_length_m, arm_mass_kg=load.arm_mass_kg, gravity_on=load.gravity,
                              tau_coulomb=friction))
    tw = build_twin_from_config(cfg, *gains, joint=joint, delay_steps=EXTRA_DELAY if late else 0, noise_counts=NOISE_COUNTS if late else 0.0, seed=seed)
    n = int(round(cfg["simulation"]["run_duration_s"] / tw.dt))
    log = tw.run(math.radians(TARGET_DEG), n)
    y = np.degrees(log["theta_out"])
    settle = settling_time(log["t"], y, TARGET_DEG)
    return dict(overshoot=float(overshoot_pct(y, TARGET_DEG)), settle=float(settle), sse=float(np.mean(np.abs(y[-n // 10:] - TARGET_DEG))),
                peak_i=float(np.max(np.abs(log["i_motor"]))))


def meets(m: Dict[str, float], load) -> bool:
    return bool(math.isfinite(m["settle"]) and math.isfinite(m["overshoot"]) and math.isfinite(m["sse"]) and m["overshoot"] <= load.max_overshoot_pct
                and m["settle"] <= load.max_settling_s and m["sse"] <= load.accuracy_deg)


def evaluate(first_seed: int, n: int, params=None) -> List[dict]:
    rows = []
    done = 0
    for seed, fam, true_cfg, est_cfg, load in benchmark.universal_cases(first_seed, n):
        if est_cfg is None:
            continue
        gains = gains_for_methods(est_cfg, load, stall_torque_out(est_cfg) * FRICTION_FRAC, params)
        cache: Dict[tuple, Dict[str, float]] = {}
        for cond in CONDITIONS:
            for name, g in gains.items():
                row = dict(seed=seed, family=fam, condition=cond, method=name, applied=int(g is not None), meets=0,
                           Kp=float("nan"), Ki=float("nan"), Kd=float("nan"), overshoot=float("nan"), settle=float("nan"), sse=float("nan"), peak_i=float("nan"))
                if g is not None:
                    key = (cond,) + g                           # identical gains under the same condition and noise seed give identical runs
                    if key not in cache:
                        cache[key] = simulate(true_cfg, load, g, cond, seed)
                    m = cache[key]
                    row.update(Kp=g[0], Ki=g[1], Kd=g[2], meets=int(meets(m, load)), **m)
                rows.append(row)
        done += 1
        if done % 40 == 0:
            print(f"  {done} cases", flush=True)
    return rows


def mcnemar(rows: List[dict], a: str, b: str, condition: str, families) -> dict:
    """Paired spec-met comparison of method ``a`` against ``b``: share difference (a - b), discordant counts and exact two-sided McNemar p."""
    from scipy.stats import binomtest

    pick = lambda m: {(r["seed"], r["family"]): r["meets"] for r in rows if r["method"] == m and r["condition"] == condition and r["family"] in families}
    ra, rb = pick(a), pick(b)
    common = sorted(set(ra) & set(rb))
    da = np.array([ra[k] - rb[k] for k in common], float)
    a_only, b_only = int(np.sum(da > 0)), int(np.sum(da < 0))
    p = float(binomtest(a_only, a_only + b_only, 0.5).pvalue) if a_only + b_only else 1.0
    # bootstrap over motors (cases of one motor are not independent)
    motors = sorted({k[0] for k in common})
    by = {s: np.array([ra[k] - rb[k] for k in common if k[0] == s], float) for s in motors}
    rng = np.random.default_rng(0)
    boots = []
    for _ in range(2000):
        pick_m = rng.choice(len(motors), len(motors), replace=True)
        boots.append(np.concatenate([by[motors[i]] for i in pick_m]).mean())
    return dict(n=len(common), diff=float(da.mean()), lo=float(np.percentile(boots, 2.5)), hi=float(np.percentile(boots, 97.5)), a_only=a_only, b_only=b_only, p=p)


FREE = ("ratio0", "ratio1", "ratio4")
PRIMARY = (("universal", "tyreus_luyben", "all", FREE + ("gravity2",), "all loads, all non-idealities"),
           ("universal", "pole_placement_design", "all", FREE, "free-inertia loads, all non-idealities"),
           ("universal_declared", "universal", "friction", FREE, "free-inertia loads, friction only: does declaring it help?"))


def primary(rows: List[dict]) -> List[dict]:
    out = [dict(mcnemar(rows, a, b, c, f), a=a, b=b, condition=c, label=label) for a, b, c, f, label in PRIMARY]
    for q, h in zip(out, benchmark.holm([q["p"] for q in out])):
        q["p_holm"] = h
    return out


def summarise(rows: List[dict]) -> dict:
    out = {}
    for cond in CONDITIONS:
        for grp, fams in (("all loads", FREE + ("gravity2",)), ("free-inertia", FREE), ("gravity arm", ("gravity2",))):
            for m in METHODS:
                rs = [r for r in rows if r["condition"] == cond and r["method"] == m and r["family"] in fams]
                if not rs:
                    continue
                k, n = sum(r["meets"] for r in rs), len(rs)
                lo, hi = benchmark.wilson(k, n)
                med = lambda key: statistics.median([r[key] for r in rs if math.isfinite(r[key])] or [float("nan")])
                out[(cond, grp, m)] = dict(n=n, meets=k / n, lo=lo, hi=hi, overshoot=med("overshoot"), sse=med("sse"), settle=med("settle"),
                                           never=sum(1 for r in rs if r["applied"] and not math.isfinite(r["settle"])) / n)
    return out


def render(rows: List[dict], meta: dict) -> str:
    L = ["# Experiment B3: stress test of the gains against unseen non-idealities (simulation only, pre-validation)", "",
         f"{meta['cases']} cases = {meta['motors']} held-out synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x load families {list(benchmark.FAMILIES)}; gains from the datasheet-derived LINEAR plant, "
         f"judged in the full Python twin of the true motor. Friction {FRICTION_FRAC:.0%} of stall torque, backlash {BACKLASH_DEG:g} deg, +{EXTRA_DELAY} samples delay and {NOISE_COUNTS:g} count rms noise.", "",
         "## Primary (pre-specified): paired difference in the share of cases meeting the spec, exact McNemar, Holm over 3; interval by bootstrap over motors", "",
         "| comparison | A minus B | cases | difference [95 % CI] | only A meets / only B meets | p | Holm p |", "|---|---|---|---|---|---|---|"]
    for q in primary(rows):
        L.append(f"| {q['label']} | {q['a']} - {q['b']} | {q['n']} | {q['diff'] * 100:+.1f} pp [{q['lo'] * 100:+.1f}, {q['hi'] * 100:+.1f}] | {q['a_only']} / {q['b_only']} | {q['p']:.3g} | {q['p_holm']:.3g} |")
    L += ["", "## Meeting the spec per condition (descriptive)", "",
          "| condition | loads | method | cases | meets spec [Wilson 95 %] | never settles | median overshoot % | median final error deg | median settling s |", "|---|---|---|---|---|---|---|---|---|"]
    for (cond, grp, m), v in summarise(rows).items():
        L.append(f"| {cond} | {grp} | {m} | {v['n']} | {v['meets'] * 100:.0f} % [{v['lo'] * 100:.0f}, {v['hi'] * 100:.0f}] | {v['never'] * 100:.0f} % | {v['overshoot']:.2f} | {v['sse']:.3f} | {v['settle']:.3f} |")
    L += ["", "Not covered: true stiction, torque ripple, compliance, thermal effects, real hardware. The non-ideality sizes are assumptions, not measurements; zoo assumptions (`tuning/zoo.py`) apply."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.first_seed < 5000:
        print("note: seeds below 5000 are training/development motors; the pre-specified held-out set is 5000-5099", file=sys.stderr)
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
