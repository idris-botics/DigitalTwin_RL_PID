"""Paired difference between the validation-selected policies of two constant_sensitivity.py runs on the same test seeds (PRE-VALIDATION, simulated).

    python simulation/paired_policies.py results/v6_sensitivity results/v6_ref_v5 --out results/v6_sensitivity/v6_minus_v5.md
"""

from __future__ import annotations

import argparse
import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from simulation.compare_controllers import bootstrap_ci, holm, wilcoxon_p  # noqa: E402

REGIMES = ["static", "changes", "ood"]


def load(path) -> dict:
    rows = csv.DictReader(open(pathlib.Path(path) / "per_episode.csv", encoding="utf-8"))
    return {(r["regime"], int(r["seed"])): r for r in rows if r["controller"] == "ppo"}


def differences(a: dict, b: dict) -> list:
    """Per regime: A policy return minus B policy return on feasible scenarios; both runs must hold the same scenarios."""
    if set(a) != set(b):
        raise ValueError("the two runs do not cover the same (regime, seed) scenarios")
    out = []
    for reg in REGIMES:
        keys = sorted(k for k in a if k[0] == reg)
        if not keys:
            continue
        for k in keys:
            for f in ("margin", "mass", "length", "target"):
                if a[k][f] != b[k][f]:
                    raise ValueError(f"scenario {k} differs in {f}: the runs are not paired")
        feas = [k for k in keys if float(a[k]["margin"]) >= 1.0]
        d = np.array([float(a[k]["ret"]) - float(b[k]["ret"]) for k in feas])
        lo, hi = bootstrap_ci(d, np.median)
        out.append(dict(regime=reg, n=len(d), median=float(np.median(d)), lo=lo, hi=hi, mean=float(d.mean()), p=wilcoxon_p(d)))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_a")
    ap.add_argument("run_b")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    res = differences(load(a.run_a), load(a.run_b))
    adj = holm([c["p"] for c in res])
    na, nb = pathlib.Path(a.run_a).name, pathlib.Path(a.run_b).name
    L = ["# Paired difference between two validation-selected policies (PRE-VALIDATION, simulation only)", "",
         f"Return of the policy in `{na}` minus the policy in `{nb}`, same test scenarios, feasible only. Holm over the {len(res)} regimes.", "",
         "| regime | n | median difference [95 % CI] | mean difference | p (Wilcoxon) | p Holm |", "|---|---|---|---|---|---|"]
    for c, h in zip(res, adj):
        L.append(f"| {c['regime']} | {c['n']} | {c['median']:+.3f} [{c['lo']:+.3f}, {c['hi']:+.3f}] | {c['mean']:+.3f} | {c['p']:.3g} | {h:.3g} |")
    pathlib.Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L).encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
