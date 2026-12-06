"""POST HOC diagnosis for v5 (PRE-VALIDATION, simulated): did the policy fail to learn, or learn a different objective?

The v3/v5 experiments train with an extra in-band term (``reward.w_band: 1.0``) that the evaluation return does not contain. Because a zero
residual action reproduces the reference constant, each policy can be compared with "do nothing" under both rewards. VALIDATION seeds only
(40000+); no test seed is touched and nothing is selected or tuned from this.

    python simulation/reward_gap_check.py --policy-dir rl/policies/ppo_v5 --plant spanning --out results/v5_reward_gap.md
"""

from __future__ import annotations

import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from simulation.compare_controllers import PLANT_PROFILES, VAL_SEED0, load_ppo, make_env, run_episode, set_plant, set_scoring  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy-dir", default="rl/policies/ppo_v5")
    ap.add_argument("--plant", default="spanning", choices=list(PLANT_PROFILES))
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--train-w-band", type=float, default=1.0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    set_scoring("corrected")
    set_plant(a.plant)
    policies = load_ppo(pathlib.Path(a.policy_dir), "selected")
    seeds = [VAL_SEED0 + i for i in range(a.n)]
    L = ["# Training reward against evaluation return (POST HOC, PRE-VALIDATION, simulated)", "",
         f"Validation seeds {seeds[0]}..{seeds[-1]}. \"Zero action\" holds the residual reference gains. Mean over scenarios (all, feasible or not); "
         "median and share refer to the paired difference policy minus zero action. Higher is better.", "",
         "| regime | reward | zero action mean | policy | policy mean | median difference | share of scenarios better |", "|---|---|---|---|---|---|---|"]
    for reg in ("static", "changes"):
        for label, w in (("evaluation (w_band 0)", 0.0), (f"training (w_band {a.train_w_band:g})", a.train_w_band)):
            zero = None
            for name, p in policies.items():
                env = make_env(reg, p["overrides"], action_mode=p["action_mode"], n_stack=p["n_stack"])
                env.e["reward"] = dict(env.e["reward"], w_band=w)
                if zero is None:
                    zero = np.array([run_episode(env, s, policy=lambda o: np.zeros(3, dtype=np.float32))["ret"] for s in seeds])
                r = np.array([run_episode(env, s, policy=p["predict"])["ret"] for s in seeds])
                d = r - zero
                L.append(f"| {reg} | {label} | {zero.mean():.3f} | {name} | {r.mean():.3f} | {np.median(d):+.3f} | {100 * (d > 0).mean():.0f} % |")
    pathlib.Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
