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
| 13 | `exp/b3-stress` (#24, stacked on #23) | gains designed on the ideal linear plant, judged with friction, backlash, delay and noise; zoo 5000-5099 | done: all non-idealities, spec met 83 % universal, 15 % Tyreus-Luyben, 0 % analytic stage; declaring friction to the law hurts |
| 14 | `exp/b4-friction-rule` (#25, stacked on #24) | drop the friction branch of the law; zoo 6000-6099 | done: +15.7 points [+11.8, +19.8]; branch removed; spec met still falls from 94 % to 55 % at 20 % friction |
| 15 | `exp/b5-friction-comp` (#26, stacked on #25) | opt-in half-strength friction compensation; zoo 7000-7099 | done: +14.2 points [+10.6, +18.1] meeting the spec; 3 points worse if friction is declared where there is none; smooth friction model only |

What the results say, in one place: a learned residual is sometimes slightly better than a well-tuned constant and never better than the simple rule; a defined, non-learned law can be made to beat the classical published rules on this synthetic benchmark. Both statements are simulation-only on the zoo generator.

Next (not done): (1) bench identification of the real motor, because every ranking depends on an unvalidated model and the zoo shares its generator with the fit; (2) use the universal law as the base for any further learning (a residual on top of it, judged against it), with the rule written first; (3) [phases 13-15] measure real friction and test the compensation with stiction; friction and backlash inside the bench tests; (4) STEP input for the CAD load tool through an optional OpenCascade converter, after asking before installing anything.

Needs hardware or a decision, not done here: bench identification of the real motor, promoting any parameter set, proprietary tool comparisons.
