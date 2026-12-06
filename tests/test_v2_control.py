"""Version 2 controller and plant features (docs/V2_PLAN.md phase 4): opt-in, default off, so the base twin is unchanged."""

import math

import numpy as np
import pytest

from controllers.feedforward import FeedforwardModel
from controllers.pid import PID, PIDParams
from models.factory import build_twin_from_config
from models.gearbox import Backlash, Gearbox, GearboxParams
from models.joint import Joint, JointParams
from models.motors import load_base_config
from models.trajectory import Trapezoid

DT = 1e-3


def pid(**kw):
    base = dict(Kp=2.0, Ki=5.0, Kd=0.1, dt=DT, output_min=-1e9, output_max=1e9)
    base.update(kw)
    return PID(PIDParams(**base))


def loaded(**kw):
    return Joint(JointParams(payload_mass_kg=1.0, arm_length_m=0.1, gravity_on=True, **kw))


def run(cfg, joint, ff=None, gains=(15.0, 0.0, 0.3), ref_deg=90.0, n=2000, traj=None):
    tw = build_twin_from_config(cfg, *gains, joint=joint, feedforward=ff)
    out = []
    for k in range(n):
        r, w, a = (math.radians(ref_deg), 0.0, 0.0) if traj is None else traj(k * DT)
        out.append(tw.step(r, w, a))
    return {key: np.array([o[key] for o in out]) for key in out[0]}


def test_defaults_are_off_in_the_yaml():
    cfg = load_base_config()
    assert cfg["gearbox"]["directional_efficiency"] is False and cfg["gearbox"]["backlash_deg"] == 0.0
    assert cfg["controller"]["derivative_on_measurement"] is False and cfg["controller"]["bumpless_ki"] is False


def test_derivative_on_measurement_has_no_setpoint_kick():
    plain, dom = pid(Ki=0.0), pid(Ki=0.0, derivative_on_measurement=True)
    assert plain.step(1.0) > 2.0 * 1.0 + 5.0                      # the D term spikes on the step
    assert dom.step(1.0, measurement=0.0) == pytest.approx(2.0)   # only P
    u = dom.step(1.0, measurement=0.01)                           # the joint moving toward the target is damped
    assert u < 2.0
    with pytest.raises(ValueError):
        dom.step(1.0)


def test_bumpless_ki_change_does_not_step_the_output():
    for bumpless, jumps in ((False, True), (True, False)):
        c = pid(Kd=0.0, bumpless_ki=bumpless)
        for _ in range(500):
            c.step(1.0)
        before = c.step(1.0)
        c.p.Ki = 50.0
        after = c.step(1.0)
        assert (after - before > 5.0) if jumps else (after - before == pytest.approx(50.0 * DT))


def test_bumpless_and_plain_pid_agree_for_constant_gains():
    a, b = pid(), pid(bumpless_ki=True)
    rng = np.random.default_rng(0)
    for e in rng.normal(size=200):
        assert a.step(e) == pytest.approx(b.step(e), rel=1e-9, abs=1e-9)


def test_feedforward_holds_gravity_without_integral_action():
    cfg = load_base_config()
    plain = run(cfg, loaded())
    comp = run(cfg, loaded(), ff=FeedforwardModel.from_cfg(cfg, loaded()))
    sse_plain = abs(90.0 - math.degrees(plain["theta_out"][-1]))
    sse_comp = abs(90.0 - math.degrees(comp["theta_out"][-1]))
    assert sse_plain > 10.0 and sse_comp < 0.5


def test_feedforward_of_a_perfect_model_follows_a_trajectory_closely():
    cfg = load_base_config()
    j = loaded()
    traj = Trapezoid(0.0, math.radians(90.0), v_max=2.0, a_max=8.0)
    comp = run(cfg, loaded(), ff=FeedforwardModel.from_cfg(cfg, j), traj=traj)
    ref = np.array([traj(k * DT)[0] for k in range(1, 2001)])
    assert math.degrees(np.sqrt(np.mean((comp["theta_out"] - ref) ** 2))) < 1.0


def test_trapezoid_respects_its_limits_and_ends_at_the_goal():
    for start, goal in ((0.0, 1.5), (1.0, -0.5), (0.0, 0.01)):
        tr = Trapezoid(start, goal, v_max=2.0, a_max=10.0)
        t = np.arange(0.0, tr.duration + 0.2, 1e-4)
        p, v, a = np.array([tr(x) for x in t]).T
        assert p[0] == start and p[-1] == goal
        assert np.max(np.abs(v)) <= 2.0 + 1e-9 and np.max(np.abs(a)) <= 10.0 + 1e-9
        assert np.max(np.abs(np.diff(p) / 1e-4)) <= 2.0 + 1e-6               # position is continuous
        assert np.all(np.diff(p) * np.sign(goal - start) >= -1e-12)          # monotonic
    with pytest.raises(ValueError):
        Trapezoid(0, 1, 0, 1)


def test_directional_efficiency_makes_back_driving_cheaper_to_hold():
    g = Gearbox(GearboxParams(ratio=180.0, efficiency=0.8, directional_efficiency=True))
    drive = g.reflect_load_torque_to_motor(1.0, omega_out=1.0)           # load opposes motion
    back = g.reflect_load_torque_to_motor(1.0, omega_out=-1.0)           # load drives the motor
    assert drive == pytest.approx(1.0 / (180 * 0.8), rel=1e-9) and back == pytest.approx(0.8 / 180, rel=1e-9)
    assert g.reflect_load_torque_to_motor(-1.0, omega_out=-1.0) == pytest.approx(-drive)
    off = Gearbox(GearboxParams(ratio=180.0, efficiency=0.8))
    assert off.reflect_load_torque_to_motor(1.0, omega_out=-1.0) == off.reflect_load_torque_to_motor(1.0)


def test_backlash_play_operator():
    b = Backlash(0.1)
    assert b.update(0.04) == 0.0                         # inside the gap
    assert b.update(0.30) == pytest.approx(0.25)         # pushed from behind
    assert b.update(0.22) == pytest.approx(0.25)         # reversing: stays until the other face arrives
    assert b.update(0.0) == pytest.approx(0.05)
    b.reset()
    assert b.position == 0.0


def test_backlash_in_the_twin_shows_up_in_the_final_error():
    cfg = load_base_config()
    exact = run(cfg, Joint(), n=3000)
    cfg["gearbox"]["backlash_deg"] = 2.0
    sloppy = run(cfg, Joint(), n=3000)
    err = lambda r: abs(90.0 - math.degrees(r["theta_out"][-1]))    # noqa: E731
    assert err(exact) < 0.2 and err(sloppy) < 2.5
    assert not np.array_equal(exact["theta_out"], sloppy["theta_out"])


def test_feedforward_study_smoke(tmp_path):
    from simulation.feedforward_study import main

    assert main(["--smoke", "--workers", "2", "--out-dir", str(tmp_path)]) == 0
    assert (tmp_path / "summary.md").read_text(encoding="utf-8").count("(primary)") == 1
    assert (tmp_path / "manifest.json").exists()


def test_study_scenarios_are_reproducible_and_feasible():
    from models.feasibility import feasibility
    from simulation.feedforward_study import scenario

    cfg = load_base_config()
    for level in ("identified", "datasheet"):
        a, b = scenario(cfg, level, 41000), scenario(cfg, level, 41000)
        assert a == b and feasibility(cfg, a["mass"], a["length"], a["target"])["margin_path"] >= 1.5


def test_a_controller_with_only_step_error_still_drives_the_twin():
    class Relay:
        def step(self, error):
            return 3.0 if error > 0 else -3.0

        def reset(self):
            pass

    tw = build_twin_from_config(load_base_config(), 1.0, 0.0, 0.0)
    tw.pid = Relay()
    assert tw.step(1.0)["V_cmd"] == 3.0


def test_derivative_on_measurement_is_wired_through_the_factory():
    cfg = load_base_config()
    kick = build_twin_from_config(cfg, 1.0, 0.0, 0.3).step(1.0)["V_cmd"]
    cfg["controller"]["derivative_on_measurement"] = True
    assert build_twin_from_config(cfg, 1.0, 0.0, 0.3).step(1.0)["V_cmd"] == pytest.approx(1.0) and kick > 10.0
