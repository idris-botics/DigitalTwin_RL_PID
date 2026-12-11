# Changelog

## Unreleased (version 2, see docs/V2_PLAN.md)

- **Breakaway probe (B11/B11b, simulation only):** `tuning/friction_probe.py` and `docs/friction_probe.md`: static friction as a share of stall torque from an open-loop voltage ramp and the output encoder, with a bench-log analyzer (`python -m tuning.friction_probe analyze`). In simulation the estimate was 1.02 times the truth at the median (90th percentile 1.13) with at most 10 degrees of travel; the first held-out run failed one criterion and was amended and re-run on fresh motors. Never run on hardware.
- **Impulsive knocker (B8, simulation only):** `controllers/knocker.py`, a pulse controller for stuck joints that needs no friction estimate; `tuning/impulsive.py`; `auto_tune` offers it for free-inertia loads. +37.3 points over PD and +20.8 over the integral law told the true friction on 100 unseen synthetic motors; 14 % of friction-free cases still moving at the end against 5 % for PD. Not in the exported controller; real driver, encoder and shock limits untested. B9: holds across breakaway ratios and encoder noise except where breakaway torque exceeds the pulse cap. B10: also offered on gravity-loaded arms (+7.0 points).
- **Opt-in controller and plant features** (default off, `docs/v2_control.md`): model feedforward, trapezoidal reference, derivative on
  measurement, bumpless Ki, direction-dependent gearbox efficiency, kinematic backlash. The pre-specified evaluation found feedforward plus
  trajectory *worse* than a well-tuned PID when the model is as uncertain as today's datasheet; it matches PID once the model is within about 10 %.
- **Scoring corrections in the RL environment and comparison** (S1-S4): a zero action no longer snaps a small Ki to 0 (the `best_constant`
  baseline was losing a constant 0.3248 return per episode to this); the gain-change penalty is finite at Ki = 0; re-tuned baselines are charged
  like the learned policy; overshoot follows the step direction; the feasibility filter uses the scenario's plant; episode metrics refer to the
  step since the last target change. `--scoring legacy` reproduces the v2-v4 numbers.
- Manuscript plant equation no longer counts the load inertia twice; the hindsight oracle is described as a bound for constant tuning only.
- **Re-evaluation under corrected scoring (frozen v3/v4 policies, fresh seeds 100000-100199): the version 1 headline RL claim is withdrawn.** v3 PPO minus the best constant, static: +0.20 [-0.03, +0.35] (first reported +0.61). v4 PPO and SAC are worse than the constant; TD3 is not distinguishable. See `paper/decision_log.md`.
- **v5: wider plant randomisation (`plant_profile: spanning`, opt-in) and a retrained PPO, pre-specified: negative.** PPO minus a generously tuned constant,
  static: -0.14 [-0.20, -0.11] (seeds 110000-110199). Post hoc, the policies improve their training reward (extra in-band term) but not the median evaluation return.
- **v6: v5 trained on the scored return, pre-specified (seeds 130000-130199).** PPO minus the well-tuned constant, static: +0.022 [+0.016, +0.032], which meets the
  recorded criterion by a small margin. The load-conditioned rule is not beaten by the median (no adaptation claim), and by the median the four unselected training
  seeds are below the constant (post hoc). New: `simulation/paired_policies.py`, `simulation/seeds_vs_constant.py`.
- **v7: how often does a training run beat the well-tuned constant? (pre-specified, 20 new seeds, test seeds 140000-140199):** 7 of 20 seeds do (Wilson 0.18-0.57), so "sometimes", not reliably; none of the 20 beats the scenario-conditioned rule; validation selection picked a winning seed in 4 of 4 groups of five (descriptive). New: `simulation/many_seeds.py`.
- **Benchmark B1 (pre-specified): published tuning rules vs the analytic stage** (`tuning/published.py`, `tuning/benchmark.py`, `results/bench_published`): Ziegler-Nichols (3 variants), Tyreus-Luyben, ZN reaction curve, Cohen-Coon (integrating limit) and SIMC on 100 held-out synthetic motors x 3 loads. The analytic stage costs less than every rule and meets the spec in 93 % of cases (best published rule 47 %); the rules are not designed for this spec, and nothing is claimed about proprietary tools or real motors.
- **Universal tuner (experiment U1, pre-specified; `tuning/universal.py`, `tuning/fit_universal.py`, `tuning/universal_eval.py`):** one closed-form law with five parameters fitted on 24 training motors (pole placement at the fastest bandwidth that keeps 46 degrees / 10 dB, integral action only for loads with gravity or Coulomb friction). On 100 held-out synthetic motors x 4 load families it costs less than the analytic stage and Tyreus-Luyben on free-inertia loads, meets the spec in 93 % of cases (analytic stage 70 %, Tyreus-Luyben 47 %), and is not more fragile in a small perturbation set; its cost advantage over Tyreus-Luyben on the gravity arm is not established, and on the heaviest inertial loads it meets the spec slightly less often than the analytic stage. Simulation only, same synthetic generator for fitting and testing.
- **CAD load import** (`tuning/cad_load.py`, `python -m tuning.cad_load`): mass, centre of mass, inertia about the joint axis and the holding-torque lever from a closed CAD mesh (STL/OBJ/GLB/PLY), every number labelled MEASURED / GIVEN / ASSUMED / LIKELY, replaced by the equivalent point mass the tuners use and optionally written as `loads/<id>.yaml`. Units are never guessed, STEP is refused with an instruction, open meshes are flagged. Inspired by the measured-versus-inferred separation of CAD-review tools; no new dependency.
- **Correction of public claims:** manuscript (new correction and v5 sections, earlier results marked superseded; `paper/correction.py`), README status row, `docs/rl_findings.md`, claims traceability.
- **Fix: loads were partly ignored.** The batch simulator and the universal tuner's design plant dropped a load's arm mass and joint viscous friction; `tuning.auto_tune` judged "spec met" on the first payload and target only (for `arm_1kg_10cm`: 0.2 kg to 30 deg). It now reports the worst case over every payload extreme and target, warns about failing cases and a current limit that is exceeded, says when declared Coulomb friction is not in the prediction, and surfaces mesh problems. `--down x y z` gives the gravity direction for CAD meshes (before, every joint axis was assumed horizontal). No recorded experiment used these load fields, so no result changes.
- **CORRECTION: the friction results of B3, B4 and B5 are withdrawn.** The smooth Coulomb friction used there is zero at rest, so a controlled joint creeps onto its target; the final error was understated about 15-fold. Re-measured with stick-slip friction (experiment B6, pre-specified, `tuning/stiction.py`, `results/stick_slip_b6`): integral action for declared friction **is restored** to the universal law (+19.0 points of cases meeting the spec over none), half-strength compensation stays as an alternative (+27.6 points), and with all non-idealities the universal law meets the spec in 72 % of cases, not 83 %. Where the entries above on friction disagree with this one, this one holds.
- **Experiment B7 (pre-specified):** `tuning.auto_tune` adds integral action for declared friction only when the predicted error without it exceeds the accuracy limit. Against always adding it: -0.2 points with friction present, +3.5 when it is absent, but worse when the friction is under-declared by half (declare the upper estimate).
- **Model check, gear play** (`tuning/backlash_check.py`, development diagnostic): the twin's kinematic backlash understates hunting (with 1 degree of play, 0 % of universal-law cases still moving at the end against 67 % with two masses); shares meeting the spec change little. **Open question:** the datasheet suggests the encoder is on the motor shaft, not the output shaft as assumed; new test T0 in `docs/validation_plan.md`.
- **Fix, safety: a load's limits did not reach the hardware path.** Exported Python/C/Arduino code saturated at the supply voltage even when the load set a lower `max_voltage_V`; the feasibility check and the twin check ignored it too, and feasibility counted no weight for the arm itself. The Arduino sketch now starts with the motor disabled and reads the encoder counter with interrupts off; export refuses controller options it does not implement; the simulated relay test includes arm mass, viscous friction and gravity. The shipped load files set no voltage limit and no arm mass. The sketch has not been compiled (no compiler available here).

All results are simulated on the preliminary twin unless stated; nothing has been validated on hardware.

## Group 4-5 (RL environment, comparison, PyBullet interface)
- `RL_PID_Env` (Gymnasium, shared twin physics, domain randomisation, mid-episode payload/target changes, reward breakdown), `rl/train_ppo.py` (PPO/SAC/TD3 with SB3, multi-seed), `simulation/compare_controllers.py` (paired held-out scenarios, bootstrap CIs, Wilcoxon, failure analysis, OOD regime).
- Revised after review: Ki can rise from zero (`ki_seed`), Kd bound 2 (noise), chatter weight 0.5, 5 PPO seeds, policies committed (`rl/policies/ppo_v2`). Comparison now has a best-constant baseline and a re-tuning bandit, both chosen/defined without the test seeds, validation-selected PPO seed, one pre-specified primary test, Holm-adjusted secondary tests, infeasible scenarios reported separately, policy hashes and library versions in the manifest.
- Review round 3: v3 confirmed on fresh seeds 60000-60099 (`results/controller_comparison_v3_fresh/`, labelled confirmatory; 50000+ relabelled exploratory); headroom captured, per-seed Holm wording, success rate descriptive; PyBullet Linux CI job passed (9 tests, none skipped).
- Review round 2: PPO weights now actually committed (`*.zip` had been ignored, contrary to the earlier note), SHA-256 in meta and manifest; stronger hindsight oracle (48 random + Ki=0 grid + best constant/bandit/Tuned); validation-selected checkpoints; training-instability report; v3 residual experiment (`docs/rl_findings.md`): +0.51 median return over the best constant (CI [+0.30, +0.83]), design chosen after seeing v2 test results.
- Result (simulated, pre-validation): PPO is WORSE than the best constant gains in all three regimes (primary: median return difference -1.75, CI [-2.00, -1.53]); the original 'PPO beats the bandit-level baselines' reading of PR #10 is withdrawn.
- The bandit README table gained a best-constant row: it matches the policy's share within 2 % (94.7 %) at about 9 % higher cost.
- Zoo sampling ranges moved into the YAML; PyBullet URDF tensors made valid (untested against PyBullet; Linux CI job added).
- PyBullet could not be installed here; `docs/pybullet_install_windows.md` records what was tried; `pybullet_sim/` has a tested URDF generator and an untested wrapper.

## Group 3B (bring your own motor)
- Motor profiles with provenance, units and validation; derivation engine with intervals and conflict reports; `--motor` on scripts, trainer and demos.
- Datasheet ingestion (text, CSV, text PDF, optional OCR) with mandatory per-value confirmation, ambiguity questions and a curve digitiser.
- Load/task definitions; analytic, optimised and robust PID tuning with margins, sanity checks, tier labels, reports and code export (Python, C, Arduino).
- Closing the loop: identification to a candidate profile (Tier 2 only if the fit passes), relay-feedback refinement (Tier 3), on-hardware protocol.
- `dtrl` command-line interface, browser motor dropdown, synthetic motor zoo (20 motors) with stability, spec, price-of-uncertainty and calibration results.

## Group 3 (simulation programme and validation tooling)
- G3.1 Full metric set (IAE, ISE, ITAE, MAE, effort, peak current, energy, time to band), raw-log schema and manifests, fixed method styles, `simulation/simulate_pid.py` with regenerable, byte-identical results.
- G3.2 Sensitivity study (`simulation/sensitivity.py`): one-at-a-time, Morris screening with bootstrap CIs, Ke/Kt consistency, RL robustness preview, bare and loaded conditions; command-delay support in the twin.
- G3.3 Datasheet-consistency derivation and inactive alternative parameter sets `method_d`, `method_d2`, `method_d3` (`docs/parameter_derivation.md`).
- G3.4 Bench validation plan and report template (`docs/validation_plan.md`).
- G3.5 `validation/`: bench-CSV loader with sanity checks, identifiability-aware identification, comparison and pass/fail, synthetic data.
- G3.6 Documentation pass (README status, architecture, glossary, ruff/mypy configuration).

## Group 2 (single source of truth)
- YAML is the only place motor constants live; generated JS config, shared `physics.js`, 83k-triangle CAD mesh embedded by the generator.
- Joint model (inertia, gravity, friction, disturbances), optional driver current limit, factory.
- Cross-implementation tests, base-code oracle (CI-aware), unit tests, 99 % coverage of `models/`, `controllers/`, `simulation/metrics.py`.
- Bugs fixed: explicit RK4 unstable for L > 0 (now sub-steps; raises beyond a cap), negative-step metrics.

## Group 1 (bug fixes)
- Real armature current logged when L = 0; Tuned preset as default gains (legacy kept); non-overlapping matplotlib layout; browser fixes (arm default, camera refit, badge, favicon); torque-feasibility check and banner; seeded trainer with metadata and parity tests; repository hygiene.

## Bench-test identification and relay autotuning (experiment B2, pre-specified; `tuning/identify.py`, `tuning/identification_eval.py`, `results/identification_b2`)
- Simulated pulse-test identification and Astrom-Hagglund relay autotuning (feeding the Ziegler-Nichols / Tyreus-Luyben rules), with encoder quantisation and measurement noise, on zoo motors 4000-4099 x 4 load families.
- Result: identifying the plant did not help the universal tuner (difference -0.009 [-0.014, -0.002], Holm p 0.17); the relay-fed Tyreus-Luyben rule, the best relay variant, costs more than the universal tuner on free-inertia loads (+2.89 [+2.14, +3.96]) and meets the spec in 55 % of cases vs 96 %; on the gravity arm the median interval includes zero. Idealised tests (no friction): an upper bound, simulation only.

## End-to-end universal tuning (`tuning/auto_tune.py`)
- `python -m tuning.auto_tune --datasheet motor.txt --load loads/<id>.yaml` (or `--mesh part.stl --units mm --material aluminium --axis 0 0 1`): datasheet text + load (YAML or CAD mesh) -> universal-law gains, margins, predicted step metrics, share of perturbed plants meeting the spec, warnings (current at stall, Kd = 0, gravity without Ki) and a provenance list (ASSUMED answers, datasheet conflicts, parameter intervals). Example in `results/auto_tune_demo/` (synthetic datasheet). Simulation only, not validated on hardware.

## Stress test against unseen non-idealities (experiment B3, pre-specified; `tuning/stress.py`, `results/stress_b3`)
- Gains designed on the datasheet linear plant, judged in the full twin with friction (5 % of stall torque), 1 degree backlash, extra delay and noise (zoo motors 5000-5099 x 4 loads). Universal law meets the spec in 95 % of cases ideal and 83 % with everything; Tyreus-Luyben 52 % to 15 %; analytic stage 70 % to 0 %.
- Negative finding: declaring friction to the universal law (which switches integral action on) meets the spec less often (-16.7 points); `auto_tune` now warns about it. Simulation only; the non-ideality sizes are assumptions.

## Universal law: declared friction no longer switches integral action on (experiment B4, pre-specified; `tuning/friction_rule.py`, `results/friction_b4`)
- On fresh zoo motors (6000-6099), never adding integral action for declared Coulomb friction met the spec more often than the old branch (+15.7 points [+11.8, +19.8]); the branch was removed. Gravity loads are unchanged and no earlier result changes. A conditional rule was tried and rejected on training motors.
- Remaining weak point: the share meeting the spec falls from 94 % (no friction) to 55 % (20 % of stall torque). Simulation only.

## Opt-in friction compensation (experiment B5, pre-specified; `controllers/feedforward.py`, `tuning/friction_comp.py`, `results/friction_comp_b5`)
- Half-strength, error-driven Coulomb-friction compensation. On fresh zoo motors (7000-7099, free-inertia loads, with backlash, delay and noise) it met the spec more often (+14.2 points [+10.6, +18.1]); declaring friction where there is none cost 3 points, and command activity rises.
- `auto_tune` lists it as an option when a free-inertia load declares friction; gains are unchanged and the exported controller does not include it. Simulation only, smooth friction model.
