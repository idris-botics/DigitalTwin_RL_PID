"""Every training seed of a compare_controllers.py run against a constant of the matching constant_sensitivity.py run (POST HOC, simulated).

The pre-specified primary uses the validation-selected policy only. This asks how much that result depends on which training seed was picked.

    python simulation/seeds_vs_constant.py --compare results/v6_compare --sensitivity results/v6_sensitivity --out results/v6_sensitivity/seeds_vs_ext.md
"""

from __future__ import annotations

import argparse
import csv
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from simulation.compare_controllers import bootstrap_ci, wilcoxon_p  # noqa: E402

REGIMES = ["static", "changes", "ood"]


def by_controller(path, regime: str) -> dict:
    out: dict = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r["regime"] == regime:
            out.setdefault(r["controller"], {})[int(r["seed"])] = r
    return out


def seed_differences(seed_rows: dict, ref_rows: dict, ref: str, shared: str = "best_constant") -> list:
    """One dict per ``<algo>_s<k>`` controller: its return minus ``ref``'s on the feasible scenarios.

    The two files come from different runs, so pairing is checked on the ``shared`` controller, which must score identically in both.
    """
    a_sh, b_sh, base = seed_rows[shared], ref_rows[shared], ref_rows[ref]
    if set(a_sh) != set(b_sh) or any(abs(float(a_sh[s]["ret"]) - float(b_sh[s]["ret"])) > 1e-6 for s in a_sh):
        raise ValueError(f"{shared} does not score identically in both runs: the runs are not paired")
    out = []
    for name in sorted(n for n in seed_rows if re.fullmatch(r"[a-z0-9]+_s\d+", n)):
        a = seed_rows[name]
        if set(a) != set(base):
            raise ValueError(f"{name} and {ref} do not cover the same scenario seeds")
        feas = sorted(s for s in base if float(base[s]["margin"]) >= 1.0)
        d = np.array([float(a[s]["ret"]) - float(base[s]["ret"]) for s in feas])
        lo, hi = bootstrap_ci(d, np.median)
        out.append(dict(seed=name, n=len(d), median=float(np.median(d)), lo=lo, hi=hi, mean=float(d.mean()), p=wilcoxon_p(d)))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--compare", required=True, help="prefix of the three comparison folders, e.g. results/v6_compare")
    ap.add_argument("--sensitivity", required=True)
    ap.add_argument("--ref", default="best_constant_ext")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    L = ["# Every training seed against the extended-search constant (POST HOC, descriptive, simulation only)", "",
         f"Not pre-specified. Return of each seed minus `{a.ref}` on feasible test scenarios. p-values are unadjusted.", "",
         "| regime | policy | n | median difference [95 % CI] | mean difference | p (Wilcoxon) |", "|---|---|---|---|---|---|"]
    for reg in REGIMES:
        seeds = by_controller(pathlib.Path(f"{a.compare}_{reg}") / "per_episode.csv", reg)
        refs = by_controller(pathlib.Path(a.sensitivity) / "per_episode.csv", reg)
        for c in seed_differences(seeds, refs, a.ref):
            L.append(f"| {reg} | {c['seed']} | {c['n']} | {c['median']:+.3f} [{c['lo']:+.3f}, {c['hi']:+.3f}] | {c['mean']:+.3f} | {c['p']:.3g} |")
    pathlib.Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L).encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
