"""Extended validation search for the best constant gains (the reference of a residual policy). Validation seeds 40000+ only; no test seed.

    python tools/search_constant.py --plant spanning --regime static --out results/v5/residual_base.json
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation import rawlog  # noqa: E402
from simulation.compare_controllers import PLANT_PROFILES, VAL_SEED0, select_best_constant, set_plant  # noqa: E402
from simulation.constant_sensitivity import ext_constant  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plant", default="spanning", choices=list(PLANT_PROFILES))
    ap.add_argument("--regime", default="static")
    ap.add_argument("--n-val", type=int, default=40)
    ap.add_argument("--random-candidates", type=int, default=150)
    ap.add_argument("--nm-evals", type=int, default=100)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    set_plant(a.plant)
    base, bval, n0 = select_best_constant(a.regime, a.n_val, 48, 2)
    g, v, n = ext_constant(a.regime, a.n_val, a.random_candidates, a.nm_evals, base)
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = dict(plant=a.plant, regime=a.regime, validation_seeds=[VAL_SEED0, VAL_SEED0 + a.n_val - 1], original_budget=dict(gains=[float(x) for x in base], val_return=bval, evaluations=n0),
               extended=dict(gains=[float(x) for x in g], val_return=v, evaluations=n), commit=rawlog.git_commit())
    out.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(doc, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
