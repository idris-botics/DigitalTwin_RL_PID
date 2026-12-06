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

| phase | branch | content |
|---|---|---|
| 7 | `exp/v7-many-seeds` | 20 more training seeds of the v6 configuration; pre-specified question "how often does a validation-selected policy beat the well-tuned constant?"; test seeds 140000+ |
| 8 | `feat/bench-published-tuners` | benchmark harness: published tuning rules vs this repo's tuners on held-out zoo motors, same spec, same metrics |
| 9 | `feat/universal-tuner` | one defined, non-dimensional tuning law with a few fitted meta-parameters, trained on some zoo motors, tested on held-out ones, compared with phase 8 |
| 10 | `feat/cad-load` | load mass, centre of mass and inertia from a CAD mesh/STEP export (stepscribe-style report), feeding `tuning.loads.Load` |

Needs hardware or a decision, not done here: bench identification of the real motor, promoting any parameter set, proprietary tool comparisons.
