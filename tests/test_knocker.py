import math

import pytest

from controllers.knocker import Knocker
from tuning import impulsive


def make():
    return Knocker(dt=0.001, band_rad=0.01, move_tol_rad=0.002, start_volts=0.2, max_volts=1.0, wait_s=0.01, pulse_s=0.005, growth=2.0)


def test_silent_inside_the_band_and_while_moving():
    k = make()
    assert all(k(0.0, 0.005) == 0.0 for _ in range(50))            # error inside the band
    k.reset()
    out = [k(0.001 * i, 1.0) for i in range(60)]                    # moving 1 mrad per step: never stuck
    assert all(v == 0.0 for v in out)


def test_stuck_joint_gets_growing_pulses_in_the_direction_of_the_error():
    k = make()
    out = [k(0.0, 0.5) for _ in range(200)]
    pulses = [v for i, v in enumerate(out) if v != 0.0 and (i == 0 or out[i - 1] == 0.0)]
    assert len(pulses) >= 3 and all(v > 0 for v in out if v != 0.0)
    assert pulses[0] == pytest.approx(0.2) and pulses[1] == pytest.approx(0.4) and max(out) <= 1.0 + 1e-12
    k.reset()
    assert min(k(0.0, -0.5) for _ in range(200)) < 0                # negative error, negative pulse


def test_amplitude_restarts_when_the_error_is_inside_the_band_and_reset_clears_state():
    k = make()
    [k(0.0, 0.5) for _ in range(100)]
    assert k._amp > k.v0
    k(0.0, 0.001)
    assert k._amp == k.v0
    [k(0.0, 0.5) for _ in range(100)]
    k.reset()
    assert k._amp == k.v0 and k._left == 0


def test_invalid_settings_and_standard_values():
    with pytest.raises(ValueError):
        Knocker(0.001, 0.0, 0.001, 0.1, 1.0)
    k = Knocker.standard(0.001, math.radians(0.5), 12.0)
    assert k.v0 == pytest.approx(0.24) and k.vmax == pytest.approx(4.8) and k.band == pytest.approx(math.radians(0.25))


def test_knocker_removes_the_stick_slip_error_that_pd_leaves():
    rows = impulsive.evaluate(1000, 1, levels=(0.10,))
    by = {(r["family"], r["method"]): r for r in rows}
    assert {r["method"] for r in rows} == set(impulsive.METHODS)
    for fam in {r["family"] for r in rows}:
        assert by[(fam, "knock")]["sse"] < by[(fam, "none")]["sse"]
    assert "Pre-set rules" in impulsive.render(rows + impulsive.evaluate(1000, 1, levels=(0.0,)), dict(motors=1, first_seed=1000))
