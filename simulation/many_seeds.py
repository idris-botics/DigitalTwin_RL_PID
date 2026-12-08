"""v7: how often does a training run of the v6 configuration beat a well-tuned constant? (PRE-SPECIFIED analysis, simulation only, pre-validation.)

Written and committed BEFORE any v7 training or test seed was run (paper/decision_log.md, "Pre-specification of experiment v7"). Inputs:

* a ``compare_controllers.py`` run (``--regimes static``) holding ``ppo_s<k>`` for every training seed and ``best_constant``;
* a ``constant_sensitivity.py`` run holding ``best_constant_ext`` (extended-search constant) and ``scenario_fit`` (scenario-conditioned rule),
  both derived on validation seeds only;
* the comparison's ``selection.json`` (validation returns per training seed).

    python simulation/many_seeds.py --compare results/v7_compare_static --sensitivity results/v7_sensitivity --out results/v7_sensitivity/many_seeds.md

Pre-specified outcome of a seed: SUCCESS when the paired median return difference to the extended constant on the feasible ``static`` scenarios is
positive and its 95 % bootstrap interval excludes zero. The primary result is the number of successes among the 20 seeds with its Wilson 95 %
interval; the verdict thresholds are fixed in ``verdict``. Everything else here is descriptive.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from simulation.seeds_vs_constant import by_controller, seed_differences  # noqa: E402

RELIABLE_MIN = 15          # of 20: the Wilson lower bound is then above 0.5
RARE_MAX = 5               # of 20: the Wilson upper bound is then below 0.5
GROUP = 5                  # the v6 protocol picked one of five seeds on validation returns


def wilson(k: int, n: int, z: float = 1.959964) -> tuple:
    """Wilson score interval for a proportion."""
    if n <= 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, centre - half), min(1.0, centre + half)


def is_success(c: dict) -> bool:
    return c["median"] > 0.0 and c["lo"] > 0.0


def verdict(k: int, n: int) -> str:
    """The pre-specified reading of k successes among n seeds (thresholds are for n = 20)."""
    if n != 20:
        return f"no pre-specified verdict for n = {n} (the thresholds are for 20 seeds)"
    if k >= RELIABLE_MIN:
        return "training RELIABLY yields a policy above the well-tuned constant on this plant"
    if k <= RARE_MAX:
        return "training RARELY yields a policy above the well-tuned constant on this plant"
    return "training SOMETIMES yields a policy above the well-tuned constant on this plant"


def holm_adjust(p: list) -> list:
    order = sorted(range(len(p)), key=lambda i: p[i])
    adj, running = [0.0] * len(p), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[i]))
        adj[i] = running
    return adj


def spearman(x: list, y: list) -> float:
    from scipy.stats import spearmanr

    r = spearmanr(x, y).statistic
    return float(r)


def seed_index(name: str) -> int:
    return int(re.search(r"_s(\d+)$", name).group(1))


def grouped_selection(val_return: dict, diffs: dict, group: int = GROUP) -> list:
    """The v6 protocol repeated: within consecutive groups of ``group`` seeds pick the highest validation return; report whether it succeeded."""
    names = sorted(val_return, key=seed_index)
    out = []
    for i in range(0, len(names) - group + 1, group):
        g = names[i:i + group]
        pick = max(g, key=lambda n: val_return[n])
        out.append(dict(group=f"{g[0]}..{g[-1]}", picked=pick, success=is_success(diffs[pick]), median=diffs[pick]["median"]))
    return out


def analyse(seed_rows: dict, ext_rows: dict, val_return: dict) -> dict:
    vs_ext = {c["seed"]: c for c in seed_differences(seed_rows, ext_rows, "best_constant_ext")}
    vs_rule = {c["seed"]: c for c in seed_differences(seed_rows, ext_rows, "scenario_fit")}
    names = sorted(vs_ext, key=seed_index)
    adj = dict(zip(names, holm_adjust([vs_ext[n]["p"] for n in names])))
    k = sum(is_success(vs_ext[n]) for n in names)
    med = np.array([vs_ext[n]["median"] for n in names])
    mean = np.array([vs_ext[n]["mean"] for n in names])
    k_rule = sum(is_success(vs_rule[n]) for n in names)
    rho = spearman([val_return[n] for n in names], list(med)) if all(n in val_return for n in names) and len(names) > 2 else float("nan")
    return dict(names=names, vs_ext=vs_ext, vs_rule=vs_rule, holm=adj, k=k, n=len(names), wilson=wilson(k, len(names)), verdict=verdict(k, len(names)),
                k_rule=k_rule, wilson_rule=wilson(k_rule, len(names)),
                quartiles=[float(np.percentile(med, q)) for q in (0, 25, 50, 75, 100)], mean_quartiles=[float(np.percentile(mean, q)) for q in (0, 25, 50, 75, 100)],
                n_positive_median=int((med > 0).sum()), n_positive_mean=int((mean > 0).sum()), k_holm=sum(1 for n in names if is_success(vs_ext[n]) and adj[n] < 0.05),
                groups=grouped_selection(val_return, vs_ext), rho_val_vs_test=rho)


def render(r: dict, ref: str = "best_constant_ext") -> str:
    lo, hi = r["wilson"]
    L = ["# v7: how often does a training run beat the well-tuned constant? (pre-specified analysis, simulation only, pre-validation)", "",
         f"Return of each validation-selected policy minus `{ref}`, `static` regime, feasible test scenarios, paired. A seed is a SUCCESS when the median difference "
         "is positive and its 95 % bootstrap interval excludes zero.", "",
         f"**Primary: {r['k']} of {r['n']} seeds succeed** (Wilson 95 % interval for the share: {lo:.2f} to {hi:.2f}). Pre-specified reading: **{r['verdict']}.**", "",
         f"- Seeds with a positive median difference: {r['n_positive_median']} of {r['n']}; with a positive mean difference: {r['n_positive_mean']} of {r['n']}.",
         f"- Successes that also have a Holm-adjusted p below 0.05 (over {r['n']} tests): {r['k_holm']}.",
         "- Per-seed median difference, minimum / quartiles / maximum: " + " / ".join(f"{x:+.3f}" for x in r["quartiles"]) + ".",
         "- Per-seed mean difference, minimum / quartiles / maximum: " + " / ".join(f"{x:+.3f}" for x in r["mean_quartiles"]) + ".",
         f"- Against the scenario-conditioned rule (`scenario_fit`) the same success definition gives {r['k_rule']} of {r['n']} (Wilson {r['wilson_rule'][0]:.2f} to {r['wilson_rule'][1]:.2f}).",
         f"- Spearman correlation between a seed's validation return and its test median difference: {r['rho_val_vs_test']:+.2f} (does validation selection carry information?).",
         "", "## The v6 protocol repeated (pick one seed of each group of five by validation return)", "", "| group | picked | median difference | success |", "|---|---|---|---|"]
    for g in r["groups"]:
        L.append(f"| {g['group']} | {g['picked']} | {g['median']:+.3f} | {'yes' if g['success'] else 'no'} |")
    L += ["", f"Groups whose validation-selected seed succeeded: {sum(g['success'] for g in r['groups'])} of {len(r['groups'])} (descriptive; four groups only).", "",
          "## Every seed", "", "| policy | n | median vs constant [95 % CI] | mean | p | Holm p | success | median vs rule [95 % CI] |", "|---|---|---|---|---|---|---|---|"]
    for n in r["names"]:
        c, u = r["vs_ext"][n], r["vs_rule"][n]
        L.append(f"| {n} | {c['n']} | {c['median']:+.3f} [{c['lo']:+.3f}, {c['hi']:+.3f}] | {c['mean']:+.3f} | {c['p']:.3g} | {r['holm'][n]:.3g} | "
                 f"{'yes' if is_success(c) else 'no'} | {u['median']:+.3f} [{u['lo']:+.3f}, {u['hi']:+.3f}] |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--compare", required=True, help="the compare_controllers.py folder for the static regime")
    ap.add_argument("--sensitivity", required=True, help="the constant_sensitivity.py folder")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    cmp_dir = pathlib.Path(a.compare)
    seeds = by_controller(cmp_dir / "per_episode.csv", "static")
    ext = by_controller(pathlib.Path(a.sensitivity) / "per_episode.csv", "static")
    val = json.loads((cmp_dir / "selection.json").read_text(encoding="utf-8"))["static"]["ppo_val_return"]
    r = analyse(seeds, ext, val)
    md = render(r)
    pathlib.Path(a.out).write_text(md, encoding="utf-8", newline="\n")
    print(md.encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
