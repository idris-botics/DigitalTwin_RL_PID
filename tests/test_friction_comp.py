"""Half-strength friction compensation (controllers/feedforward.py) and experiment B5 (tuning/friction_comp.py)."""

import math

import pytest

from controllers.feedforward import FRICTION_FRACTION, FrictionCompensation, friction_compensation_volts
from tuning import benchmark, friction_comp


def test_volts_are_half_of_the_friction_equivalent_by_default():
    assert friction_compensation_volts(0.4, 0.2) == pytest.approx(FRICTION_FRACTION * 2.0)
    assert friction_compensation_volts(-1.0, 0.2) == 0.0


def test_term_is_linear_inside_the_zone_saturates_outside_and_is_odd():
    c = FrictionCompensation(2.0, 0.01)
    assert c(0.0, 0.005) == pytest.approx(1.0) and c(0.0, 1.0) == pytest.approx(2.0) and c(0.005, 0.0) == pytest.approx(-1.0) and c(0.3, 0.3) == 0.0
    with pytest.raises(ValueError):
        FrictionCompensation(1.0, 0.0)


def test_compensation_reduces_the_friction_error_on_a_training_motor():
    for seed, fam, true_cfg, est_cfg, load in benchmark.universal_cases(1000, 1, families=("ratio1",)):
        gains = (3.0, 0.0, 0.05)                                    # a soft loop, so friction leaves a visible error
        plain = friction_comp.simulate(true_cfg, load, gains, 0.10, None, 0)
        comp = friction_comp.simulate(true_cfg, load, gains, 0.10, friction_comp.compensator(est_cfg, load, 0.10), 0)
        assert comp["sse"] < plain["sse"]


def test_evaluate_and_render_on_one_motor():
    rows = friction_comp.evaluate(1000, 1, cases=((0.10, 0.10), (0.0, 0.05)))
    assert len(rows) == 3 * 2 * 2
    md = friction_comp.render(rows, dict(cases=3, motors=1, first_seed=1000))
    assert "guard" in md and "Primary" in md
    assert math.isfinite(friction_comp.primary(rows)["diff"])
