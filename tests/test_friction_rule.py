"""Experiment B4 (tuning/friction_rule.py) and the friction helpers of the universal law."""

import dataclasses
import math

import pytest

from tuning import benchmark, friction_rule, universal


def case():
    for s, fam, true_cfg, est_cfg, load in benchmark.universal_cases(1000, 1):
        if fam == "ratio1":
            return true_cfg, est_cfg, load


def test_friction_error_is_the_torque_balance():
    assert universal.friction_error_rad(10.0, 0.5, 0.05) == pytest.approx(0.01)


def test_conditional_rule_adds_integral_action_only_when_the_error_would_exceed_accuracy():
    _, est_cfg, load = case()
    plant = benchmark.linear_plant(est_cfg, load)
    params = universal.load_fitted()[0]
    tiny = universal.universal_gains_v2(plant, dataclasses.replace(load, coulomb=1e-9), params, 1.0)
    huge = universal.universal_gains_v2(plant, dataclasses.replace(load, coulomb=1e9), params, 1.0)
    assert tiny[1] == 0.0 and huge[1] > 0.0


def test_study_methods_differ_only_in_integral_action_and_levels_are_applied():
    _, est_cfg, load = case()
    g = friction_rule.gains(est_cfg, load, 0.10, universal.load_fitted()[0])
    assert g["undeclared"][1] == 0.0 and g["always"][1] > 0.0
    assert friction_rule.gains(est_cfg, load, 0.0, universal.load_fitted()[0])["always"][1] == 0.0


def test_evaluate_and_render_on_one_motor():
    rows = friction_rule.evaluate(1000, 1, levels=(0.0, 0.02, 0.10, 0.20))
    assert len(rows) == 3 * 4 * len(friction_rule.METHODS)
    md = friction_rule.render(rows, dict(cases=3, motors=1, first_seed=1000))
    assert "undeclared - always" in md
    assert math.isfinite(friction_rule.primary(rows)[0]["diff"])


def test_the_law_ignores_declared_friction_but_keeps_integral_action_for_gravity():
    _, est_cfg, load = case()
    plant = benchmark.linear_plant(est_cfg, load)
    params = universal.load_fitted()[0]
    assert universal.universal_gains(plant, dataclasses.replace(load, coulomb=1.0), params, integral_on_friction=False) == universal.universal_gains(plant, load, params)
    assert universal.universal_gains(plant, dataclasses.replace(load, coulomb=1.0), params)[1] > 0.0
    assert universal.universal_gains(plant, dataclasses.replace(load, gravity=True), params)[1] > 0.0
