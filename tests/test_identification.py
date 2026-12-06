"""Bench-test identification and relay autotuning (tuning/identify.py, tuning/identification_eval.py)."""

import dataclasses
import math

import numpy as np
import pytest

from models.motors import load_base_config
from tuning import analytic, benchmark, identification_eval, identify, published, zoo


def _plant(seed=1002, ratio=1.0):
    m = zoo.make_motor(seed)
    cfg = zoo.cfg_from_truth(m, load_base_config())
    return cfg, m, benchmark.make_load(m, ratio), benchmark.linear_plant(cfg, benchmark.make_load(m, ratio))


def test_step_identification_recovers_the_plant_without_noise_even_from_a_poor_hint():
    _, _, _, p = _plant()
    hint = dataclasses.replace(p, b=p.b * 2.0, a=p.a / 2.0)
    fit, info = identify.step_identification(p, hint, np.random.default_rng(0), identify.BenchNoise(0.0))
    assert fit.b == pytest.approx(p.b, rel=0.02) and fit.a == pytest.approx(p.a, rel=0.02)
    assert info["amp_frac"] <= identify.AMP_FRAC and info["duration_s"] < 5.0


def test_step_identification_never_sees_the_true_coefficients():
    """With a hint that is wrong and a test too weak to move the output the estimate stays near the hint (it is not read off the truth)."""
    _, _, _, p = _plant()
    weak = dataclasses.replace(p, lsb_rad=1e3)                     # an encoder that cannot see anything: measurements are all zero
    hint = dataclasses.replace(p, b=p.b * 3.0)
    fit, _ = identify.step_identification(weak, hint, np.random.default_rng(0), identify.BenchNoise(0.0))
    assert abs(fit.b / p.b - 1.0) > 0.5


def test_relay_test_is_near_the_ultimate_gain_and_period():
    _, _, _, p = _plant(1005, 0.0)
    ku, tu, info = identify.relay_test(p, np.random.default_rng(0), identify.BenchNoise(0.5))
    ku0, tu0 = analytic.ultimate_gain(p)
    assert 0.6 < ku / ku0 < 1.4 and 0.7 < tu / tu0 < 1.5
    assert info["cycles"] >= 6


def test_relay_test_reports_failure_instead_of_inventing_numbers():
    _, _, _, p = _plant()
    dead = dataclasses.replace(p, b=p.b * 1e-9)
    with pytest.raises(ValueError):
        identify.relay_test(dead, np.random.default_rng(0))


def test_ultimate_rules_match_the_plant_based_rules():
    _, _, load, p = _plant()
    ku, tu = analytic.ultimate_gain(p)
    for name, rule in published.ULTIMATE_RULES.items():
        assert rule(ku, tu) == pytest.approx(published.ALL[name](p, load))


def test_run_case_accepts_extra_plants_and_fixed_gains():
    cfg, m, load, p = _plant()
    rows = benchmark.run_case(cfg, None, load, with_reference=False, extra_plants={"identified": p},
                              fixed_gains={("relay", "tyreus_luyben"): (1.0, 0.1, 0.01), ("relay", "zn_closed_loop"): "relay test failed: swing 2 LSB"})
    got = {(r["information"], r["method"]): r for r in rows}
    assert ("identified", "pole_placement_design") in got and got[("identified", "tyreus_luyben")]["applied"] == 1
    assert got[("relay", "tyreus_luyben")]["applied"] == 1
    bad = got[("relay", "zn_closed_loop")]
    assert bad["applied"] == 0 and bad["meets"] == 0 and "relay" in bad["note"]


def test_noise_is_deterministic_per_case():
    cfg, m, load, p = _plant()
    a = identification_eval.bench(1, "ratio1", cfg, cfg, load, identify.BenchNoise(0.5))
    b = identification_eval.bench(1, "ratio1", cfg, cfg, load, identify.BenchNoise(0.5))
    assert a[2] == b[2] and a[1] == b[1]


def test_paired_and_render_run_on_a_tiny_evaluation():
    rows = identification_eval.evaluate(1000, 1, identify.BenchNoise(0.5), with_reference=False)
    assert {r["information"] for r in rows} >= {"datasheet", "identified", "relay", "true"}
    md = identification_eval.render(rows, "tyreus_luyben", dict(cases=4, motors=1, first_seed=1000, noise=0.5))
    assert "Primary" in md and "Test accuracy" in md and "relay tyreus_luyben" in md
    q = identification_eval.paired(rows, ("datasheet", "universal"), ("identified", "universal"), benchmark.FAMILIES)
    assert q is None or math.isfinite(q["median"])
