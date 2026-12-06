# Version 2 plan: correct the scoring, re-test the claims, then improve the twin and controller

Started 2026-12-05 after a full review. Everything here remains **simulation only and pre-validation**.

## Findings that motivate this plan

| id | defect | where | effect |
|---|---|---|---|
| S1 | A Ki below `ki_seed` is snapped to 0 on a zero action, and the gain-change penalty takes `log` with a 1e-9 floor | `environments/rl_pid_env.py` | the `best_constant` baseline (Ki = 0.0113) loses a constant 0.3248 return in every episode; physics unchanged |
| S2 | Gain changes made outside `step` (re-tuned baselines) are not charged; the learned policy's are | `simulation/compare_controllers.py` | unequal scoring |
| S3 | The overshoot term ignores the step direction | env reward | after a downward target change the whole descent counts as overshoot |
| S4 | The feasibility filter uses the nominal plant, not the scenario's randomised plant | `compare_controllers._margin` | 4-5 of 100 test scenarios on the wrong side |
| P1 | RL plant randomisation draws one shared K from the Kt range (centre 1.97 mV s/rad, which predicts about 40,000 RPM no-load against 18,000 on the datasheet) | env `_sample_plant` | the tested plant is not the documented active twin |
| P2 | Gearbox efficiency is drawn up to 1.2 and clipped to 1.0 (29 % of scenarios lossless, 62 % in `ood`) | env / `sensitivity_ranges` | `ood` is easier in torque |

## Rules

1. The old behaviour stays reproducible: `scoring=legacy`, `plant=legacy` regenerate the v2-v4 numbers (guarded by a test).
2. The base twin and the base-code oracle tests are not changed. New physics and controller features are **opt-in, default off**.
3. `method_c` stays the active twin scenario; no alternative parameter set is promoted without bench data.
4. Seeds already looked at (40000-99999) are never used as new test seeds. Validation stays 40000+. New test ranges: 100000+ (re-scoring), 110000+ (v5), 120000+ (feedforward study; validation 41000+), 130000+ (v6).
5. Each experiment's primary test is written into `paper/decision_log.md` and committed **before** its test seeds are run.
6. One branch and one PR per phase, stacked, never pushed to `main`.

## Phases

| phase | branch | content | status |
|---|---|---|---|
| 1 | `fix/v2-scoring` | fix S1-S4 behind a legacy switch, tests, manuscript equation and oracle wording, trainer comment | done (PR #12) |
| 2 | `exp/v2-rescoring` | pre-specify, then re-evaluate the existing v3/v4 policies and the stronger baselines with corrected scoring on seeds 100000+ | done (PR #14): v3 headline claim withdrawn |
| 3 | `exp/v5-plant` | plant profile `spanning` (fixes P1, P2), retrain residual PPO around a generously searched constant, pre-specified test on seeds 110000+ | done (PR #15): v5 primary negative |
| 4 | `feat/v2-control` | gravity/friction feedforward, trapezoidal trajectories, derivative on measurement, bumpless Ki, back-drive efficiency, backlash; all opt-in; evaluated with parameter error | done (PR #13): feedforward primary negative |
| 5 | `paper/v2-correction` | correct the manuscript to the re-scored results | done (PR #16) |
| 6 | `exp/v6-scored-reward` | follow-up designed after phase 3: v5 trained on the scored return, pre-specified test on seeds 130000+ | done: primary criterion met by a small margin, seed-dependent; no adaptation claim |

## Not in this pass (needs hardware or a decision)

Bench data and identification on the real motor, driver/PWM/thermal model, bench-autotune firmware, PyBullet on this machine, promoting any parameter set to active.

## What the results suggest next (not done)

- Measure how often training yields a policy above the well-tuned constant (many more training seeds, rule written down first): after v6 only the selected seed is ahead by the median.
- Bench identification of the real joint. Every ranking here depends on an unvalidated model, and the feedforward study shows model quality decides whether feedforward helps.
- Widen the gain and trajectory bounds that the tuned controllers sit on, after deciding what noise and current limits justify them.

