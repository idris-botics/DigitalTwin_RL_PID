"""Holm adjustment of the pre-specified secondary comparisons of a constant_sensitivity.py run (PRE-VALIDATION, simulation only).

``constant_sensitivity.py`` prints unadjusted p-values only. The pre-specifications in ``paper/decision_log.md`` (version 2) ask for Holm
adjustment within each results set, so this reads ``per_episode.csv`` and writes ``secondary_holm.md`` next to it. The family is every listed
pair in every regime, on feasible scenarios; a primary comparison given with ``--primary`` is reported unadjusted and left out of the family.

    python simulation/holm_secondary.py results/v2_sensitivity_v3
    python simulation/holm_secondary.py results/v5_sensitivity --primary static:ppo:best_constant_ext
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
PAIRS = [("ppo", "best_constant_ext"), ("ppo", "scenario_fit"), ("best_constant_ext", "best_constant"), ("scenario_fit", "best_constant")]


def comparisons(rows: list, pairs=PAIRS) -> list:
    """One dict per (regime, A, B): paired feasible-scenario difference of return A - B."""
    out = []
    for reg in REGIMES:
        by = {}
        for r in rows:
            if r["regime"] == reg:
                by.setdefault(r["controller"], {})[int(r["seed"])] = r
        if not by:
            continue
        seeds = sorted(s for s, r in by["best_constant"].items() if float(r["margin"]) >= 1.0)
        for A, B in pairs:
            d = np.array([float(by[A][s]["ret"]) - float(by[B][s]["ret"]) for s in seeds])
            lo, hi = bootstrap_ci(d, np.median)
            out.append(dict(regime=reg, A=A, B=B, n=len(d), median=float(np.median(d)), lo=lo, hi=hi, p=wilcoxon_p(d)))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--primary", help="regime:A:B, reported unadjusted and excluded from the Holm family")
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out_dir)
    res = comparisons(list(csv.DictReader(open(out / "per_episode.csv", encoding="utf-8"))))
    key = lambda c: f"{c['regime']}:{c['A']}:{c['B']}"  # noqa: E731
    if a.primary and a.primary not in [key(c) for c in res]:
        ap.error(f"primary comparison {a.primary!r} is not among the computed comparisons")
    family = [c for c in res if key(c) != a.primary]
    for c, adj in zip(family, holm([c["p"] for c in family])):
        c["p_holm"] = adj
    L = ["# Pre-specified secondary comparisons, Holm-adjusted (PRE-VALIDATION, simulation only)", "",
         f"Paired return differences on feasible scenarios; Holm over the {len(family)} comparisons marked secondary.", "",
         "| regime | comparison (A minus B) | n | median difference [95 % CI] | p (Wilcoxon) | p Holm |", "|---|---|---|---|---|---|"]
    for c in res:
        role = f"{c['p_holm']:.3g}" if "p_holm" in c else "primary"
        L.append(f"| {c['regime']} | {c['A']} − {c['B']} | {c['n']} | {c['median']:+.3f} [{c['lo']:+.3f}, {c['hi']:+.3f}] | {c['p']:.3g} | {role} |")
    (out / "secondary_holm.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L).encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
