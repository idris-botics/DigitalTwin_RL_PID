import math

import numpy as np
import pytest
import trimesh

from models.motors import load_base_config
from tuning import cad_load
from tuning.linear import LinearPlant

G = 9.81


def bar(length=0.1, w=0.02, h=0.02):
    """Box of length along x, from x = 0 to length (pivot at the origin end), in metres."""
    m = trimesh.creation.box(extents=(length, w, h))
    m.apply_translation((length / 2.0, 0.0, 0.0))
    return m


def test_bar_about_its_end_matches_the_textbook_values():
    c = cad_load.from_mesh(bar(), units="m", axis=(0, 0, 1), material="aluminium")
    m = 2700.0 * 0.1 * 0.02 * 0.02
    assert c.mass_kg == pytest.approx(m)
    assert c.inertia_axis_kgm2 == pytest.approx(m * (0.1 ** 2 / 3.0 + 0.02 ** 2 / 12.0), rel=1e-9)     # I_com + m (L/2)^2 about z
    assert c.gravity_moment_kgm == pytest.approx(m * 0.05)
    assert c.watertight and c.density_source.startswith("ASSUMED")
    # the equivalent point mass reproduces both numbers exactly
    assert c.equivalent_mass_kg * c.equivalent_length_m ** 2 == pytest.approx(c.inertia_axis_kgm2)
    assert c.equivalent_mass_kg * c.equivalent_length_m == pytest.approx(c.gravity_moment_kgm)


def test_units_are_applied_and_never_guessed():
    mm = trimesh.creation.box(extents=(100.0, 20.0, 20.0))
    mm.apply_translation((50.0, 0, 0))
    a = cad_load.from_mesh(mm, units="mm", axis=(0, 0, 1), mass_kg=0.108)
    b = cad_load.from_mesh(bar(), units="m", axis=(0, 0, 1), mass_kg=0.108)
    assert a.inertia_axis_kgm2 == pytest.approx(b.inertia_axis_kgm2, rel=1e-9)
    with pytest.raises(cad_load.CadLoadError):
        cad_load.from_mesh(mm, units="furlong", axis=(0, 0, 1), mass_kg=0.1)


def test_exactly_one_mass_source():
    with pytest.raises(cad_load.CadLoadError):
        cad_load.from_mesh(bar(), units="m", axis=(0, 0, 1))
    with pytest.raises(cad_load.CadLoadError):
        cad_load.from_mesh(bar(), units="m", axis=(0, 0, 1), mass_kg=0.1, material="steel")
    with pytest.raises(cad_load.CadLoadError):
        cad_load.from_mesh(bar(), units="m", axis=(0, 0, 1), material="unobtainium")


def test_body_centred_on_the_axis_is_gravity_free_with_the_same_inertia():
    cyl = trimesh.creation.cylinder(radius=0.03, height=0.02)            # axis along z through the centre
    c = cad_load.from_mesh(cyl, units="m", axis=(0, 0, 1), material="steel")
    assert not c.gravity and c.gravity_moment_kgm < 1e-9
    assert c.inertia_axis_kgm2 == pytest.approx(0.5 * c.mass_kg * 0.03 ** 2, rel=2e-2)     # faceted cylinder: close to 1/2 m r^2
    assert c.equivalent_mass_kg * c.equivalent_length_m ** 2 == pytest.approx(c.inertia_axis_kgm2)


def test_open_mesh_is_flagged_not_trusted():
    m = bar()
    m.update_faces(np.arange(len(m.faces)) != 0)                          # drop a face: no longer watertight
    m.remove_unreferenced_vertices()
    c = cad_load.from_mesh(m, units="m", axis=(0, 0, 1), density=2700.0)
    assert not c.watertight and any(n.startswith("LIKELY") and "watertight" in n for n in c.notes)


def test_step_files_are_refused_with_an_instruction(tmp_path):
    f = tmp_path / "x.step"
    f.write_text("ISO-10303-21;")
    with pytest.raises(cad_load.CadLoadError, match="export a mesh"):
        cad_load.read_mesh(str(f))


def test_equivalent_load_gives_the_same_linear_plant_as_the_body():
    """Plant built from the equivalent point mass equals the plant built from the body's J and gravity moment."""
    cfg = load_base_config()
    c = cad_load.from_mesh(bar(0.12), units="m", axis=(0, 0, 1), material="aluminium")
    ld = c.to_load()
    pl = LinearPlant.from_cfg(cfg, payload_kg=ld.payload_nominal_kg, arm_length_m=ld.arm_length_m, gravity=ld.gravity, target_deg=60.0)
    N, eta = cfg["gearbox"]["ratio"], cfg["gearbox"]["efficiency"]
    sc = cfg["simulation"]["active_electrical_scenario"]
    d, e = cfg["base_motor"]["derived"][sc], cfg["base_motor"]["estimated"]
    J = e["Jm_kgm2"] + c.inertia_axis_kgm2 / N ** 2
    assert pl.b == pytest.approx(d["Kt_Nm_per_A"] / (d["R_ohm"] * J), rel=1e-9)
    assert pl.c == pytest.approx(c.gravity_moment_kgm * G * math.cos(math.radians(60.0)) / (N ** 2 * eta * J), rel=1e-9)


def test_written_yaml_is_a_valid_load(tmp_path):
    from tuning.loads import load_load

    c = cad_load.from_mesh(bar(), units="m", axis=(0, 0, 1), material="abs")
    f = tmp_path / "bar.yaml"
    cad_load.write_load_yaml(c, str(f), load_id="bar")
    ld = load_load(str(f))
    assert ld.id == "bar" and ld.gravity and ld.arm_length_m == pytest.approx(c.equivalent_length_m, rel=1e-5)
    assert ld.payload_max_kg == pytest.approx(c.equivalent_mass_kg, rel=1e-5)
    assert "ASSUMED" in f.read_text()


def test_unreadable_file_type_is_a_clear_error(tmp_path):
    f = tmp_path / "x.py"
    f.write_text("print(1)")
    with pytest.raises(cad_load.CadLoadError, match="cannot read"):
        cad_load.read_mesh(str(f))
