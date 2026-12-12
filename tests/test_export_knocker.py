"""The exported PID + knocker must behave exactly like the simulated one (Python), and the C / Arduino text must carry the same constants (they are not compiled here)."""

import json
import math
import re

import numpy as np
import pytest

from controllers.knocker import Knocker
from models.derive import to_config
from models.factory import build_twin_from_config
from models.motors import load_base_config
from tuning import auto_tune, export_knocker, stiction, stress, zoo
from tuning.loads import load_load


@pytest.fixture(scope="module")
def report():
    seed = 5001
    return auto_tune.tune(zoo.make_datasheet(zoo.make_motor(seed), seed), load_load("bare_shaft"), motor_id="demo")


def _cfg():
    seed = 5001
    _, model = zoo.pipeline(zoo.make_datasheet(zoo.make_motor(seed), seed), "demo", auto_tune.ASSUMED_ANSWERS)
    return to_config(model, load_base_config())


def _run(cfg, gains, pid, ff, level):
    tw = build_twin_from_config(cfg, *gains, feedforward=ff, seed=3, noise_counts=1.0)
    if pid is not None:
        tw.pid = pid
    sliding = tw.gearbox.reflect_load_torque_to_motor(level * stress.stall_torque_out(cfg))
    tw.motor = stiction.StictionMotor(tw.motor, sliding, 1.5 * sliding)
    return tw.run(math.radians(30), 2500)


def test_exported_python_controller_and_knocker_reproduce_the_simulated_run_bit_for_bit(report):
    ns = {}
    exec(compile(export_knocker.to_python(report, date="2026-01-01"), "exported.py", "exec"), ns)       # noqa: S102 - our own generated code
    k, g = report["knocker"], report["knocker"]["pd_gains"]
    gains = (g["Kp"], g["Ki"], g["Kd"])
    cfg = _cfg()
    ref_knocker = Knocker(cfg["simulation"]["control_loop_dt_s"], k["band_rad"], k["move_tol_rad"], k["start_volts"], k["max_volts"], k["wait_s"], k["pulse_s"], k["growth"])
    a = _run(cfg, gains, None, ref_knocker, 0.10)
    ns["CONTROLLER"].reset(); ns["KNOCKER"].reset()
    b = _run(cfg, gains, ns["Controller"](), ns["KNOCKER"], 0.10)
    assert np.array_equal(a["theta_out"], b["theta_out"]) and np.array_equal(a["V_cmd"], b["V_cmd"])
    plain = _run(cfg, gains, None, None, 0.10)
    assert not np.array_equal(plain["V_cmd"], a["V_cmd"])                  # the knocker did act in this run
    assert ns["V_MAX"] == report["export_inputs"]["v_max"]


def test_the_exported_code_states_that_it_is_simulation_only(report):
    for text in (export_knocker.to_python(report), export_knocker.to_c(report), export_knocker.to_arduino(report)):
        assert "KNOCKER" in text.upper() and "RE-TUNE AFTER VALIDATION" in text and "Not validated on hardware" in text
    assert "NOT COMPILED" in export_knocker.to_c(report) and "NOT COMPILED" in export_knocker.to_arduino(report)


def test_c_text_carries_the_same_constants_and_is_balanced(report):
    c = export_knocker.to_c(report)
    k, ex = report["knocker"], report["export_inputs"]
    def define(name):
        return re.search(rf"#define {name}\s+(\S+)", c).group(1)
    assert float(define("KN_BAND_RAD")) == k["band_rad"] and float(define("KN_TOL_RAD")) == k["move_tol_rad"]
    assert float(define("KN_START_V")) == k["start_volts"] and float(define("KN_MAX_V")) == k["max_volts"] and float(define("V_MAX")) == ex["v_max"]
    ref = Knocker(ex["dt_s"], k["band_rad"], k["move_tol_rad"], k["start_volts"], k["max_volts"], k["wait_s"], k["pulse_s"], k["growth"])
    assert int(define("KN_N_WAIT")) == ref.n_wait and int(define("KN_N_PULSE")) == ref.n_pulse
    assert c.count("{") == c.count("}") and c.count("(") == c.count(")") and "nan" not in c.lower()
    ino = export_knocker.to_arduino(report)
    assert ino.count("{") == ino.count("}") and "knocker_step(&knocker" in ino and "pid_step(&pid, target - angle, ff)" in ino


def test_a_report_without_the_new_entries_is_refused(report):
    old = {k: v for k, v in report.items() if k != "export_inputs"}
    with pytest.raises(ValueError, match="current tuning.auto_tune"):
        export_knocker.to_python(old)


def test_cli_round_trip(report, tmp_path):
    src = tmp_path / "r.json"
    src.write_text(json.dumps(report, default=float), encoding="utf-8")
    out = tmp_path / "c.py"
    assert export_knocker.main([str(src), "--format", "py", "--out", str(out)]) == 0
    assert "class Knocker" in out.read_text(encoding="utf-8")


class _PortOfTheC:
    """The C ``knocker_step`` written line by line in Python (ring buffer and all), to check the algorithm of the C text against ``Knocker``; the C syntax itself is not checked."""

    def __init__(self, k, dt):
        self.band, self.tol, self.v0, self.vmax, self.g = k["band_rad"], k["move_tol_rad"], k["start_volts"], k["max_volts"], k["growth"]
        self.nw, self.np_ = Knocker(dt, self.band, self.tol, self.v0, self.vmax, k["wait_s"], k["pulse_s"], k["growth"]).n_wait, Knocker(dt, self.band, self.tol, self.v0, self.vmax, k["wait_s"], k["pulse_s"], k["growth"]).n_pulse
        self.hist = [0.0] * (self.nw + 1)
        self.count = self.head = self.left = self.cool = 0
        self.amp, self.sign, self.last = self.v0, 0.0, 0.0

    def step(self, theta_meas, theta_ref):
        err = theta_ref - theta_meas
        self.hist[self.head] = theta_meas
        self.head = (self.head + 1) % (self.nw + 1)
        if self.count < self.nw + 1:
            self.count += 1
        if self.left > 0:
            self.left -= 1
            if self.left == 0:
                self.cool, self.count, self.head = self.nw, 0, 0
            return self.sign * self.amp
        if abs(err) <= self.band:
            self.amp, self.last = self.v0, 0.0
            return 0.0
        if self.cool > 0:
            self.cool -= 1
            return 0.0
        if self.count <= self.nw:
            return 0.0
        sign = 1.0 if err > 0.0 else -1.0
        if self.last != 0.0 and sign != self.last:
            self.amp = self.amp / self.g
            if self.amp < self.v0:
                self.amp = self.v0
        oldest, newest = self.hist[self.head], self.hist[(self.head + self.nw) % (self.nw + 1)]
        if abs(newest - oldest) > self.tol:
            return 0.0
        amp = self.amp
        self.amp = amp * self.g
        if self.amp > self.vmax:
            self.amp = self.vmax
        self.sign, self.last = sign, sign
        self.left = self.np_ - 1
        return sign * amp


def test_the_algorithm_of_the_c_text_matches_the_knocker_on_a_recorded_run(report):
    k, cfg = report["knocker"], _cfg()
    dt = cfg["simulation"]["control_loop_dt_s"]
    ref = Knocker(dt, k["band_rad"], k["move_tol_rad"], k["start_volts"], k["max_volts"], k["wait_s"], k["pulse_s"], k["growth"])
    g = k["pd_gains"]
    log = _run(cfg, (g["Kp"], g["Ki"], g["Kd"]), None, ref, 0.10)
    measured = np.asarray(log["theta_out_meas"])
    ref.reset()
    port = _PortOfTheC(k, dt)
    target = math.radians(30)
    a = [ref(m, target) for m in measured]
    b = [port.step(m, target) for m in measured]
    assert a == b and any(x != 0.0 for x in a)


def test_exported_controller_matches_on_a_gravity_arm_too():
    from models.joint import Joint, JointParams

    seed = 5001
    load = load_load("arm_1kg_10cm")
    rep = auto_tune.tune(zoo.make_datasheet(zoo.make_motor(seed), seed), load, motor_id="demo")
    ns = {}
    exec(compile(export_knocker.to_python(rep, date="2026-01-01"), "exported.py", "exec"), ns)       # noqa: S102 - our own generated code
    k, ex, g, cfg = rep["knocker"], rep["export_inputs"], rep["knocker"]["pd_gains"], _cfg()
    assert g["Ki"] > 0.0                                                    # the law's gains with integral action, not PD
    joint = Joint(JointParams(payload_mass_kg=load.payload_nominal_kg, arm_length_m=load.arm_length_m, arm_mass_kg=load.arm_mass_kg, gravity_on=load.gravity))
    ref = Knocker(ex["dt_s"], k["band_rad"], k["move_tol_rad"], k["start_volts"], k["max_volts"], k["wait_s"], k["pulse_s"], k["growth"])
    gains = (g["Kp"], g["Ki"], g["Kd"])
    a = build_twin_from_config(cfg, *gains, joint=joint, feedforward=ref, seed=1, noise_counts=1.0).run(math.radians(30), 2000)
    tw = build_twin_from_config(cfg, *gains, joint=joint, feedforward=ns["KNOCKER"], seed=1, noise_counts=1.0)
    tw.pid = ns["Controller"]()
    b = tw.run(math.radians(30), 2000)
    assert np.array_equal(a["V_cmd"], b["V_cmd"]) and np.array_equal(a["theta_out"], b["theta_out"])
