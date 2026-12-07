"""Stress test B3 (tuning/stress.py)."""

import math

import numpy as np
import pytest

from models.motors import load_base_config
from tuning import benchmark, optimize, stress, universal, zoo


def case(seed=1000, family="ratio1"):
    for s, fam, true_cfg, est_cfg, load in benchmark.universal_cases(seed, 1):
        if fam == family:
            return true_cfg, est_cfg, load


def test_ideal_twin_agrees_with_the_batch_simulator():
    true_cfg, est_cfg, load = case()
    g = universal.universal_gains(benchmark.linear_plant(est_cfg, load), load, universal.load_fitted()[0])
    m = stress.simulate(true_cfg, load, g, "ideal", 0)
    ev = optimize.evaluate(true_cfg, load, np.array([g]), optimize.contexts(load), optimize.plant_arrays(true_cfg, None, 1))
    assert m["settle"] == pytest.approx(float(ev["metrics"]["settle"][0, 0]), abs=0.01)
    assert m["overshoot"] == pytest.approx(float(ev["metrics"]["overshoot"][0, 0]), abs=0.2)


def test_nonidealities_change_the_response_and_do_not_leak_into_the_config():
    true_cfg, est_cfg, load = case()
    weak = (2.0, 0.0, 0.0)
    ideal = stress.simulate(true_cfg, load, weak, "ideal", 0)
    friction = stress.simulate(true_cfg, load, weak, "friction", 0)
    assert friction["sse"] > ideal["sse"]
    assert true_cfg["gearbox"].get("backlash_deg", 0.0) == 0.0


def test_declaring_friction_switches_integral_action_on_for_free_loads_only_in_that_variant():
    true_cfg, est_cfg, load = case()
    g = stress.gains_for_methods(est_cfg, load, 0.1)
    assert g["universal"][1] == 0.0 and g["universal_declared"][1] > 0.0


def test_meets_needs_every_criterion():
    _, _, load = case()
    good = dict(overshoot=1.0, settle=0.5, sse=0.1)
    assert stress.meets(good, load)
    for k, v in (("overshoot", 6.0), ("settle", 1.5), ("sse", 0.6), ("settle", math.nan)):
        assert not stress.meets(dict(good, **{k: v}), load)


def test_mcnemar_counts_discordant_pairs():
    rows = [dict(seed=s, family="ratio0", condition="all", method=m, meets=v) for s, a, b in ((1, 1, 0), (2, 1, 1), (3, 1, 0), (4, 0, 1)) for m, v in (("a", a), ("b", b))]
    q = stress.mcnemar(rows, "a", "b", "all", ("ratio0",))
    assert (q["a_only"], q["b_only"], q["n"]) == (2, 1, 4) and q["diff"] == pytest.approx(0.25)
    assert q["lo"] <= q["diff"] <= q["hi"]


def test_evaluate_and_render_run_on_one_motor():
    rows = stress.evaluate(1000, 1)
    assert len(rows) == 4 * len(stress.CONDITIONS) * len(stress.METHODS)
    md = stress.render(rows, dict(cases=4, motors=1, first_seed=1000))
    assert "McNemar" in md and "Meeting the spec per condition" in md
