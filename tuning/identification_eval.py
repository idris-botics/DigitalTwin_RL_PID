"""Experiment B2: does a short simulated bench test help, and how does relay autotuning compare? (simulation only, PRE-VALIDATION)

Cases are those of the universal-tuner evaluation (zoo motors x load families ratio 0 / 1 / 4 and a gravity arm). Information settings:

* ``datasheet``: plant derived from the published-style datasheet text (as in B1 and U1);
* ``identified``: the datasheet plant with its two coefficients ``b`` and ``a`` replaced by a fit to a 1-4 s pulse test (``tuning.identify.step_identification``);
* ``relay``: no plant model at all: a relay-feedback test gives (Ku, Tu) and the Ziegler-Nichols / Tyreus-Luyben rules use them directly, as a commercial
  autotune button does (``tuning.identify.relay_test``); a test that does not oscillate counts as a failure;
* ``true``: the exact plant (reference).

Every setting is judged on the TRUE nonlinear twin. Bench-test noise: ``--noise`` (rms encoder counts added before quantisation). The zoo's true plants have
no friction, backlash or electrical pole, so these tests are an UPPER BOUND on what identification buys on hardware.

    python -m tuning.identification_eval --choose-relay --first-seed 1000 --n 24
    python -m tuning.identification_eval --first-seed 4000 --n 100 --relay-comparator tyreus_luyben --out results/identification_b2
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import math
import pathlib
import statistics
import sys
from typing import Dict, List, Optional, Sequence

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from tuning import analytic, benchmark, identify, published  # noqa: E402
from tuning.universal import fitted_method  # noqa: E402

RELAY_RULES = tuple(published.ULTIMATE_RULES)


def bench(seed: int, fam: str, true_cfg: dict, est_cfg: Optional[dict], load, noise: identify.BenchNoise):
    """Run both bench tests for one case. Returns (extra_plants, fixed_gains, diagnostics)."""
    rng = np.random.default_rng([seed, benchmark.FAMILIES.index(fam), 20261206])
    true_plant = benchmark.linear_plant(true_cfg, load)
    extra_plants: Dict[str, object] = {}
    fixed: Dict[tuple, object] = {}
    diag: Dict[str, float] = {}
    if est_cfg is not None:
        hint = benchmark.linear_plant(est_cfg, load)
        plant_hat, info = identify.step_identification(true_plant, hint, rng, noise)
        extra_plants["identified"] = plant_hat
        diag.update(id_b_ratio=info["b_ratio"], id_a_ratio=info["a_ratio"], id_swing_lsb=info["swing_lsb"], id_amp_frac=info["amp_frac"], id_seconds=info["duration_s"],
                    ds_b_ratio=hint.b / true_plant.b, ds_a_ratio=hint.a / true_plant.a)
    ku0, tu0 = analytic.ultimate_gain(true_plant)
    try:
        ku, tu, ri = identify.relay_test(true_plant, rng, noise)
        for name, rule in published.ULTIMATE_RULES.items():
            fixed[("relay", name)] = rule(ku, tu)
        diag.update(relay_ku_ratio=ku / ku0, relay_tu_ratio=tu / tu0, relay_cycles=ri["cycles"], relay_amp_lsb=ri["amp_lsb"], relay_ok=1)
    except ValueError as exc:
        for name in published.ULTIMATE_RULES:
            fixed[("relay", name)] = str(exc)
        diag.update(relay_ok=0)
    return extra_plants, fixed, diag


def evaluate(first_seed: int, n: int, noise: identify.BenchNoise, params_path: Optional[str] = None, with_reference: bool = True) -> List[dict]:
    uni = fitted_method(pathlib.Path(params_path) if params_path else None)
    rows = []
    done = 0
    for seed, fam, true_cfg, est_cfg, load in benchmark.universal_cases(first_seed, n):
        extra_plants, fixed, diag = bench(seed, fam, true_cfg, est_cfg, load, noise)
        for r in benchmark.run_case(true_cfg, est_cfg, load, with_reference=with_reference, extra_methods={"universal": uni}, extra_plants=extra_plants, fixed_gains=fixed):
            rows.append(dict(seed=seed, family=fam, **r, **{k: diag.get(k, float("nan")) for k in DIAG_KEYS}))
        done += 1
        if done % 40 == 0:
            print(f"  {done} cases", flush=True)
    return rows


DIAG_KEYS = ("id_b_ratio", "id_a_ratio", "ds_b_ratio", "ds_a_ratio", "id_swing_lsb", "id_amp_frac", "id_seconds", "relay_ok", "relay_ku_ratio", "relay_tu_ratio", "relay_cycles", "relay_amp_lsb")


def choose_relay(first_seed: int, n: int, noise: identify.BenchNoise) -> Dict[str, dict]:
    """TRAINING motors: median cost and failure share of each relay rule; the lowest median cost is the comparator."""
    cost: Dict[str, List[float]] = {k: [] for k in RELAY_RULES}
    fail: Dict[str, int] = {k: 0 for k in RELAY_RULES}
    total = 0
    for seed, fam, true_cfg, est_cfg, load in benchmark.universal_cases(first_seed, n):
        _, fixed, _ = bench(seed, fam, true_cfg, est_cfg, load, noise)
        total += 1
        for r in benchmark.run_case(true_cfg, None, load, with_reference=False, fixed_gains=fixed):
            if r["information"] == "relay" and r["method"] in cost:
                if r["applied"] and math.isfinite(r["cost"]):
                    cost[r["method"]].append(r["cost"])
                else:
                    fail[r["method"]] += 1
    return {k: dict(median=statistics.median(v) if v else float("inf"), applied=len(v), failed=fail[k], cases=total) for k, v in cost.items()}


def paired(rows: List[dict], a: tuple, b: tuple, families: Sequence[str]) -> Optional[dict]:
    """Cost of ``a`` minus cost of ``b`` (each (information, method)), paired per case over cases where both were applied. Positive = ``a`` costs more."""
    from scipy.stats import wilcoxon

    pick = lambda key: {(r["seed"], r["family"]): r for r in rows if (r["information"], r["method"]) == key and r["family"] in families and r["applied"] and math.isfinite(r["cost"])}
    ra, rb = pick(a), pick(b)
    common = sorted(set(ra) & set(rb))
    if len(common) < 3:
        return None
    d = np.array([ra[k]["cost"] - rb[k]["cost"] for k in common])
    lo, hi = benchmark.bootstrap_median_ci(d)
    p = float(wilcoxon(d).pvalue) if np.any(d != 0) else 1.0
    return dict(n=len(d), median=float(np.median(d)), lo=lo, hi=hi, mean=float(d.mean()), p=p, share_costlier=float((d > 0).mean()))


FREE = ("ratio0", "ratio1", "ratio4")
GRAV = ("gravity2",)


def primary(rows: List[dict], comparator: str) -> List[dict]:
    specs = [("universal: datasheet minus identified (all loads)", ("datasheet", "universal"), ("identified", "universal"), FREE + GRAV),
             (f"relay {comparator} minus universal (datasheet), free-inertia loads", ("relay", comparator), ("datasheet", "universal"), FREE),
             (f"relay {comparator} minus universal (datasheet), gravity arm", ("relay", comparator), ("datasheet", "universal"), GRAV)]
    out = []
    for label, a, b, fams in specs:
        q = paired(rows, a, b, fams)
        if q:
            out.append(dict(q, label=label))
    for q, h in zip(out, benchmark.holm([q["p"] for q in out])):
        q["p_holm"] = h
    return out


def summarise(rows: List[dict], comparator: str) -> dict:
    out = {}
    keep = [("datasheet", "universal"), ("identified", "universal"), ("true", "universal"), ("datasheet", "pole_placement_design"), ("identified", "pole_placement_design"),
            ("datasheet", "tyreus_luyben"), ("identified", "tyreus_luyben")] + [("relay", r) for r in RELAY_RULES]
    for fam in ("all",) + benchmark.FAMILIES:
        for key in keep:
            rs = [r for r in rows if (r["information"], r["method"]) == key and (fam == "all" or r["family"] == fam)]
            if not rs:
                continue
            k, n = sum(r["meets"] for r in rs), len(rs)
            lo, hi = benchmark.wilson(k, n)
            costs = [r["cost"] for r in rs if r["applied"] and math.isfinite(r["cost"])]
            out[(fam,) + key] = dict(n=n, applied=len(costs), meets=k / n, lo=lo, hi=hi, median_cost=statistics.median(costs) if costs else float("nan"),
                                     p90_cost=float(np.percentile(costs, 90)) if costs else float("nan"))
    return out


def diagnostics(rows: List[dict]) -> dict:
    one = {}
    for r in rows:
        one.setdefault((r["seed"], r["family"]), r)
    v = lambda k: np.array([r[k] for r in one.values() if math.isfinite(r[k])], float)
    d = {}
    for k in ("id_b_ratio", "id_a_ratio", "ds_b_ratio", "ds_a_ratio", "relay_ku_ratio", "relay_tu_ratio"):
        x = v(k)
        if len(x):
            d[k] = (float(np.median(np.abs(np.log(x)))), float(np.percentile(np.abs(np.log(x)), 90)))
    ok = [r["relay_ok"] for r in one.values() if math.isfinite(r["relay_ok"])]
    d["relay_ok"] = (float(np.mean(ok)), len(ok))
    d["id_seconds"] = float(np.median(v("id_seconds")))
    return d


def render(rows: List[dict], comparator: str, meta: dict) -> str:
    L = ["# Experiment B2: bench-test identification and relay autotuning (simulation only, pre-validation)", "",
         f"{meta['cases']} cases = {meta['motors']} held-out synthetic motors (zoo seeds {meta['first_seed']}-{meta['first_seed'] + meta['motors'] - 1}) x load families {list(benchmark.FAMILIES)}; judged on the TRUE nonlinear twin; "
         f"bench-test noise {meta['noise']:g} count rms plus quantisation; relay comparator `{comparator}` (best relay rule on the training motors). The bench tests run on the true LINEAR plant without "
         "friction, backlash or electrical pole, so they are an upper bound on what identification buys.", "",
         "## Primary (pre-specified): cost difference, paired per case (positive = the first named setting costs more), Holm over 3", "",
         "| comparison | pairs | median difference [95 % CI] | mean | share of cases where the first costs more | p | Holm p |", "|---|---|---|---|---|---|---|"]
    for q in primary(rows, comparator):
        L.append(f"| {q['label']} | {q['n']} | {q['median']:+.3f} [{q['lo']:+.3f}, {q['hi']:+.3f}] | {q['mean']:+.3f} | {q['share_costlier'] * 100:.0f} % | {q['p']:.3g} | {q['p_holm']:.3g} |")
    L += ["", "## Meeting the spec and cost (descriptive; relay and failed tests count as failures)", "",
          "| family | information | method | cases | applied | meets spec [Wilson 95 %] | median cost | 90th pct cost |", "|---|---|---|---|---|---|---|---|"]
    for (fam, info, m), v in summarise(rows, comparator).items():
        L.append(f"| {fam} | {info} | {m} | {v['n']} | {v['applied']} | {v['meets'] * 100:.0f} % [{v['lo'] * 100:.0f}, {v['hi'] * 100:.0f}] | {v['median_cost']:.2f} | {v['p90_cost']:.2f} |")
    d = diagnostics(rows)
    L += ["", "## Test accuracy (median / 90th percentile of |ln(estimate / truth)|)", "",
          "| quantity | median | 90th pct |", "|---|---|---|"]
    names = {"ds_b_ratio": "datasheet b", "ds_a_ratio": "datasheet a", "id_b_ratio": "identified b", "id_a_ratio": "identified a", "relay_ku_ratio": "relay Ku", "relay_tu_ratio": "relay Tu"}
    for k, nm in names.items():
        if k in d:
            L.append(f"| {nm} | {d[k][0]:.3f} | {d[k][1]:.3f} |")
    L += ["", f"Relay tests that produced a usable oscillation: {d['relay_ok'][0] * 100:.0f} % of {d['relay_ok'][1]} cases. Median pulse-test duration {d['id_seconds']:.1f} s.", "",
          "Not covered: real motors, friction, backlash, actuator saturation during the test, proprietary autotuners; zoo assumptions (`tuning/zoo.py`) apply."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--choose-relay", action="store_true")
    ap.add_argument("--first-seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--noise", type=float, default=0.5, help="additive encoder noise [counts rms] during the bench tests")
    ap.add_argument("--relay-comparator", default=None)
    ap.add_argument("--params", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    noise = identify.BenchNoise(a.noise)
    if a.choose_relay:
        c = choose_relay(a.first_seed, a.n, noise)
        for k, v in sorted(c.items(), key=lambda kv: kv[1]["median"]):
            print(f"{k:20s} median cost {v['median']:.3f}  applied {v['applied']}/{v['cases']}  failed {v['failed']}")
        print("comparator:", min(c, key=lambda k: c[k]["median"]))
        return 0
    if not a.relay_comparator or not a.out:
        raise SystemExit("--relay-comparator and --out are required for an evaluation run")
    if a.first_seed < 4000:
        print("note: seeds below 4000 are training/development motors; the pre-specified held-out set is 4000-4099", file=sys.stderr)
    rows = evaluate(a.first_seed, a.n, noise, a.params)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "per_case.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    md = render(rows, a.relay_comparator, dict(cases=len({(r["seed"], r["family"]) for r in rows}), motors=a.n, first_seed=a.first_seed, noise=a.noise))
    (out / "summary.md").write_text(md, encoding="utf-8", newline="\n")
    print(md.encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
