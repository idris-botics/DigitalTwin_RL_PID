"""The two-mass model is checked against physics before anything is concluded from it."""

import math

import numpy as np
import pytest

from models.dc_motor import DCMotor, DCMotorParams
from tuning import backlash_check as bc
from tuning import benchmark, universal

N, JL = 100.0, 2e-2


def two_mass(play_deg, R=2.0, K=0.02, Bm=1e-6, k=200.0, c=1.0):
    return bc.TwoMassMotor(DCMotor(DCMotorParams(R=R, L=0.0, Kt=K, Ke=K, Jm=1e-5, Bm=Bm)), N, JL, math.radians(play_deg), k, c)


def test_momentum_is_conserved_through_an_impact():
    m = two_mass(2.0, K=1e-12, Bm=0.0)                       # no electrical or viscous torque: rotor and load only push each other
    state = np.array([0.0, 50.0, 0.0])
    total = lambda s: m.p.Jm * N ** 2 * (s[1] / N) + JL * m.omega
    start = total(state)
    for _ in range(1000):
        state = m.step(state, 1e-3, 0.0, 0.0)
    assert m.omega > 0.0                                     # the teeth did meet
    assert total(state) == pytest.approx(start, rel=1e-6)


def test_the_load_coasts_inside_the_gap():
    m = two_mass(60.0)
    m.omega = 0.1
    state = np.zeros(3)
    for _ in range(100):
        state = m.step(state, 1e-3, 0.0, 0.0)
    assert m.omega == 0.1 and m.theta == pytest.approx(0.01, rel=1e-6)


def case(seed=1000, family="ratio1"):
    for _, _, true_cfg, est_cfg, load in benchmark.universal_cases(seed, 1, families=(family,)):
        return true_cfg, load, universal.universal_gains(benchmark.linear_plant(est_cfg, load), load, universal.load_fitted()[0])


def test_without_play_the_two_mass_loop_matches_the_rigid_twin():
    cfg, load, gains = case()
    run = lambda model: np.degrees(bc.build(cfg, load, gains, 0.0, model, "output").run(math.radians(90.0), 1000)["theta_out"])
    rigid, two = run("kinematic"), run("two_mass")
    assert np.max(np.abs(rigid - two)) < 1.0 and abs(rigid[-1] - two[-1]) < 0.05


def test_a_motor_side_encoder_leaves_half_the_play_as_joint_error():
    cfg, load, gains = case()
    for play in (1.0, 2.0):
        for model in ("kinematic", "two_mass"):
            m = bc.simulate(cfg, load, gains, play, model, "motor")
            assert m["sse"] == pytest.approx(play / 2.0, abs=0.1), (play, model)
    assert bc.simulate(cfg, load, gains, 1.0, "kinematic", "output")["sse"] < 0.1
