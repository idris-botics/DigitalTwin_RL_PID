"""Load definition from a CAD mesh: mass, centre of mass, inertia about the joint axis, holding-torque lever (simulation tooling, PRE-VALIDATION).

Takes the solid that the joint carries (an STL / OBJ / GLB / PLY mesh exported from the CAD system; STEP needs an optional converter, see
``read_mesh``) and answers the three questions the tuners need, with every number labelled by how it was obtained, in the spirit of the
measured / assumed / "Likely:" separation of CAD-review tools such as stepscribe (whose package is NOT a dependency here):

    MEASURED  from the mesh and the stated units            volume, centre of mass, inertia tensor at unit density, bounding box
    GIVEN     stated by the user                            units, axis, pivot, material or mass
    ASSUMED   defaults the user should confirm              density of a named material, uniform density, rigid body, gravity direction
    LIKELY    only when a check fails                        e.g. "mesh is not watertight: volume and inertia are unreliable"

Quantities (all about the joint axis ``a`` through ``pivot`` ``p``, with ``r`` = centre of mass - p):

    J      = a . I_p . a,   I_p = I_com + m (|r|^2 E - r r^T)           [kg m^2]   rotational inertia of the load about the axis
    M      = m |r_perp|,    r_perp = r - (r . a) a                      [kg m]     peak gravity moment (holding torque / g, at the horizontal pose)

The tuners' load model is a payload on an arm (``tuning.loads.Load``), so the body is replaced by the EQUIVALENT POINT MASS with the same J and M:
``length = J / M``, ``mass = M^2 / J`` (exact for the linear model: the batch simulator and ``LinearPlant`` only use J and the gravity moment; if
M is negligible the body is treated as gravity-free with ``length = 0.1 m``). Rigid body, constant density; the joint axis is assumed horizontal unless the gravity direction (``--down``) is given.

    python -m tuning.cad_load part.stl --units mm --material aluminium --axis 0 0 1 --pivot 0 0 0 [--write-load loads/part.yaml]
"""

from __future__ import annotations

import argparse
import math
import pathlib
import sys
from dataclasses import dataclass, field
from typing import List, Optional, Sequence

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from tuning.loads import Load  # noqa: E402

G = 9.81
UNIT_SCALE = {"m": 1.0, "cm": 1e-2, "mm": 1e-3, "in": 0.0254}
# kg/m^3, typical handbook values; a named material is an ASSUMPTION the user confirms by naming it
DENSITY = {"aluminium": 2700.0, "aluminum": 2700.0, "steel": 7850.0, "stainless": 8000.0, "brass": 8500.0, "copper": 8960.0, "titanium": 4500.0,
           "abs": 1050.0, "pla": 1240.0, "petg": 1270.0, "nylon": 1150.0, "pom": 1410.0, "carbon_fibre_laminate": 1550.0}
EQUIVALENT_ARM_M = 0.1


class CadLoadError(ValueError):
    """The mesh or the stated inputs cannot give a trustworthy load."""


@dataclass
class CadLoad:
    mass_kg: float
    com_m: List[float]
    inertia_axis_kgm2: float
    gravity_moment_kgm: float
    volume_m3: float
    bbox_m: List[float]
    watertight: bool
    density_kg_m3: float
    density_source: str                        # "GIVEN (mass)", "ASSUMED (material <name>)" or "GIVEN (density)"
    axis: List[float]
    pivot_m: List[float]
    equivalent_length_m: float
    equivalent_mass_kg: float
    gravity: bool
    notes: List[str] = field(default_factory=list)

    def to_load(self, *, load_id: str = "cad_load", targets_deg: Sequence[float] = (90.0,), accuracy_deg: float = 0.5, max_overshoot_pct: float = 5.0,
                max_settling_s: float = 1.0, viscous: float = 0.0, coulomb: float = 0.0) -> Load:
        return Load(load_id, self.equivalent_length_m, self.equivalent_mass_kg, self.equivalent_mass_kg, 0.0, self.gravity, viscous, coulomb, list(targets_deg),
                    accuracy_deg, max_overshoot_pct, max_settling_s)


def read_mesh(path: str):
    """A trimesh mesh from a mesh file. STEP/STP is not read directly: export an STL from the CAD system (state its units), or convert with an OCC-based tool."""
    p = pathlib.Path(path)
    if p.suffix.lower() in (".step", ".stp"):
        raise CadLoadError("STEP is a boundary-representation format; export a mesh (STL/OBJ/GLB) from your CAD system and pass --units, "
                           "or convert it with an OpenCascade-based tool. No units are guessed.")
    import trimesh

    try:
        mesh = trimesh.load(str(p), force="mesh")
    except (NotImplementedError, ValueError, OSError) as exc:
        raise CadLoadError(f"{p.name}: cannot read as a mesh ({exc}); use STL, OBJ, GLB or PLY") from exc
    if not hasattr(mesh, "faces") or len(mesh.faces) == 0:
        raise CadLoadError(f"{p.name}: no triangles found")
    return mesh


def _unit_axis(axis: Sequence[float]) -> np.ndarray:
    a = np.asarray(axis, float)
    n = np.linalg.norm(a)
    if n < 1e-12:
        raise CadLoadError("the joint axis must be a non-zero vector")
    return a / n


def from_mesh(mesh, *, units: str, axis: Sequence[float], pivot: Sequence[float] = (0.0, 0.0, 0.0), material: Optional[str] = None,
              mass_kg: Optional[float] = None, density: Optional[float] = None, pivot_units: Optional[str] = None,
              down: Optional[Sequence[float]] = None) -> CadLoad:
    """Mass properties of ``mesh`` about the axis. Exactly one of ``mass_kg``, ``density`` or ``material`` must be given (nothing is guessed).

    ``down`` is the direction of gravity in mesh coordinates. Only its component across the joint axis loads the joint, so a vertical axis gives a
    gravity-free load. Without it the axis is ASSUMED horizontal."""
    if units not in UNIT_SCALE:
        raise CadLoadError(f"units must be one of {sorted(UNIT_SCALE)} (they are never guessed), got {units!r}")
    if sum(x is not None for x in (mass_kg, density, material)) != 1:
        raise CadLoadError("give exactly one of mass_kg, density or material")
    s = UNIT_SCALE[units]
    notes: List[str] = []
    verts = np.asarray(mesh.vertices, float) * s
    import trimesh

    m = trimesh.Trimesh(vertices=verts, faces=np.asarray(mesh.faces), process=True)
    watertight = bool(m.is_watertight)
    if not watertight:
        notes.append("LIKELY: the mesh is not watertight; volume, centre of mass and inertia are unreliable (repair the mesh in the CAD system or export a closed solid)")
    vol = float(m.volume)
    if not math.isfinite(vol) or abs(vol) < 1e-12:
        raise CadLoadError("the mesh encloses no volume (check the units and that the mesh is a closed solid)")
    if vol < 0:
        m.invert()
        vol = float(m.volume)
        notes.append("ASSUMED: face orientation was inverted (negative volume); corrected")
    if mass_kg is not None:
        rho, src = mass_kg / vol, "GIVEN (mass)"
        total = float(mass_kg)
    elif density is not None:
        rho, src = float(density), "GIVEN (density)"
        total = rho * vol
    else:
        key = material.lower().replace(" ", "_")
        if key not in DENSITY:
            raise CadLoadError(f"unknown material {material!r}; known: {sorted(DENSITY)} (or give the mass or the density)")
        rho, src = DENSITY[key], f"ASSUMED (material {key}, typical handbook density; confirm)"
        total = rho * vol
    if not (1.0 <= rho <= 25000.0):
        notes.append(f"LIKELY: implied density {rho:.3g} kg/m^3 is outside 1-25000 kg/m^3; check the units and the mass")
    com = np.asarray(m.center_mass, float)
    props = m.moment_inertia * rho                             # trimesh gives the inertia tensor about the centre of mass for density 1
    a = _unit_axis(axis)
    p = np.asarray(pivot, float) * UNIT_SCALE[pivot_units or units]
    r = com - p
    i_p = props + total * (float(r @ r) * np.eye(3) - np.outer(r, r))
    j = float(a @ i_p @ a)
    r_perp = r - float(r @ a) * a
    moment = float(total * np.linalg.norm(r_perp))
    across = 1.0
    if down is not None:
        d = np.asarray(down, float)
        if np.linalg.norm(d) < 1e-12:
            raise CadLoadError("the gravity direction must be a non-zero vector")
        d = d / np.linalg.norm(d)
        across = float(np.linalg.norm(d - float(d @ a) * a))
        across = 0.0 if across < 1e-6 else across
        moment *= across
        notes.append(f"GIVEN: gravity direction; {across * 100:.3g} % of gravity acts across the joint axis. The tuners measure angles from the hanging position")
    else:
        notes.append("ASSUMED: the joint axis is horizontal (all of gravity acts across it); give the gravity direction if the axis is vertical or tilted")
    gravity = moment * G > 1e-6 * max(j, 1e-12)               # a lever arm that is negligible against the inertia is treated as gravity-free
    if gravity:
        length, mass = j / moment, moment ** 2 / j
    else:
        length, mass = EQUIVALENT_ARM_M, j / EQUIVALENT_ARM_M ** 2
        notes.append("the joint axis is vertical: treated as gravity-free" if across == 0.0 else "the centre of mass lies on the joint axis: treated as gravity-free")
    if length > 2.0 * float(np.linalg.norm(m.bounds[1] - m.bounds[0])) and gravity:
        notes.append("LIKELY: the equivalent lever arm is much longer than the body; the body is nearly balanced and the gravity moment is small against its inertia")
    notes.append("ASSUMED: rigid body, uniform density; no cables, fasteners or hollow regions beyond the mesh")
    return CadLoad(mass_kg=total, com_m=[float(x) for x in com], inertia_axis_kgm2=j, gravity_moment_kgm=moment, volume_m3=vol,
                   bbox_m=[float(x) for x in (m.bounds[1] - m.bounds[0])], watertight=watertight, density_kg_m3=float(rho), density_source=src,
                   axis=[float(x) for x in a], pivot_m=[float(x) for x in p], equivalent_length_m=float(length), equivalent_mass_kg=float(mass), gravity=bool(gravity), notes=notes)


def report(c: CadLoad, name: str = "part") -> str:
    L = [f"# CAD load: {name} (simulation tooling, pre-validation)", "",
         "| quantity | value | basis |", "|---|---|---|",
         f"| volume | {c.volume_m3 * 1e6:.4g} cm^3 | MEASURED from the mesh and the stated units |",
         f"| bounding box | {c.bbox_m[0] * 1e3:.4g} x {c.bbox_m[1] * 1e3:.4g} x {c.bbox_m[2] * 1e3:.4g} mm | MEASURED |",
         f"| watertight | {'yes' if c.watertight else 'NO'} | MEASURED |",
         f"| density / mass | {c.density_kg_m3:.5g} kg/m^3, {c.mass_kg * 1e3:.5g} g | {c.density_source} |",
         f"| centre of mass | ({c.com_m[0] * 1e3:.4g}, {c.com_m[1] * 1e3:.4g}, {c.com_m[2] * 1e3:.4g}) mm | MEASURED (uniform density assumed) |",
         f"| joint axis / pivot | {np.round(c.axis, 4).tolist()} / ({c.pivot_m[0] * 1e3:.4g}, {c.pivot_m[1] * 1e3:.4g}, {c.pivot_m[2] * 1e3:.4g}) mm | GIVEN |",
         f"| inertia about the axis J | {c.inertia_axis_kgm2:.5g} kg m^2 | MEASURED (parallel-axis theorem) |",
         f"| gravity moment M = m r_perp | {c.gravity_moment_kgm:.5g} kg m (hold torque {c.gravity_moment_kgm * G:.4g} N m at the horizontal pose) | MEASURED |", "",
         f"Equivalent point mass for the tuners (same J and M): **{c.equivalent_mass_kg:.5g} kg at {c.equivalent_length_m * 1e3:.4g} mm**, gravity {'on' if c.gravity else 'off'}.", ""]
    L += [f"- {n}" for n in c.notes]
    return "\n".join(L) + "\n"


def write_load_yaml(c: CadLoad, path: str, *, load_id: str, targets_deg=(90.0,), max_settling_s: float = 1.0) -> None:
    text = (f"# Generated by tuning/cad_load.py from a CAD mesh. Equivalent point mass with the body's inertia and gravity moment about the joint axis.\n"
            f"# Basis of the numbers: {c.density_source}; rigid, uniform density. CONFIRM before use.\n"
            f"id: {load_id}\nload:\n  arm_length_m: {c.equivalent_length_m:.6g}\n  payload_mass_kg: {c.equivalent_mass_kg:.6g}\n  arm_mass_kg: 0.0\n"
            f"  gravity: {'true' if c.gravity else 'false'}\n  joint_viscous_friction: 0.0\n  joint_coulomb_friction: 0.0\n"
            f"task:\n  trajectory: step\n  target_deg: [{', '.join(f'{t:g}' for t in targets_deg)}]\n  accuracy_deg: 0.5\n  max_overshoot_pct: 5.0\n"
            f"  max_settling_s: {max_settling_s:g}\n  max_current_A: null\n  max_voltage_V: null\n  max_effort_noise_V_rms: 0.6\n")
    pathlib.Path(path).write_text(text, encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Load definition from a CAD mesh (simulation tooling).")
    ap.add_argument("mesh")
    ap.add_argument("--units", required=True, choices=sorted(UNIT_SCALE), help="units of the mesh coordinates (never guessed)")
    ap.add_argument("--axis", type=float, nargs=3, required=True)
    ap.add_argument("--pivot", type=float, nargs=3, default=[0.0, 0.0, 0.0], help="a point on the joint axis, in mesh units")
    ap.add_argument("--down", type=float, nargs=3, default=None, help="direction of gravity in mesh coordinates (default: the axis is assumed horizontal)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--material", choices=sorted(DENSITY))
    g.add_argument("--mass-kg", type=float)
    g.add_argument("--density", type=float, help="kg/m^3")
    ap.add_argument("--write-load", default=None, help="write a loads/<id>.yaml for the tuners")
    a = ap.parse_args(argv)
    try:
        c = from_mesh(read_mesh(a.mesh), units=a.units, axis=a.axis, pivot=a.pivot, material=a.material, mass_kg=a.mass_kg, density=a.density, down=a.down)
    except CadLoadError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(report(c, pathlib.Path(a.mesh).name))
    if a.write_load:
        write_load_yaml(c, a.write_load, load_id=pathlib.Path(a.write_load).stem)
        print(f"wrote {a.write_load}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
