import math

import numpy as np
import pytest

from models.dc_motor import DCMotor, DCMotorParams
from tuning import benchmark, stiction, stress, universal


def motor():
    return DCMotor(DCMotorParams(R=2.0, L=0.0, Kt=0.02, Ke=0.02, Jm=1e-5, Bm=1e-6))


def test_a_stuck_shaft_stays_stuck_below_breakaway_and_moves_above_it():
    m = stiction.StictionMotor(motor(), sliding_Nm=0.004, breakaway_Nm=0.006)
    rest = np.zeros(3)
    below = 0.9 * 0.006 / 0.02 * 2.0          # voltage whose stall torque is 90 % of breakaway
    assert np.all(m.step(rest, 1e-3, below, 0.0) == rest)
    moved = m.step(rest, 1e-3, 2.0 * below, 0.0)
    assert moved[1] > 0.0 and moved[2] > 0.0
    assert m.step(rest, 1e-3, -2.0 * below, 0.0)[1] < 0.0


def test_sliding_friction_stops_a_coasting_shaft_and_never_reverses_it():
    m = stiction.StictionMotor(motor(), sliding_Nm=0.004, breakaway_Nm=0.006)
    s = np.array([0.0, 20.0, 0.0])
    speeds = []
    for _ in range(500):
        s = m.step(s, 1e-3, 0.0, 0.0)
        speeds.append(s[1])
    assert speeds[-1] == 0.0 and min(speeds) >= 0.0


def test_without_friction_the_wrapper_changes_nothing():
    plain, wrapped = motor(), stiction.StictionMotor(motor(), 0.0, 0.0)
    a = b = np.zeros(3)
    for _ in range(200):
        a, b = plain.step(a, 1e-3, 3.0, 0.0), wrapped.step(b, 1e-3, 3.0, 0.0)
    assert b == pytest.approx(a)


def test_stiction_leaves_a_larger_error_than_no_friction_in_the_closed_loop():
    for seed, fam, true_cfg, est_cfg, load in benchmark.universal_cases(1000, 1, families=("ratio1",)):
        gains = universal.universal_gains(benchmark.linear_plant(est_cfg, load), load, universal.load_fitted()[0])
        free = stiction.simulate(true_cfg, load, gains, 0.0, None, seed)
        stuck = stiction.simulate(true_cfg, load, gains, 0.2, None, seed)
        assert stuck["sse"] > free["sse"] and math.isfinite(stuck["swing"])


def test_the_stick_slip_loop_reproduces_the_textbook_friction_error_and_the_smooth_model_does_not():
    from models.factory import build_twin_from_config
    from models.joint import Joint, JointParams

    for seed, fam, true_cfg, est_cfg, load in benchmark.universal_cases(1000, 1, families=("ratio1",)):
        gains = universal.universal_gains(benchmark.linear_plant(est_cfg, load), load, universal.load_fitted()[0])
        tau = 0.10 * stress.stall_torque_out(true_cfg)
        expected = math.degrees(universal.friction_error_rad(gains[0], stress.stall_torque_out(true_cfg) / true_cfg["supply"]["V_rated"], tau))
        assert stiction.simulate(true_cfg, load, gains, 0.10, None, seed, breakaway=1.0, extras=False)["sse"] == pytest.approx(expected, rel=0.05)
        joint = Joint(JointParams(payload_mass_kg=load.payload_nominal_kg, arm_length_m=load.arm_length_m, tau_coulomb=tau))
        tw = build_twin_from_config(true_cfg, *gains, joint=joint, noise_counts=0.0, seed=seed)
        y = np.degrees(tw.run(math.radians(90.0), int(round(true_cfg["simulation"]["run_duration_s"] / tw.dt)))["theta_out"])
        assert float(np.mean(np.abs(y[-len(y) // 10:] - 90.0))) < 0.5 * expected


def test_rows_cover_both_parts_and_the_guards():
    assert [d for t, d in stiction.CASES if t == 0.0] == [0.05, 0.10, 0.20]
    rows = stiction.evaluate(1000, 1, cases=((0.10, 0.10), (0.0, 0.05)))
    assert {r["method"] for r in rows if r["part"] == "remedy"} == set(stiction.METHODS)
    assert {r["level"] for r in rows if r["part"] == "stress"} == set(stiction.STRESS_CONDITIONS)
    assert [q["n_cases"] for q in stiction.primary(rows)] == [3, 3, 3]
    assert {g["a"] for g in stiction.guards(rows)} == set(stiction.METHODS[1:])
    assert set(stiction.decide(rows)) == {"restore_integral_branch", "offer_compensation", "compensation_fraction"}
    assert "Pre-set rules give" in stiction.render(rows, dict(motors=1, first_seed=1000, breakaway=1.5))
