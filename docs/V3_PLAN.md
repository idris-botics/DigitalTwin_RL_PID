# Version 3 plan: measure the training lottery, benchmark against published tuners, define a universal tuner, read loads from CAD

Started 2026-12-06 after the version 2 correction (docs/V2_PLAN.md). Everything stays **simulation only and pre-validation**.

## Where v2 left us (the facts the plan is built on)

- Residual RL around a tuned constant is not shown to beat the constant: v3 claim withdrawn (scoring defect), v5 negative, feedforward study negative, v6 met its primary by +0.022 for one validation-selected seed, with the other four seeds below the constant by the median.
- A scenario-conditioned, non-learned rule beats every learned policy tried in fixed conditions.
- So the open questions are (1) how often does training succeed at all, (2) how does a defined, non-learned tuner compare with what practitioners already use, (3) can that tuner be made universal (any motor, any load) and still be defined by a few numbers, (4) can the load be taken from CAD instead of typed in.

## Rules (unchanged from v2, plus two)

1-6 as in docs/V2_PLAN.md (legacy switches, opt-in features, pre-specification committed before test seeds are run, one branch per phase, never push to main).
7. A comparison with "existing solutions" means published, re-implementable methods (Ziegler-Nichols, Cohen-Coon, IMC/lambda, SIMC, AMIGO, pole placement, relay autotune). Proprietary tools are NOT reproduced and no claim is made about them.
8. A fitted rule is fitted on training motors and judged on motors it never saw (disjoint zoo seeds).

## Phases

| phase | branch (PR) | content | status |
|---|---|---|---|
| 7 | `exp/v7-many-seeds` (#20) | 20 more training seeds of the v6 configuration; test seeds 140000+ | done: 7 of 20 seeds beat the well-tuned constant ("sometimes", Wilson 0.18-0.57); none beats the scenario rule |
| 8 | `feat/bench-published-tuners` (#18) | published tuning rules vs the analytic stage on held-out zoo motors (2000-2099) | done: every published rule costs more; analytic stage meets the spec in 93 % of cases vs 47 % for the best rule (rules are spec-blind) |
| 9 | `feat/universal-tuner` (#21, stacked on #18) | one five-parameter law fitted on motors 1000-1023, tested on 3000-3099 x 4 load families | done: cheaper than both comparators on free-inertia loads; gravity-arm cost advantage over Tyreus-Luyben not established; spec met in 93 % of cases |
| 10 | `feat/cad-load` (#19) | load inertia, centre of mass and gravity moment from a closed CAD mesh | done (tooling; no experiment) |
| 11 | `feat/identification` (#22, stacked on #21) | simulated pulse-test identification and relay autotuning (noise 0.5 and 2.0 counts) vs the universal tuner, zoo 4000-4099 | done: identification adds nothing for the universal law (-0.009, Holm p 0.17); relay Tyreus-Luyben (best relay rule) costs more on free-inertia loads (+2.89) and meets the spec in 55 % vs 96 %; gravity-arm interval includes zero; tests idealised (no friction) |
| 12 | `feat/auto-tune` (#23, stacked on #22, includes #19) | one command: datasheet text + load YAML or CAD mesh -> universal gains and a risk report | done (tooling; no experiment) |
| 13 | `exp/b3-stress` (#24, stacked on #23) | gains designed on the ideal linear plant, judged with friction, backlash, delay and noise; zoo 5000-5099 | PARTLY WITHDRAWN (friction model, see phase 17): the `friction` and `all` results are wrong; `ideal`, `backlash`, `latency` stand |
| 14 | `exp/b4-friction-rule` (#25, stacked on #24) | drop the friction branch of the law; zoo 6000-6099 | WITHDRAWN (friction model, see phase 17); the branch it removed has been restored |
| 15 | `exp/b5-friction-comp` (#26, stacked on #25) | opt-in half-strength friction compensation; zoo 7000-7099 | WITHDRAWN (friction model, see phase 17); compensation re-measured there |
| 16 | `fix/load-handling` (#27, stacked on #26) | bugs found reviewing the stack: arm mass and viscous friction ignored; `auto_tune` judged only the first payload and target; vertical joint axes treated as horizontal | done (no recorded result used those load fields) |
| 17 | `exp/b6-stick-slip` (#28, stacked on #27) | correction: the smooth friction model cannot hold a joint at rest; re-measured with stick-slip, zoo 8000-8099 | done: integral action +19.0 points, half compensation +27.6, over none; integral branch restored; all non-idealities: universal 72 % (not 83 %) |
| 18 | `exp/b7-conditional` (#29, stacked on #28) | integral action for declared friction only when the predicted error needs it, zoo 9000-9099 | done: adopted by the pre-set rule (-0.2 points with friction, +3.5 without); worse when friction is under-declared by half |
| 19 | `exp/backlash-check` (#30, stacked on #29) | gear play checked against a two-mass model (training motors, not pre-specified); encoder placement | done: the twin's backlash understates hunting (0 % vs 67 % still moving); the datasheet suggests a motor-shaft encoder, contrary to the project's assumption: check on the motor (T0) |
| 20 | `fix/export-safety` (#31, stacked on #30) | review of the hardware path: voltage limit ignored by export, feasibility and twin check; arm weight not counted; Arduino sketch safety | done (C and Arduino code not compiled: no compiler available) |
| 21 | `exp/b8-knocker` (stacked on #32) | impulsive friction compensation that needs no friction estimate (Hagglund-style pulses when stuck), zoo 10000-10099 | done: +37.3 points over PD, +20.8 over the adopted law told the true friction; 14 % still moving without friction (5 % for PD); recommended by the pre-set rule for unknown friction; offered in `auto_tune`; exportable since phase 25; simulation only |
| 22 | `exp/b9-knocker-robustness` (stacked on #33) | the knocker under breakaway 1.0 / 3.0 x sliding friction and 3 counts of encoder noise, zoo 11000-11049 (descriptive) | done: advantage holds except where breakaway torque exceeds the pulse cap (33 % vs 45 % for the integral law at breakaway 3 x, 20 % friction); `auto_tune` says so |
| 23 | `exp/b10-knocker-gravity` (stacked on #34) | the knocker on top of the law's gains on gravity-loaded arms, zoo 12000-12099 | done: +7.0 points with friction, -0.5 without, hunting +7.0 (rule met); offered in `auto_tune`; one arm geometry only |
| 24 | `feat/friction-probe` (stacked on #35) | measure static friction on the real joint: open-loop voltage ramp + output encoder -> breakaway share of stall torque (upper bound to declare; tells whether the knocker's cap is enough); protocol, log analyzer, simulation check on zoo 13000-13049 (B11) and 14000-14049 (B11b) | done: B11 failed one criterion (a false onset on a coarse noisy encoder), fixed with a noise-scaled threshold, B11b met all criteria; never run on hardware |
| 25 | `feat/export-knocker` (stacked on #36) | the knocker in exported controller code (Python, C, Arduino) from an `auto_tune` report | done (tooling; no experiment): Python export bit-identical to the simulated controller in a stick-slip twin; the C algorithm checked through a line-by-line Python port; C syntax and Arduino sketch not compiled |

What the results say, in one place: a learned residual is sometimes slightly better than a well-tuned constant and never better than the simple rule; a defined, non-learned law can be made to beat the classical published rules on this synthetic benchmark. Both statements are simulation-only on the zoo generator.

Next (not done): (0) settle where the encoder is (T0); (1) bench identification of the real motor, because every ranking depends on an unvalidated model and the zoo shares its generator with the fit; (2) use the universal law as the base for any further learning (a residual on top of it, judged against it), with the rule written first; (3) measure real friction with the breakaway probe (`docs/friction_probe.md`; breakaway only, sliding friction is not measured) and check phases 17-18 against it; compensation on gravity loads; friction and backlash inside the bench tests; (4) STEP input for the CAD load tool through an optional OpenCascade converter, after asking before installing anything.

Needs hardware or a decision, not done here: bench identification of the real motor, promoting any parameter set, proprietary tool comparisons.

**Merging:** the repository keeps branches after a merge, so merging the stacked PRs one by one from the bottom would not carry the upper ones to `main`. Use the combined branch `chore/integrate-v3` (everything above plus phase 7, conflicts resolved) or merge the stack from the top down.
