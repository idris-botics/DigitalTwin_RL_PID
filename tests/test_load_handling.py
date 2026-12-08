"""Loads with an arm mass, viscous friction, several payloads/targets or a vertical joint axis must be handled, not silently simplified."""

import dataclasses
import math

import numpy as np
import pytest
import trimesh

from models.factory import build_twin_from_config
from models.joint import Joint, JointParams
from models.derive import to_config
from models.motors import load_base_config
from tuning import auto_tune, benchmark, cad_load, optimize, zoo
from tuning.loads import Load, load_load

GAINS = (12.0, 3.0, 0.4)


@pytest.mark.parametrize("gravity", [False, True])
def test_batch_simulator_matches_the_full_twin_with_arm_mass_and_viscous_friction(gravity):
    cfg = load_base_config()
    load = Load("t", 0.12, 0.3, 0.3, arm_mass_kg=0.4, gravity=gravity, viscous=0.05, targets_deg=[60.0])
    th = optimize.simulate(cfg, load, np.array([GAINS]), [(0.3, 60.0)], optimize.plant_arrays(cfg, None, 1))[0][:, 0]

    def twin(arm_mass, viscous):
        joint = Joint(JointParams(payload_mass_kg=0.3, arm_length_m=0.12, arm_mass_kg=arm_mass, gravity_on=gravity, B_joint=viscous))
        tw = build_twin_from_config(cfg, *GAINS, joint=joint, noise_counts=0.0)
        return np.degrees(tw.run(math.radians(60.0), len(th))["theta_out"])

    full, bare = twin(0.4, 0.05), twin(0.0, 0.0)
    assert np.max(np.abs(th - full)) < 0.1 * np.max(np.abs(bare - full))       # the two new terms are really in the batch run


def test_the_design_plant_includes_arm_mass_and_viscous_friction():
    cfg = load_base_config()
    plain = Load("t", 0.2, 0.2, 0.2)
    armed = dataclasses.replace(plain, arm_mass_kg=0.5)
    damped = dataclasses.replace(plain, viscous=0.1)
    assert benchmark.linear_plant(cfg, armed).b < benchmark.linear_plant(cfg, plain).b
    assert benchmark.linear_plant(cfg, damped).a > benchmark.linear_plant(cfg, plain).a


def test_a_load_without_arm_mass_is_passed_through_unchanged():
    payload = np.array([0.1, 0.5])
    mass, length = optimize.point_mass_equivalent(Load("t", 0.1, 0.1, 0.5, gravity=True), payload)
    assert mass is payload and np.all(length == 0.1)


def test_the_report_judges_every_payload_and_target_not_only_the_first():
    text = zoo.make_datasheet(zoo.make_motor(12), 12)
    load = load_load("arm_1kg_10cm")
    _, model = zoo.pipeline(text, "m", auto_tune.ASSUMED_ANSWERS)
    cfg = to_config(model, load_base_config())
    r = auto_tune.tune(text, load)
    gains = np.array([[r["gains"][k] for k in ("Kp", "Ki", "Kd")]])
    ctxs = optimize.contexts(load)
    metrics = optimize.evaluate(cfg, load, gains, ctxs, optimize.plant_arrays(cfg, None, 1))["metrics"]
    assert r["cases_checked"] == len(ctxs) == 4
    for k in ("overshoot", "settle", "sse", "peak_i"):
        assert r["nominal"][k] == pytest.approx(float(metrics[k][0].max()))
    assert metrics["settle"][0].min() < metrics["settle"][0].max()          # the cases really differ, so judging one of them is not enough
    strict = auto_tune.tune(text, dataclasses.replace(load, max_current_A=1e-3))
    assert any("exceeds the load's limit" in w for w in strict["warnings"])


def test_a_failing_later_case_fails_the_report(monkeypatch):
    text = zoo.make_datasheet(zoo.make_motor(12), 12)
    real = benchmark.meets_spec
    calls = []

    def only_the_first_passes(m, load):
        calls.append(1)
        return real(m, load) and len(calls) == 1

    monkeypatch.setattr(benchmark, "meets_spec", only_the_first_passes)
    r = auto_tune.tune(text, load_load("arm_1kg_10cm"))
    assert not r["nominal_meets_spec"] and len(r["failing_cases"]) == 3
    assert any("NOT met" in w for w in r["warnings"])


def test_a_vertical_joint_axis_is_gravity_free_and_a_tilted_one_is_scaled():
    bar = trimesh.creation.box(extents=(0.1, 0.02, 0.02))
    bar.apply_translation((0.05, 0.0, 0.0))
    kw = dict(units="m", axis=(0, 0, 1), material="aluminium")
    horizontal = cad_load.from_mesh(bar, **kw)
    vertical = cad_load.from_mesh(bar, down=(0, 0, -1), **kw)
    tilted = cad_load.from_mesh(bar, down=(0, -1, -1), **kw)
    assert horizontal.gravity and not vertical.gravity and vertical.gravity_moment_kgm == 0.0
    assert tilted.gravity_moment_kgm == pytest.approx(horizontal.gravity_moment_kgm / math.sqrt(2.0))
    for c in (vertical, tilted):
        assert c.inertia_axis_kgm2 == pytest.approx(horizontal.inertia_axis_kgm2)
    assert any("assumed" in n.lower() and "horizontal" in n for n in horizontal.notes)
    with pytest.raises(cad_load.CadLoadError):
        cad_load.from_mesh(bar, down=(0, 0, 0), **kw)


def test_an_open_mesh_reaches_the_report_warnings(tmp_path):
    ds = tmp_path / "motor.txt"
    ds.write_text(zoo.make_datasheet(zoo.make_motor(12), 12), encoding="utf-8")
    bar = trimesh.creation.box(extents=(0.1, 0.02, 0.02))
    bar.apply_translation((0.05, 0.0, 0.0))
    bar.update_faces(np.arange(len(bar.faces)) != 0)
    mesh, out = tmp_path / "open.stl", tmp_path / "r.md"
    bar.export(mesh)
    assert auto_tune.main(["--datasheet", str(ds), "--mesh", str(mesh), "--units", "m", "--axis", "0", "0", "1", "--material", "aluminium", "--out", str(out)]) == 0
    assert "watertight" in out.read_text(encoding="utf-8").split("## Warnings")[1]
