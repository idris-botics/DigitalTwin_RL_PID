"""Benchmark of PID tuning methods on held-out synthetic motors (simulation only, PRE-VALIDATION).

Each case is (motor, load inertia ratio, information setting):

* motor: ``tuning.zoo.make_motor(seed)``, a random but physically consistent brushed-DC gearmotor (zoo assumptions apply);
* load: a point mass on a 0.1 m arm, no gravity, with reflected inertia equal to ``ratio`` times the rotor inertia (ratio 0 = bare shaft);
* information: ``true`` = every method gets the exact linear plant; ``datasheet`` = every method gets the plant derived from the published-style
  datasheet text only (the pipeline of ``tuning.zoo``). Gains are always judged on the TRUE nonlinear twin (voltage saturation, encoder
  quantisation, digital delay), through ``tuning.optimize.evaluate``.

Reported per method: share of cases with a stable, spec-meeting response (overshoot, settling time, steady-state error; Wilson 95 % interval),
median cost, median cost relative to a plain reference search (NOT an oracle) and the share within the noise limit. Methods that cannot be applied
count as failures. Nothing here says anything about real motors or proprietary tools.

    python -m tuning.benchmark --first-seed 2000 --n 100 --out results/bench_published
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import pathlib
import statistics
import sys
from typing import Dict, List, Optional, Sequence

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from models.derive import to_config  # noqa: E402
from models.motors import load_base_config  # noqa: E402
from tuning import optimize, published, zoo  # noqa: E402
from tuning.linear import LinearPlant, noise_voltage_rms  # noqa: E402
from tuning.loads import Load  # noqa: E402

RATIOS = (0.0, 1.0, 4.0)
ARM_M = 0.1
N_REFERENCE = 150
REFERENCE_SEED = 7


def make_load(motor: zoo.TrueMotor, ratio: float) -> Load:
    """Point mass on a 0.1 m arm whose reflected inertia is ``ratio`` x the rotor inertia (0 = bare shaft)."""
    if ratio <= 0.0:
        return zoo.zoo_load()
    mass = ratio * motor.Jm * motor.N ** 2 / ARM_M ** 2
    return Load(f"zoo_inertia_{ratio:g}", ARM_M, mass, mass, gravity=False, targets_deg=[90.0], accuracy_deg=0.5, max_overshoot_pct=5.0, max_settling_s=1.0,
                max_noise_V_rms=0.6)


def make_gravity_load(cfg: dict, margin: float = 2.0) -> Load:
    """Horizontal arm (target 90 deg) with a payload whose holding torque is 1/``margin`` of the torque the motor can deliver (feasibility margin)."""
    from models.feasibility import feasibility

    f1 = feasibility(cfg, 1.0, ARM_M, 90.0, gravity=True)
    mass = float(f1["margin_path"]) / margin
    return Load(f"zoo_gravity_{margin:g}", ARM_M, mass, mass, gravity=True, targets_deg=[90.0], accuracy_deg=0.5, max_overshoot_pct=5.0, max_settling_s=1.0,
                max_noise_V_rms=0.6)


def linear_plant(cfg: dict, load: Load) -> LinearPlant:
    return LinearPlant.from_cfg(cfg, payload_kg=load.payload_nominal_kg, arm_length_m=load.arm_length_m, arm_mass_kg=load.arm_mass_kg, gravity=load.gravity,
                                viscous=load.viscous, target_deg=90.0)


def meets_spec(m: Dict[str, float], load: Load) -> bool:
    return bool(all(math.isfinite(m[k]) for k in ("overshoot", "settle", "sse")) and m["overshoot"] <= load.max_overshoot_pct
                and m["settle"] <= load.max_settling_s and m["sse"] <= load.accuracy_deg)


def reference_candidates(centre: Sequence[float], n: int = N_REFERENCE, seed: int = REFERENCE_SEED) -> np.ndarray:
    """Log-uniform random gains within a factor of 10 of ``centre`` (Kp, Kd); Ki zero half the time, else a fraction of Kp x (1/s) scale."""
    rng = np.random.default_rng(seed)
    kp = centre[0] * np.exp(rng.uniform(-2.3, 2.3, n))
    kd = max(centre[2], 1e-4 * centre[0]) * np.exp(rng.uniform(-2.3, 2.3, n))
    ki = np.where(rng.random(n) < 0.5, 0.0, kp * rng.uniform(0.0, 3.0, n))
    return np.column_stack([kp, ki, kd])


def run_case(true_cfg: dict, est_cfg: Optional[dict], load: Load, *, with_reference: bool = True, extra_methods: Optional[dict] = None,
             extra_plants: Optional[dict] = None, fixed_gains: Optional[dict] = None) -> List[dict]:
    """Rows (one per method and information setting) for one motor and load. ``extra_methods`` maps a name to ``f(plant, load) -> gains``.

    ``extra_plants`` maps an extra information setting to the plant every method is applied to (for example a plant identified on a bench test);
    ``fixed_gains`` maps ``(information, method)`` to ready-made gains, or to an error message (str) when the method could not be applied (e.g. a relay test
    that did not oscillate): such entries are judged like any other and count as failures when unusable."""
    methods = {**published.ALL, **(extra_methods or {})}
    plants = optimize.plant_arrays(true_cfg, None, 1)
    ctxs = optimize.contexts(load)
    lin_true = linear_plant(true_cfg, load)
    settings = {"true": lin_true}
    if est_cfg is not None:
        settings["datasheet"] = linear_plant(est_cfg, load)
    settings.update(extra_plants or {})
    entries = []                                                    # (information, method, gains or None, note)
    for info, plant in settings.items():
        for name in methods:
            try:
                g = tuple(float(x) for x in methods[name](plant, load))
                if not all(math.isfinite(x) for x in g) or g[0] <= 0.0:
                    raise ValueError(f"{name} gave unusable gains {g}")
                entries.append((info, name, g, ""))
            except (ValueError, ArithmeticError) as exc:
                entries.append((info, name, None, str(exc)[:80]))
    for (info, name), g in (fixed_gains or {}).items():
        if isinstance(g, str):
            entries.append((info, name, None, g[:80]))
        else:
            g = tuple(float(x) for x in g)
            entries.append((info, name, g, "") if all(math.isfinite(x) for x in g) and g[0] > 0.0 else (info, name, None, f"unusable gains {g}"))
    ref_gains = None
    if with_reference:
        centre = published.gains_for("pole_placement_design", lin_true, load)
        ref = reference_candidates(centre)
        ref_gains = np.vstack([ref, np.array([e[2] for e in entries if e[1] == "pole_placement_design" and e[2] is not None])])
    ok = [(i, e) for i, e in enumerate(entries) if e[2] is not None]
    all_g = np.array([e[2] for _, e in ok] + ([] if ref_gains is None else list(ref_gains)))
    ev = optimize.evaluate(true_cfg, load, all_g, ctxs, plants)
    mets = {k: v[:, 0] for k, v in ev["metrics"].items()}
    cost = np.asarray(ev["cost"], float)
    ref_cost, attainable = float("nan"), 0
    if ref_gains is not None:
        ref_cost = float(np.min(cost[len(ok):]))
        n_ok = len(ok)
        attainable = int(any(meets_spec({k: float(v[n_ok + q]) for k, v in mets.items()}, load) for q in range(len(ref_gains))))
    rows = []
    pos = {i: j for j, (i, _) in enumerate(ok)}
    for i, (info, name, g, note) in enumerate(entries):
        row = dict(information=info, method=name, load=load.id, ref_cost=ref_cost, attainable=attainable, note=note)
        if g is None:
            row.update(applied=0, stable=0, meets=0, cost=float("nan"), overshoot=float("nan"), settle=float("nan"), sse=float("nan"), peak_i=float("nan"),
                       noise_V=float("nan"), noise_ok=0, Kp=float("nan"), Ki=float("nan"), Kd=float("nan"))
        else:
            j = pos[i]
            m = {k: float(v[j]) for k, v in mets.items()}
            noise = noise_voltage_rms(g[0], g[2], lin_true)
            stable = bool(lin_true.margins(*g, n=3000)["stable"])
            row.update(applied=1, stable=int(stable), meets=int(stable and meets_spec(m, load)), cost=float(cost[j]), overshoot=m["overshoot"], settle=m["settle"],
                       sse=m["sse"], peak_i=m["peak_i"], noise_V=noise, noise_ok=int(noise <= load.max_noise_V_rms), Kp=g[0], Ki=g[1], Kd=g[2])
        rows.append(row)
    return rows


def cases(first_seed: int, n: int, ratios: Sequence[float] = RATIOS, with_datasheet: bool = True):
    """Yield (seed, ratio, true_cfg, est_cfg or None, load)."""
    base = load_base_config()
    for k in range(n):
        seed = first_seed + k
        m = zoo.make_motor(seed)
        true_cfg = zoo.cfg_from_truth(m, base)
        est_cfg = None
        if with_datasheet:
            try:
                _, model = zoo.pipeline(zoo.make_datasheet(m, seed), m.id, {"stall_current": "stall", "stall_torque": "theoretical"})
                est_cfg = to_config(model, base)
            except Exception:                                       # an import failure leaves this motor without the datasheet setting
                est_cfg = None
        for ratio in ratios:
            yield seed, ratio, true_cfg, est_cfg, make_load(m, ratio)


FAMILIES = ("ratio0", "ratio1", "ratio4", "gravity2")


def universal_cases(first_seed: int, n: int, families: Sequence[str] = FAMILIES, with_datasheet: bool = True):
    """Like ``cases`` but with a gravity-loaded family: yields (seed, family, true_cfg, est_cfg or None, load)."""
    base = load_base_config()
    for k in range(n):
        seed = first_seed + k
        m = zoo.make_motor(seed)
        true_cfg = zoo.cfg_from_truth(m, base)
        est_cfg = None
        if with_datasheet:
            try:
                _, model = zoo.pipeline(zoo.make_datasheet(m, seed), m.id, {"stall_current": "stall", "stall_torque": "theoretical"})
                est_cfg = to_config(model, base)
            except Exception:
                est_cfg = None
        for fam in families:
            load = make_gravity_load(true_cfg, 2.0) if fam.startswith("gravity") else make_load(m, float(fam.replace("ratio", "")))
            yield seed, fam, true_cfg, est_cfg, load


def wilson(k: int, n: int, z: float = 1.959964) -> tuple:
    if n <= 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1.0 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def summarise(rows: List[dict]) -> List[dict]:
    out = []
    for info in sorted({r["information"] for r in rows}):
        for method in dict.fromkeys(r["method"] for r in rows):
            rs = [r for r in rows if r["information"] == info and r["method"] == method]
            if not rs:
                continue
            n = len(rs)
            k = sum(r["meets"] for r in rs)
            lo, hi = wilson(k, n)
            costs = [r["cost"] for r in rs if r["applied"] and math.isfinite(r["cost"])]
            ratios = [r["cost"] / r["ref_cost"] for r in rs if r["applied"] and math.isfinite(r["cost"]) and math.isfinite(r["ref_cost"]) and r["ref_cost"] > 0]
            att = [r for r in rs if r["attainable"]]
            out.append(dict(information=info, method=method, n=n, applied=sum(r["applied"] for r in rs), stable=sum(r["stable"] for r in rs) / n,
                            meets=k / n, meets_lo=lo, meets_hi=hi, attainable=len(att) / n, meets_of_attainable=(sum(r["meets"] for r in att) / len(att)) if att else float("nan"), noise_ok=sum(r["noise_ok"] for r in rs) / n,
                            median_cost=statistics.median(costs) if costs else float("nan"),
                            median_ratio=statistics.median(ratios) if ratios else float("nan"),
                            median_overshoot=statistics.median([r["overshoot"] for r in rs if r["applied"] and math.isfinite(r["overshoot"])] or [float("nan")]),
                            median_peak_i=statistics.median([r["peak_i"] for r in rs if r["applied"] and math.isfinite(r["peak_i"])] or [float("nan")])))
    return out


def bootstrap_median_ci(d: np.ndarray, n: int = 2000, seed: int = 0) -> tuple:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), (n, len(d)))
    meds = np.median(d[idx], axis=1)
    return float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))


def holm(p: Sequence[float]) -> List[float]:
    order = sorted(range(len(p)), key=lambda i: p[i])
    adj, running = [0.0] * len(p), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[i]))
        adj[i] = running
    return adj


def paired_against(rows: List[dict], ref: str = "pole_placement_design", information: str = "datasheet", methods: Optional[Sequence[str]] = None) -> List[dict]:
    """PRE-SPECIFIED primary: per published rule, the paired per-case cost difference (rule minus ``ref``) over cases where both were applied.

    Positive = the rule costs more than ``ref``. Median, 95 % bootstrap interval, Wilcoxon signed-rank p and Holm-adjusted p over the rules compared."""
    from scipy.stats import wilcoxon

    key = lambda r: (r["seed"], r.get("family", r.get("ratio")))
    base = {key(r): r for r in rows if r["information"] == information and r["method"] == ref and r["applied"] and math.isfinite(r["cost"])}
    out = []
    for name in (methods if methods is not None else published.PUBLISHED):
        mine = {key(r): r for r in rows if r["information"] == information and r["method"] == name and r["applied"] and math.isfinite(r["cost"])}
        common = sorted(set(base) & set(mine))
        d = np.array([mine[k]["cost"] - base[k]["cost"] for k in common])
        if len(d) < 3:
            continue
        lo, hi = bootstrap_median_ci(d)
        p = float(wilcoxon(d).pvalue) if np.any(d != 0) else 1.0
        out.append(dict(method=name, n=len(d), median=float(np.median(d)), lo=lo, hi=hi, mean=float(d.mean()), p=p, share_costlier=float((d > 0).mean())))
    for r, a in zip(out, holm([r["p"] for r in out])):
        r["p_holm"] = a
    return out


def render(summary: List[dict], meta: dict) -> str:
    L = ["# Benchmark: published tuning rules and this repository's analytic stage (simulation only, pre-validation)", "",
         f"{meta['cases']} cases = {meta['motors']} synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x load inertia ratios {list(meta['ratios'])}; "
         "judged on the TRUE nonlinear twin. Spec: overshoot <= 5 %, settling <= 1 s, steady-state error <= 0.5 deg, stable. "
         "'Cost ratio' = cost / best cost of a 150-candidate random search around the analytic design (a reference, not an oracle); "
         f"the spec is met by some reference candidate in {meta.get('attainable', float('nan')) * 100:.0f} % of the cases.", "",
         "| information | method | cases | stable | meets spec [Wilson 95 %] | meets, of cases where the reference search met it | within noise limit | median cost | median cost ratio | median overshoot [%] | median peak current [A] |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in summary:
        L.append(f"| {s['information']} | {s['method']} | {s['n']} | {s['stable'] * 100:.0f} % | {s['meets'] * 100:.0f} % [{s['meets_lo'] * 100:.0f}, {s['meets_hi'] * 100:.0f}] | "
                 f"{s['meets_of_attainable'] * 100:.0f} % | {s['noise_ok'] * 100:.0f} % | {s['median_cost']:.2f} | {s['median_ratio']:.2f} | {s['median_overshoot']:.1f} | {s['median_peak_i']:.1f} |")
    if meta.get("paired"):
        L += ["", f"## Primary (pre-specified): cost of each published rule minus cost of `{meta['ref']}`, `{meta['paired_information']}` information, paired per case", "",
              "| rule | pairs | median difference [95 % CI] | mean | share of cases where the rule costs more | p (Wilcoxon) | Holm p |", "|---|---|---|---|---|---|---|"]
        for c in meta["paired"]:
            L.append(f"| {c['method']} | {c['n']} | {c['median']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}] | {c['mean']:+.2f} | {c['share_costlier'] * 100:.0f} % | {c['p']:.3g} | {c['p_holm']:.3g} |")
    L += ["", "Not covered: proprietary autotuners, relay autotuning with measurement noise, gravity loads (the reaction-curve rules need an integrating plant), real motors."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Benchmark PID tuning methods on held-out synthetic motors (simulation only).")
    ap.add_argument("--first-seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-datasheet", action="store_true")
    a = ap.parse_args(argv)
    rows = []
    done = 0
    for seed, ratio, true_cfg, est_cfg, load in cases(a.first_seed, a.n, with_datasheet=not a.no_datasheet):
        for r in run_case(true_cfg, est_cfg, load):
            rows.append(dict(seed=seed, ratio=ratio, **r))
        done += 1
        if done % 30 == 0:
            print(f"  {done} cases", flush=True)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "per_case.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    summary = summarise(rows)
    ref_rows = [r for r in rows if r["information"] == "true" and r["method"] == "pole_placement_design"]
    meta = dict(cases=done, motors=a.n, first_seed=a.first_seed, ratios=RATIOS, attainable=sum(r["attainable"] for r in ref_rows) / max(len(ref_rows), 1))
    meta.update(ref="pole_placement_design", paired_information="datasheet" if not a.no_datasheet else "true")
    meta["paired"] = paired_against(rows, "pole_placement_design", meta["paired_information"])
    md = render(summary, meta)
    (out / "summary.md").write_text(md, encoding="utf-8", newline="\n")
    (out / "summary.json").write_text(json.dumps(dict(meta=meta, summary=summary), indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(md.encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
