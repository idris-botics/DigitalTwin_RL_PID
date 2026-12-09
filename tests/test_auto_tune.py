import json

import pytest
import trimesh

from tuning import auto_tune, benchmark, universal, zoo


def datasheet(seed=5001):
    return zoo.make_datasheet(zoo.make_motor(seed), seed)


def test_bare_shaft_gives_gains_that_match_the_universal_law_and_a_complete_report():
    from tuning.loads import load_load

    r = auto_tune.tune(datasheet(), load_load("bare_shaft"), motor_id="demo")
    g = r["gains"]
    assert g["Kp"] > 0 and g["Ki"] == 0.0 and r["margins"]["stable"]
    assert r["nominal_meets_spec"] and 0.0 <= r["robust_share"] <= 1.0
    md = auto_tune.render(r)
    for needle in ("Gains (parallel PID)", "ASSUMED", "Not validated on hardware", "PRE-VALIDATION"):
        assert needle in md


def test_declared_friction_adds_integral_action_only_when_the_predicted_error_needs_it():
    from tuning.loads import load_load
    import dataclasses

    bare = load_load("bare_shaft")
    plain = auto_tune.tune(datasheet(), bare, motor_id="demo")
    small = auto_tune.tune(datasheet(), dataclasses.replace(bare, coulomb=1e-4), motor_id="demo")
    assert small["gains"] == plain["gains"] and small["friction_compensation"] is None
    assert any("declare the upper estimate" in w for w in small["warnings"])
    large = auto_tune.tune(datasheet(), dataclasses.replace(bare, coulomb=0.2), motor_id="demo")
    c = large["friction_compensation"]
    assert plain["gains"]["Ki"] == 0.0 and large["gains"]["Ki"] > 0.0
    assert c["volts"] > 0.0 and c["pd_gains"]["Ki"] == 0.0 and c["error_without_deg"] > bare.accuracy_deg
    assert "instead of" in auto_tune.render(large) and "friction compensation" not in auto_tune.render(plain)


def test_compensation_is_not_offered_for_a_gravity_load_with_friction():
    from tuning.loads import load_load
    import dataclasses

    r = auto_tune.tune(datasheet(), dataclasses.replace(load_load("arm_1kg_10cm"), coulomb=0.01), motor_id="demo")
    assert r["friction_compensation"] is None and any("not offered" in w for w in r["warnings"])


def test_gravity_load_gets_integral_action():
    from tuning.loads import load_load

    r = auto_tune.tune(datasheet(), load_load("arm_1kg_10cm"), motor_id="demo")
    assert r["gains"]["Ki"] > 0.0


def test_cli_with_a_mesh_writes_json_and_labels_the_cad_numbers(tmp_path):
    ds = tmp_path / "motor.txt"
    ds.write_text(datasheet(), encoding="utf-8")
    bar = trimesh.creation.box(extents=(0.1, 0.02, 0.02))
    bar.apply_translation((0.05, 0.0, 0.0))
    mesh = tmp_path / "bar.stl"
    bar.export(mesh)
    out, js = tmp_path / "r.md", tmp_path / "r.json"
    rc = auto_tune.main(["--datasheet", str(ds), "--mesh", str(mesh), "--units", "m", "--axis", "0", "0", "1", "--material", "aluminium", "--out", str(out), "--json", str(js)])
    assert rc == 0
    d = json.loads(js.read_text(encoding="utf-8"))
    assert "ASSUMED" in d["load_note"] and "equivalent point mass" in d["load_note"]
    assert "CAD mesh" in out.read_text(encoding="utf-8")


def test_cli_refuses_a_mesh_without_units(tmp_path):
    ds = tmp_path / "m.txt"
    ds.write_text(datasheet(), encoding="utf-8")
    with pytest.raises(SystemExit):
        auto_tune.main(["--datasheet", str(ds), "--mesh", "x.stl", "--axis", "0", "0", "1", "--material", "steel"])


def test_infeasible_load_is_reported_not_tuned(tmp_path, capsys):
    ds = tmp_path / "m.txt"
    ds.write_text(datasheet(), encoding="utf-8")
    heavy = tmp_path / "heavy.yaml"
    heavy.write_text("id: heavy\nload:\n  arm_length_m: 1.0\n  payload_mass_kg: 500.0\n  gravity: true\ntask:\n  target_deg: [90]\n", encoding="utf-8")
    assert auto_tune.main(["--datasheet", str(ds), "--load", str(heavy)]) == 2
    assert "cannot be driven" in capsys.readouterr().err


def test_knocker_is_offered_for_every_load_within_the_voltage_limit():
    from tuning.loads import load_load

    free = auto_tune.tune(datasheet(), load_load("bare_shaft"), motor_id="demo")
    k = free["knocker"]
    assert k["pd_gains"]["Ki"] == 0.0 and not k["on_gravity_load"] and 0.0 < k["start_volts"] < k["max_volts"] <= 0.4 * 12.0 + 1e-9
    md = auto_tune.render(free)
    assert "impulsive knocker" in md and "pulse cap" in md
    arm = auto_tune.tune(datasheet(), load_load("arm_1kg_10cm"), motor_id="demo")
    assert arm["knocker"]["on_gravity_load"] and arm["knocker"]["pd_gains"]["Ki"] == arm["gains"]["Ki"] > 0.0 and "B10" in auto_tune.render(arm)
