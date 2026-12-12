"""End-to-end universal tuning: datasheet text + load (YAML or CAD mesh) -> PID gains with a risk report (simulation only, PRE-VALIDATION).

    python -m tuning.auto_tune --datasheet motor.txt --load loads/arm_1kg_10cm.yaml [--out report.md] [--json gains.json]
    python -m tuning.auto_tune --datasheet motor.txt --mesh arm.stl --units mm --material aluminium --axis 0 0 1 --pivot 0 0 0

Pipeline (every step is an existing, tested module): datasheet text -> ``models.ingest`` candidates (all accepted, as the zoo's scripted user does; the
two answers about the stall figures are ASSUMED and printed) -> ``models.derive`` -> config; load from ``loads/<id>.yaml`` or from a CAD mesh
(``tuning.cad_load``, equivalent point mass with the same inertia and gravity moment); drivability check; gains from the fitted universal law
(``tuning.universal``); then the report: gains, linear margins, predicted nominal-twin metrics, share of perturbed plants (rotor inertia x 0.67 / 1.5 with
motor constant x 0.8 / 1.25) in which the spec still holds, and the list of things the datasheet could not settle. The universal law was fitted and
tested on a synthetic motor zoo (B1/U1/B2 in ``paper/decision_log.md``); nothing here is validated on hardware: re-tune after a bench test.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
from typing import Optional

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from controllers.feedforward import friction_compensation_volts  # noqa: E402
from controllers.knocker import Knocker  # noqa: E402
from models.derive import to_config  # noqa: E402
from models.motors import load_base_config  # noqa: E402
from tuning import benchmark, cad_load, optimize, stress, universal, zoo  # noqa: E402
from tuning.loads import Load, LoadError, check_drivable, load_load, voltage_limit  # noqa: E402
from tuning.universal_eval import robust_share  # noqa: E402

ASSUMED_ANSWERS = {"stall_current": "stall", "stall_torque": "theoretical"}


def tune(datasheet_text: str, load: Load, *, motor_id: str = "motor", load_note: str = "") -> dict:
    """Run the pipeline; returns a dict with gains, margins, predicted metrics, robustness and the provenance notes."""
    base = load_base_config()
    prof, model = zoo.pipeline(datasheet_text, motor_id, ASSUMED_ANSWERS)
    cfg = to_config(model, base)
    drivable = check_drivable(cfg, load)
    plant = benchmark.linear_plant(cfg, load)
    params, prov = universal.load_fitted()
    torque_per_volt = stress.stall_torque_out(cfg) / cfg["supply"]["V_rated"]
    gains = universal.universal_gains_v2(plant, load, params, torque_per_volt)     # equals universal_gains unless friction is declared
    margins = plant.margins(*gains)
    ctxs = optimize.contexts(load)
    ev = optimize.evaluate(cfg, load, np.array([gains]), ctxs, optimize.plant_arrays(cfg, None, 1))
    per_case = [{k: float(v[0, i]) for k, v in ev["metrics"].items()} for i in range(len(ctxs))]
    nominal = {k: max(m[k] for m in per_case) for k in per_case[0]}      # worst value of each metric over every payload extreme x target
    failing = [f"{mass:g} kg to {target:g} deg" for (mass, target), m in zip(ctxs, per_case) if not benchmark.meets_spec(m, load)]
    meets = not failing and bool(margins["stable"])
    rob = robust_share(cfg, load, gains)
    stall_a = cfg["supply"]["V_rated"] / cfg["base_motor"]["derived"][cfg["simulation"]["active_electrical_scenario"]]["R_ohm"]
    warnings = []
    if nominal["peak_i"] >= 0.95 * stall_a:
        warnings.append(f"the step drives the current to {nominal['peak_i']:.3g} A, about the stall current ({stall_a:.3g} A): the driver or supply must tolerate it, or add a current limit or a ramped reference")
    if gains[2] == 0.0:
        warnings.append("Kd = 0: the plant's own back-EMF damping is large enough at the chosen bandwidth that the law returns a proportional controller")
    if failing:
        warnings.append("the spec is NOT met on the nominal model for: " + "; ".join(failing))
    if load.max_voltage_V is not None:
        warnings.append(f"the load limits the command to {voltage_limit(cfg, load):g} V: your controller must clamp its output there")
    if load.max_current_A is not None and nominal["peak_i"] > load.max_current_A:
        warnings.append(f"peak current {nominal['peak_i']:.3g} A exceeds the load's limit of {load.max_current_A:g} A (the gain law does not use that limit)")
    if load.coulomb > 0.0:
        warnings.append("the predicted metrics and the perturbed-plant share do NOT include the declared Coulomb friction")
    compensation = None
    if load.coulomb > 0.0:
        pd_gains = universal.universal_gains(plant, load, params, integral_on_friction=False)
        pd_error = math.degrees(universal.friction_error_rad(pd_gains[0], torque_per_volt, load.coulomb))
        if load.gravity:
            warnings.append("the load declares Coulomb friction on a gravity load: the gains already carry integral action; friction compensation was only tested for free-inertia loads and is not offered")
        elif gains[1] == 0.0:
            warnings.append(f"the load declares {load.coulomb:g} N m of Coulomb friction. The joint would stop about {pd_error:.3g} deg short, within the accuracy limit "
                            f"of {load.accuracy_deg:g} deg, so no integral action is added. If the friction could be higher than declared, declare the upper estimate: "
                            "under-declared friction is the case in which this choice does worse (B7)")
        else:
            warnings.append(f"the load declares {load.coulomb:g} N m of Coulomb friction. Without integral action the joint would stop about {pd_error:.3g} deg short "
                            f"(accuracy limit {load.accuracy_deg:g} deg), so the gains include integral action. If the friction is not really there, integral action "
                            "makes the spec less likely to be met (B6): measure it")
            compensation = dict(volts=float(friction_compensation_volts(load.coulomb, torque_per_volt)), width_deg=float(load.accuracy_deg),
                                pd_gains=dict(Kp=pd_gains[0], Ki=pd_gains[1], Kd=pd_gains[2]), error_without_deg=float(pd_error),
                                law="V * clip((reference - measured) / width, -1, 1), added to the output of the PD gains")
    if load.gravity and gains[1] == 0.0:
        warnings.append("gravity load but Ki = 0: expect a steady-state error")
    pd = universal.universal_gains(plant, load, params, integral_on_friction=False)
    base = gains if load.gravity else pd                       # gravity loads keep the law's integral action (B10); free-inertia loads use PD (B8)
    vlim, acc = voltage_limit(cfg, load), math.radians(load.accuracy_deg)
    k = Knocker.standard(1.0, acc, vlim)
    knocker = dict(pd_gains=dict(Kp=base[0], Ki=base[1], Kd=base[2]), on_gravity_load=bool(load.gravity), band_deg=math.degrees(k.band), move_tol_deg=math.degrees(k.tol),
                   start_volts=k.v0, max_volts=k.vmax, wait_s=0.075, pulse_s=0.01, growth=k.growth, band_rad=k.band, move_tol_rad=k.tol)
    export_inputs = dict(dt_s=cfg["simulation"]["control_loop_dt_s"], tau_f_s=cfg.get("controller", {}).get("derivative_filter_tau_s", 0.01), v_max=float(vlim),
                         supply_V=cfg["supply"]["V_rated"], output_cpr=cfg["encoder"]["output_cpr"], motor_id=motor_id, load_id=load.id)
    wide = [f"{k}: {v.lo:.4g} .. {v.hi:.4g}" for k, v in model.params.items()]
    return dict(motor=motor_id, load=load.id, gains=dict(Kp=gains[0], Ki=gains[1], Kd=gains[2]), margins={k: (float(v) if not isinstance(v, bool) else v) for k, v in margins.items()},
                nominal=nominal, nominal_meets_spec=bool(meets), cases_checked=len(ctxs), failing_cases=failing, robust_share=rob, drivable=drivable, warnings=warnings, friction_compensation=compensation, knocker=knocker, export_inputs=export_inputs, conflicts=[c["what"] + ": " + c["detail"] for c in model.conflicts],
                parameter_intervals=wide, assumed_answers=ASSUMED_ANSWERS, universal_params=params.__dict__, load_note=load_note,
                spec=dict(max_overshoot_pct=load.max_overshoot_pct, max_settling_s=load.max_settling_s, accuracy_deg=load.accuracy_deg),
                fit_provenance={k: prov.get(k) for k in ("train_seeds", "date")})


def render(r: dict) -> str:
    g, m, n, s = r["gains"], r["margins"], r["nominal"], r["spec"]
    L = [f"# Universal tuning report: {r['motor']} / {r['load']} (simulation only, PRE-VALIDATION)", "",
         f"**Gains (parallel PID):** Kp = {g['Kp']:.6g}, Ki = {g['Ki']:.6g}, Kd = {g['Kd']:.6g}", "",
         f"- Linear loop: stable = {m['stable']}, phase margin {m['phase_margin_deg']:.1f} deg, gain margin {m['gain_margin_db']:.1f} dB, crossover {m['crossover_rad_s']:.1f} rad/s.",
         f"- Predicted on the datasheet-derived twin for a step, worst value over {r['cases_checked']} case(s) (payload extremes x targets): overshoot {n['overshoot']:.2f} % (limit {s['max_overshoot_pct']:g}), settling {n['settle']:.3f} s (limit {s['max_settling_s']:g}), "
         f"final error {n['sse']:.3f} deg (limit {s['accuracy_deg']:g}), peak current {n['peak_i']:.2f} A. Spec met on the nominal model in every case: **{r['nominal_meets_spec']}**.",
         f"- Share of 4 perturbed plants (rotor inertia x 0.67 / 1.5 with motor constant x 0.8 / 1.25) in which the spec still holds: **{r['robust_share'] * 100:.0f} %**.", "",
         "## What this rests on", "",
         f"- Load: {r['load_note'] or 'from the load file'}.",
         f"- Motor model derived from the datasheet text; parameter intervals the datasheet leaves open: {'; '.join(r['parameter_intervals'])}.",
         f"- ASSUMED answers to the questions the datasheet could not settle: {r['assumed_answers']} (confirm them).",
         f"- Universal law parameters {r['universal_params']}, fitted on synthetic zoo motors {r['fit_provenance'].get('train_seeds')}; in simulation it met the spec in 93-97 % of held-out zoo cases (U1, B2) "
         "versus about half for the best published rule. That is not a statement about this motor."]
    c = r.get("friction_compensation")
    if c:
        p = c["pd_gains"]
        L += ["", "## Alternative to integral action: friction compensation (opt-in)", "",
              f"- Use Kp = {p['Kp']:.6g}, Ki = {p['Ki']:.6g}, Kd = {p['Kd']:.6g} **instead of** the gains above, plus `u_extra = {c['volts']:.4g} V * clip((reference - measured) / {c['width_deg']:g} deg, -1, 1)` "
              "(`controllers.feedforward.FrictionCompensation`). Adding it to the integral gains was not tested.",
              "- It is half the voltage equivalent of the declared friction. Simulation with stick-slip friction, free-inertia loads, friction estimate within a factor of two (B6): "
              "share meeting the spec 38 % with neither remedy, 57 % with integral action, 66 % with this compensation (the last two compared after the fact).",
              "- If the declared friction is not there, the spec is met less often than with plain PD: 8 points less at 5 % of stall torque declared, 21 at 10 %, 38 at 20 %. It is not in the exported controller."]
    kn = r.get("knocker")
    if kn:
        p = kn["pd_gains"]
        grav = kn["on_gravity_load"]
        L += ["", "## If the friction is unknown: impulsive knocker (opt-in, `controllers.knocker.Knocker.standard`)", "",
              f"- Use Kp = {p['Kp']:.6g}, Ki = {p['Ki']:.6g}, Kd = {p['Kd']:.6g} ({'the gains above, with their integral action' if grav else 'PD'}) and add a pulse of {kn['pulse_s'] * 1000:g} ms in the direction of the error "
              f"whenever the measured angle has moved less than {kn['move_tol_deg']:.3g} deg in {kn['wait_s'] * 1000:g} ms while the error exceeds {kn['band_deg']:.3g} deg. The first pulse is {kn['start_volts']:.3g} V, "
              f"doubled after each pulse that does not move the joint (halved when the joint crosses the target), capped at {kn['max_volts']:.3g} V; it needs no friction estimate."]
        if grav:
            L += ["- Gravity-loaded horizontal arm, simulation with stick-slip friction of 2-20 % of stall torque, backlash, delay and noise on 100 unseen synthetic motors (B10): spec met "
                  "7 points more often than with the gains alone (3 to 18 points more on the lighter arm); with no friction 0.5 points less, but 10-12 % of cases still moving at the end against 3-5 %. "
                  "Other arm lengths and target angles were not tested."]
        else:
            L += ["- Simulation with stick-slip friction of 2-20 % of stall torque, backlash, delay and noise on 100 unseen synthetic motors (B8): spec met in 79-94 % of cases against 14-82 % with plain PD and "
                  "51-83 % with the integral-action law told the true friction. With no friction it was 93 %, as for PD, but 14 % of cases were still moving at the end against 5 %."]
        L += ["- Robustness (B9, 50 unseen motors, free-inertia loads): the same advantage held with breakaway torque 1.0 and 3.0 times the sliding friction and with 3 counts of encoder noise, EXCEPT where the breakaway "
              "torque exceeds what the pulse cap can deliver (about 40 % of stall torque; breakaway 3 x sliding friction of 20 % of stall torque): there it met the spec in 33 % of cases against 45 % for the "
              "integral-action law told the true friction and 19 % for plain PD. If the joint's static friction could be that high, measure it first (`docs/friction_probe.md`: a voltage ramp and the encoder; simulation-checked only). Not tested: a real driver and encoder. To export it: `python -m tuning.export_knocker report.json --format py|c|arduino` (the C and Arduino text is not compiled)."]
    if r["warnings"]:
        L += ["", "## Warnings", ""] + [f"- {w}" for w in r["warnings"]]
    if r["conflicts"]:
        L += ["", "## Datasheet conflicts (resolve before trusting the numbers)", ""] + [f"- {c}" for c in r["conflicts"]]
    L += ["", "## Before using on hardware", "",
          "Not validated on hardware. Check sign conventions, limits and the voltage cap; start with the motor free and low voltage; re-tune after a bench test "
          "(a short pulse test identifying the motor's two plant coefficients is available in simulation as `tuning.identify`, in the B2 zoo study, with idealised tests, tuning from the identified plant instead of the datasheet plant made no practical difference to the median cost (spec met in 97 % of cases against 96 %; 100 % against 94 % with no added load inertia). A real motor with friction can be further from its datasheet.)"]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Datasheet + load -> universal PID gains and report (simulation only).")
    ap.add_argument("--datasheet", required=True, help="datasheet text file (the format of tuning.zoo.make_datasheet / models.ingest)")
    ap.add_argument("--load", help="loads/<id> or a load YAML path")
    ap.add_argument("--mesh")
    ap.add_argument("--units", choices=sorted(cad_load.UNIT_SCALE))
    ap.add_argument("--axis", type=float, nargs=3)
    ap.add_argument("--pivot", type=float, nargs=3, default=[0.0, 0.0, 0.0])
    ap.add_argument("--down", type=float, nargs=3, help="direction of gravity in mesh coordinates (default: the joint axis is assumed horizontal)")
    ap.add_argument("--material", choices=sorted(cad_load.DENSITY))
    ap.add_argument("--mass-kg", type=float)
    ap.add_argument("--max-settling-s", type=float, default=1.0)
    ap.add_argument("--target-deg", type=float, default=90.0)
    ap.add_argument("--out")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    text = pathlib.Path(a.datasheet).read_text(encoding="utf-8")
    mesh_warnings = []
    try:
        if a.load:
            load, note = load_load(a.load), f"loads file {a.load}"
        elif a.mesh:
            if not (a.units and a.axis and (a.material or a.mass_kg)):
                raise SystemExit("--mesh needs --units, --axis and --material or --mass-kg")
            c = cad_load.from_mesh(cad_load.read_mesh(a.mesh), units=a.units, axis=a.axis, pivot=a.pivot, material=a.material, mass_kg=a.mass_kg, down=a.down)
            mesh_warnings = [n for n in c.notes if n.startswith("LIKELY")]
            load = c.to_load(load_id=pathlib.Path(a.mesh).stem, targets_deg=(a.target_deg,), max_settling_s=a.max_settling_s)
            note = f"CAD mesh {a.mesh}: " + "; ".join(c.notes + [c.density_source]) + f" (equivalent point mass {c.equivalent_mass_kg:.4g} kg at {c.equivalent_length_m:.4g} m)"
        else:
            raise SystemExit("give --load or --mesh")
        r = tune(text, load, motor_id=pathlib.Path(a.datasheet).stem, load_note=note)
        r["warnings"] = mesh_warnings + r["warnings"]
    except (LoadError, cad_load.CadLoadError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    md = render(r)
    if a.out:
        pathlib.Path(a.out).write_text(md, encoding="utf-8", newline="\n")
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(r, indent=2, default=float), encoding="utf-8", newline="\n")
    print(md.encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
