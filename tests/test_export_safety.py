"""A load's limits must reach the code that would drive a motor."""

import dataclasses
import math

import numpy as np
import pytest

from models.motors import load_base_config
from tuning import closing, export
from tuning.loads import LoadError, check_drivable, load_load, voltage_limit
from tuning.recommend import recommend, verify_in_twin

FAST = dict(seed=0, popsize=6, maxiter=4, restarts=1, n_train_plants=4, n_test_plants=4)


@pytest.fixture(scope="module")
def rec():
    return recommend("rmcs_3070", "bare_shaft", **FAST)


def capped(rec, volts):
    return dataclasses.replace(rec, load=dataclasses.replace(rec.load, max_voltage_V=volts))


def test_the_exported_controller_never_exceeds_the_loads_voltage_limit(rec):
    ns = {}
    exec(compile(export.to_python(capped(rec, 6.0), date="2026-01-01"), "x.py", "exec"), ns)   # noqa: S102 - our own generated code
    ctl = ns["Controller"]()
    assert ns["V_MAX"] == 6.0 and max(abs(ctl.step(e)) for e in (10.0, -10.0, 10.0)) <= 6.0
    assert "#define V_MAX   6.0" in export.to_c(capped(rec, 6.0))
    sketch = export.to_arduino(capped(rec, 6.0))
    assert f"SUPPLY_V = {rec.cfg['supply']['V_rated']!r}" in sketch                           # PWM scaling stays the supply voltage
    assert voltage_limit(rec.cfg, capped(rec, 99.0).load) == rec.cfg["supply"]["V_rated"]      # never above the supply


def test_the_twin_check_uses_the_same_limit(rec):
    free, low = verify_in_twin(rec), verify_in_twin(capped(rec, 2.0))
    assert free != low


def test_the_sketch_starts_disabled_and_reads_the_counter_atomically(rec):
    sketch = export.to_arduino(rec)
    assert "bool enabled = false;" in sketch
    assert sketch.index("noInterrupts();") < sketch.index("long counts = encoderCounts;") < sketch.index("interrupts();\n    if (!enabled)")
    assert sketch.index("if (!enabled)") < sketch.index("pid_step(&pid, error)")


def test_export_refuses_controller_features_it_does_not_implement(rec):
    cfg = {**rec.cfg, "controller": {**rec.cfg.get("controller", {}), "derivative_on_measurement": True}}
    for fn in (export.to_python, export.to_c, export.to_arduino):
        with pytest.raises(ValueError, match="derivative_on_measurement"):
            fn(dataclasses.replace(rec, cfg=cfg))


def test_feasibility_counts_the_voltage_limit_and_the_weight_of_the_arm():
    cfg = load_base_config()
    arm = load_load("arm_1kg_10cm")
    check_drivable(cfg, arm)
    with pytest.raises(LoadError, match="cannot be driven"):
        check_drivable(cfg, dataclasses.replace(arm, max_voltage_V=0.5))
    bare = check_drivable(cfg, arm)[-1]["tau_hold_peak"]
    armed = check_drivable(cfg, dataclasses.replace(arm, arm_mass_kg=0.4))[-1]["tau_hold_peak"]
    assert armed - bare == pytest.approx(0.4 * 9.81 * arm.arm_length_m / 2.0)


def test_a_non_positive_voltage_limit_is_refused(tmp_path):
    f = tmp_path / "bad.yaml"
    f.write_text("id: bad\nload:\n  arm_length_m: 0.1\n  payload_mass_kg: 0.1\ntask:\n  max_voltage_V: 0\n", encoding="utf-8")
    with pytest.raises(LoadError, match="must be positive"):
        load_load(str(f))


def test_the_simulated_relay_test_includes_the_whole_load():
    cfg = load_base_config()
    light = load_load("arm_1kg_10cm")
    heavy_arm = dataclasses.replace(light, arm_mass_kg=2.0, gravity=False)
    run = lambda load: closing.simulate_relay(cfg, 3.0, math.radians(0.2), t_end=1.0, payload_kg=0.2, load=load)[1]
    assert not np.allclose(run(dataclasses.replace(light, gravity=False)), run(heavy_arm))
