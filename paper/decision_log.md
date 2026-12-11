# Decision log (replaces a pre-registration for the RL experiments)

The RL experiments were **not pre-registered** before they were run. This log records, in order, what was decided when, so readers can judge which results are confirmatory. Commits are from the project history (`git log`).

| Step | What was decided / run | Evidence level |
|---|---|---|
| v2 design (commit 6e2b599 and earlier) | Multiplicative residual-free actions, Kp/Ki/Kd bounds, reward weights, 5 seeds, checkpoint = best on the training-evaluation seeds. Comparison on test seeds 50000-50099 with a best-constant baseline chosen on validation seeds 40000+ and a hindsight oracle. | Design fixed before its own test run: pre-specified for v2. Result: PPO worse than the best constant (primary median difference -1.75). |
| Review of v2 (before v3) | Statistics rules fixed: return primary metric; one primary test (validation-selected PPO minus best constant, `static`, feasible scenarios, paired median difference with 95 % bootstrap CI); Holm over the secondary family; infeasible scenarios (margin < 1 at any point) reported separately; checkpoints chosen on validation seeds. | Fixed before v3 was run. |
| v3 design (commit 051e238) | Residual formulation around the validation-chosen best constant, lower learning rate, shaped reward (time outside the 2 % band), 400k decisions, 3 seeds, checkpoint selection on validation seeds. **Chosen after seeing the v2 test results on seeds 50000+.** | Seeds 50000+ are EXPLORATORY for v3. |
| v3 on seeds 50000-50099 | Run once; labelled exploratory. | Exploratory. |
| v3 on seeds 60000-60099 | Run once, nothing trained or selected on them. | **Confirmatory** for v3. |
| v4 design | Smaller residual range (span 1.5, Ki offset 10), 200k decisions, PPO, SAC and TD3, 3 seeds each. Fixed before looking at the 60000+ results for v4 purposes; run once on seeds 70000-70099. | **Confirmatory** for v4 (a separate experiment). |
| Post-hoc constant-sensitivity analysis | Added **after** the confirmatory runs because the learned policies end at nearly constant gains (median PPO gains vary little across scenarios, the `*Gain*` macros in `paper/generated/numbers.tex`). Two extra constants derived on validation seeds only: an extended-search best constant and the PPO policy's median gains on the validation scenarios. Evaluated once on the test seeds. | POST HOC, labelled as such wherever reported. |

Rules kept throughout: nothing was re-tuned on seeds 50000+, 60000+ or 70000+; every run is in `experiment_ledger.csv`; negative results are reported (v2 failure and instability, TD3, SAC mixed, no helpful policy in `changes` for v4).

Known departures from the paper-preparation prompt: no formal pre-registration file for the RL runs (this log instead); no hardware data (scope decision: simulation only, hardware sections are a replication plan); the related-work search is incomplete (see `literature_log.md`).

## Update (after the first paper draft)

- A first post-hoc look (seeds 60000-60099; constants derived on validation seeds only) found that a much larger validation search for the constant already recovers most of the residual-PPO gain (extended constant: static +0.48, changes +0.60, ood +0.21 median return over the original best constant, against PPO +0.61, +0.58, +0.45). This changed the decision: the paper is framed around the evaluation protocol (how much of an apparent RL gain survives a properly tuned constant), with the residual-RL result as a secondary result; the final title waits for the sensitivity result.
- Because seeds 60000+ had already been used for the v3 confirmatory comparison, the full post-hoc analysis (extended constant, policy-distilled constants, a non-learned scenario-conditioned baseline, gain scatter) is run once on a fresh seed range, 80000-80099 (ledger L12, L13). Related work is extended only after the claims are final; more seeds are added only if the residual claim survives the check.

## Update (after the reframing was accepted)

- Reframing accepted and the title stands. The post-hoc sensitivity table was recomputed independently from `results/constant_sensitivity_v3_80k/per_episode.csv` and matches.
- Kd-bound check added as a supplement item (ledger L14): the extended-constant search is repeated with the Kd upper bound raised from 2 to 4 (constants only; the learned policy keeps its training environment), constants derived on validation seeds, evaluated once on a fresh range 90000-90099. It reports whether the constants move off the bound and whether the policy minus extended-constant difference changes. Nothing is re-tuned on seeds 50000+, 60000+, 70000+ or 80000+; no training seeds are added; related work is not extended.
- Wording fixed: most of the policy's gain over the original constant is a better constant; a small residual remains in static and ood (about 1.8 % and 0.6 % of |return|) and is not attributed to adaptation. Wilcoxon 1945, the Lawrence et al. journal details and the Tobin IROS acceptance stay in `unverified_refs.md` and are not marked verified. LaTeX is not compiled here: see `static_check_report.md`.


## Correction: scoring defect found 2026-12-05 (docs/V2_PLAN.md)

A review found that the original `best_constant` baseline (Ki = 0.0113) was snapped to Ki = 0 by a zero action and charged a gain-change penalty of 0.3248 return in every episode, with identical physics; the learned policies use Ki = 0 and never paid it. Three smaller scoring defects were found with it (S2-S4). All v2-v4 numbers above were produced with this scoring (now `--scoring legacy`).

**What is already known before the re-evaluation:** subtracting the constant shift from the committed per-episode files gives, for the v3 primary comparison on seeds 60000+, median +0.29, 95 % CI [-0.04, +0.43] (reported: +0.61). So the expectation is a smaller and possibly null effect.

### Pre-specification of the re-evaluation (written and committed before seeds 100000+ were run)

- **Frozen:** the committed selected policies of v3 and v4 (PPO, SAC, TD3), the plant randomisation of those experiments (`plant` unchanged), every baseline procedure and search budget. They were trained and their checkpoints chosen under the legacy scoring; nothing is retrained or reselected, except that the reported training seed and all constant and rule baselines are chosen on validation seeds 40000-40039 under the corrected scoring.
- **Scoring:** corrected.
- **Test seeds:** 100000-100199 (200 per regime), never used before. Run once.
- **Primary:** validation-selected v3 PPO minus `best_constant` (original search budget), `static`, feasible scenarios, paired median return difference, 95 % bootstrap CI and Wilcoxon signed-rank.
- **Decision rule:** the claim that the residual PPO beats a validation-tuned constant is kept only if that CI excludes zero in the positive direction and p < 0.05; otherwise it is withdrawn.
- **Secondary (Holm within each results set):** the other regimes and controllers; v4 PPO, SAC, TD3; and, from `constant_sensitivity.py` on the same test seeds, v3 PPO minus the extended-search constant and minus the scenario-conditioned rule, and each of those minus `best_constant`.

### Result of the re-evaluation (seeds 100000-100199, run once; commit 31c095b)

**Primary:** validation-selected v3 PPO (`ppo_s1`) minus `best_constant`, static, 176 feasible scenarios: median +0.204, 95 % CI [-0.026, +0.350], Wilcoxon p = 4.2e-07. The CI includes zero, so **by the pre-specified rule the claim that the residual PPO beats a validation-tuned constant is withdrawn.** The rank test and the mean difference (+0.50 [+0.35, +0.67]) still favour the policy; the rule required both the median CI and the test.

| v3/v4 static primary, policy minus `best_constant` | as first reported (legacy scoring) | re-evaluated (corrected scoring, seeds 100000+) |
|---|---|---|
| v3 PPO | +0.610 [+0.286, +0.752] (seeds 60000+) | +0.204 [-0.026, +0.350] (not distinguishable) |
| v4 PPO | +0.352 [+0.343, +0.359] (seeds 70000+) | -0.203 [-0.237, -0.158] (worse) |
| v4 SAC | +0.253 [+0.120, +0.315] (mixed) | -0.132 [-0.329, -0.022] (worse) |
| v4 TD3 | -0.170 [-0.285, +0.089] (not distinguishable) | -0.016 [-0.161, +0.155] (not distinguishable) |

The two columns differ in scoring and in test seeds. The v4 rows are secondary here; their unadjusted p-values (static PPO 1.3e-05, SAC 3.6e-06, TD3 0.052) do not change reading under a Holm adjustment over the run's own family.

**Secondary, v3 sensitivity** (`results/v2_sensitivity_v3/secondary_holm.md`, Holm over 12 comparisons):
- PPO minus the extended-search constant: static +0.084 [+0.049, +0.108], changes +0.189 [+0.015, +0.420], ood +0.038 [+0.021, +0.061], all Holm p < 0.01. A small residual advantage remains over this constant. In static and ood the extended constant sits at the Kd upper bound (2.0).
- PPO minus the scenario-conditioned rule: static -0.080 [-0.128, -0.015], changes +0.007 [-0.070, +0.138], ood -0.158 [-0.241, -0.009]; none significant after Holm (p = 0.37). No evidence that the policy beats a simple non-learned rule, so no adaptation claim.
- Extended constant minus original: changes +1.94 [+1.48, +2.21]; static and ood median CIs include zero. In `changes` almost all of the policy's gain over `best_constant` (+1.93) is the original-budget constant being poorly tuned.
- In the comparison runs, v3 PPO still beats `best_constant` in `changes` (+1.93 [+1.73, +2.75]); in `ood` the median CI includes zero (+0.040 [-0.108, +0.308]).

The header of `results/v2_sensitivity_v3/summary.md` says "post hoc": that is the script's fixed wording; this run of it was pre-specified (secondary). The Holm script was committed before the results were read.

**Consequence:** version 1's headline RL result does not stand. The manuscript, README and findings page are to be corrected (phase 5).

## Pre-specification of experiment v5 (written and committed before its training and before seeds 110000+ were run)

- **Question:** with corrected scoring and a plant randomisation that spans the open motor constants (`plant=spanning`, docs/V2_PLAN.md P1, P2), does a residual PPO beat a *generously tuned* constant, and does it beat a non-learned scenario rule?
- **Reference and baselines:** all derived on validation seeds 40000-40039 under the same environment. The residual reference is the extended-search constant of the `static` regime (Kp 27.28, Ki 0, Kd 1.085; `results/v5/residual_base.json`).
- **Training:** `rl/ppo_v5.yaml`, PPO with the v3 hyperparameters, 5 seeds, 400k decisions; checkpoints selected on validation seeds 40000-40029; the reported seed is the one with the best validation return, per regime, as before.
- **Test seeds:** 110000-110199 (200 per regime), never used before. Run once.
- **Primary:** validation-selected v5 PPO minus the extended-search constant, `static`, feasible scenarios, paired median return difference, 95 % bootstrap CI and Wilcoxon signed-rank.
- **Decision rules:** "learning helps beyond a well-tuned constant on this plant" only if that CI excludes zero in the positive direction and p < 0.05. Any wording about *adaptation* additionally requires beating the scenario-conditioned non-learned rule (same test).
- **Secondary:** the other regimes; PPO minus the scenario rule; every training seed; the hindsight oracle (`compare_controllers.py`).
- **No re-tuning** on 110000+. A negative result is reported as such.

### Result of v5 (seeds 110000-110199, run once; training and evaluation at commit 4b336ae)

**Primary:** validation-selected v5 PPO (`ppo_s4`) minus the extended-search constant, static, 187 feasible scenarios: median -0.139, 95 % CI [-0.202, -0.109], Wilcoxon p = 3.9e-18. **The policy is worse than the well-tuned constant. "Learning helps beyond a well-tuned constant on this plant" is not supported,** and so no adaptation wording is available either.

**Secondary** (`results/v5_sensitivity/secondary_holm.md`, Holm over 11 comparisons; `results/v5_compare_*`):
- PPO minus the extended constant: changes +0.029 [-0.226, +0.097] (median not distinguishable; the mean, -0.67, favours the constant), ood -0.030 [-0.131, -0.003].
- PPO minus the scenario-conditioned rule: static -0.239 [-0.279, -0.202], changes -0.054 [-0.133, +0.014], ood -0.212 [-0.240, -0.172].
- Every training seed is below `best_constant` (original budget) in static and ood by the median; in changes every seed is above it, but that constant is poorly tuned there (extended minus original: +0.61 [+0.37, +0.98]).
- Hindsight oracle headroom over `best_constant`: static 17.6 %, changes 30.9 %, ood 21.8 % of |return| (a bound for constant tuning per scenario only).

**Post hoc, validation seeds only** (`simulation/reward_gap_check.py`, `results/v5_reward_gap.md`): in static and changes, all five policies beat "zero action" (= the reference constant) on average under the *training* reward (which adds the in-band term, `w_band: 1.0`) and all five are worse than it, by the median, under the evaluation return (in `changes` their means are slightly better, so the picture there is mixed). Training did optimise something; it was not the quantity scored. v3 and v4 trained with the same extra term. This is an explanation to test, not a result: a run that trains on the evaluation reward would need its own pre-specification and unused test seeds. Nothing was re-run on 110000+.

The header of `results/v5_sensitivity/summary.md` says "post hoc": fixed wording of the script; this run was pre-specified.

## Pre-specification of experiment v6 (written and committed before its training and before seeds 130000+ were run)

- **Why, and how to read it:** the post-hoc check on v5 (`results/v5_reward_gap.md`, validation seeds) suggested that the policies optimised the in-band training term and not the scored return. v6 tests that. It is a further experiment on the same question, motivated by results already seen, and is to be read as such; v5's negative result stands whatever v6 shows.
- **One change against v5:** training uses the scored reward (`w_band: 0`, `rl/ppo_v6.yaml`). Plant (`spanning`), reference gains, hyperparameters, 5 seeds, 400k decisions, checkpoint selection on validation seeds 40000-40029 and the choice of the reported seed per regime on 40000-40039 are as in v5.
- **Baselines:** the extended-search constant and the scenario-conditioned rule are the cached v5 ones (derived on validation seeds only).
- **Test seeds:** 130000-130199 (200 per regime), never used before. Run once.
- **Primary:** validation-selected v6 PPO minus the extended-search constant, `static`, feasible scenarios, paired median return difference, 95 % bootstrap CI and Wilcoxon signed-rank.
- **Decision rules:** "learning helps beyond a well-tuned constant on this plant" only if that CI excludes zero in the positive direction and p < 0.05. Wording about *adaptation* additionally requires beating the scenario-conditioned rule by the same test.
- **Secondary (Holm within each results set):** the other regimes; v6 PPO minus the scenario rule; every training seed and the hindsight oracle (`compare_controllers.py`); the validation-selected v6 policy minus the validation-selected v5 policy on the same seeds (`simulation/paired_policies.py`), which measures the effect of the training reward.
- **No re-tuning** on 130000+. A negative result is reported as such.

### Result of v6 (seeds 130000-130199, run once; training and evaluation at commit 740d9a2)

**Primary:** validation-selected v6 PPO (`ppo_s0`) minus the extended-search constant, static, 195 feasible scenarios: median +0.022, 95 % CI [+0.016, +0.032], Wilcoxon p = 1.5e-12 (mean +0.132). **The recorded criterion is met: by the rule, "learning helps beyond a well-tuned constant on this plant". The margin is small.**

**Adaptation:** not supported. Policy minus the scenario-conditioned rule, static: median -0.106 [-0.151, -0.049], mean +0.173, p = 0.95.

**Secondary** (`results/v6_sensitivity/secondary_holm.md`, Holm over 11; `results/v6_compare_*`):
- PPO minus the extended constant: changes +0.040 [-0.011, +0.087] (Holm p = 1), ood +0.044 [-0.014, +0.068] (Holm p = 9.3e-4; the median interval includes zero).
- PPO minus the scenario rule: changes +0.026 [-0.041, +0.079], ood -0.171 [-0.241, -0.065] by the median (mean +0.605, Holm p = 1).
- Selected v6 minus selected v5 policy, same scenarios (`v6_minus_v5.md`, Holm over 3): static +0.140 [+0.118, +0.183], changes -0.004 [-0.072, +0.050], ood +0.016 [-0.021, +0.099]. Mean differences +0.318, +0.441, +0.742.
- The frozen v5 policy on these new seeds is again below the extended constant (static -0.121 [-0.171, -0.094], `results/v6_ref_v5`).
- Hindsight oracle headroom over `best_constant`: static 17.7 %, changes 29.3 %, ood 19.1 % of |return|.

**Post hoc (not pre-specified), every training seed against the extended constant** (`simulation/seeds_vs_constant.py`, `results/v6_sensitivity/seeds_vs_ext.md`): static median differences +0.022 (selected), -0.047, -0.118, -0.052, -0.048; two of the four unselected seeds have intervals below zero; three of those four have a positive mean. The primary result holds for the policy that the pre-specified validation rule picked. It does not show that a training run reliably yields a policy above the constant by the median.

**Reading:** v6 is a further experiment on the same question, designed after v5's results; v5 stays negative. No re-tuning was done on 130000+. The headers of `results/v6_sensitivity/summary.md` and `results/v6_ref_v5/summary.md` say "post hoc": fixed wording of the script.


## Pre-specification of experiment v7 (written and committed before its training and before seeds 140000+ were run)

- **Why, and how to read it:** v6 met its primary by +0.022 for one validation-selected training seed while the other four seeds were below the constant by the median (post hoc). That is a statement about five runs. v7 asks the question that matters for any claim: *how often does one training run of this configuration produce a policy above a well-tuned constant?* It is designed after seeing v6, and is a measurement of reliability, not a new attempt to find a winning policy.
- **Change against v6:** none, except 20 NEW training seeds (10-29; v6 used 0-4). `rl/ppo_v7.yaml` equals `rl/ppo_v6.yaml` apart from the seed list (`tests/test_v7_setup.py`). Same plant (`spanning`), scored reward, 400k decisions, checkpoint selection per seed on validation seeds 40000-40029.
- **Baselines:** the extended-search constant and the scenario-conditioned rule, cached from v5/v6 (derived on validation seeds only; copied into `results/v7_sensitivity/cache_static`). Neither depends on the policies.
- **Test seeds:** 140000-140199, never used before, `static` regime only (the primary regime of v5/v6; no multiplicity from other regimes). Run once. Comparison run with `--oracle-candidates 8` (the oracle is not used in this analysis).
- **Per-seed outcome:** the validation-selected checkpoint of the seed, minus the extended-search constant, paired on the feasible scenarios; SUCCESS if the median difference is positive and its 95 % bootstrap interval excludes zero.
- **Primary:** the number of successes among the 20 seeds, with its Wilson 95 % interval (`simulation/many_seeds.py`, committed with this pre-specification and tested on synthetic data).
- **Decision rule (fixed now):** 15 or more of 20 successes -> "training reliably yields a policy above the well-tuned constant on this plant" (Wilson lower bound above one half); 5 or fewer -> "training rarely does" (upper bound below one half); otherwise "sometimes". Whatever the count, a statement about *adaptation* additionally needs the policy to beat the scenario-conditioned rule, which is reported with the same success definition.
- **Secondary, descriptive (no further decision rules):** distribution of per-seed median and mean differences; number of successes after Holm adjustment over 20; the v6 protocol repeated on four groups of five seeds (pick the highest validation return in each group, report whether it succeeded); Spearman correlation between a seed's validation return and its test median difference; success against the scenario rule.
- **Not pooled:** the five v6 seeds were evaluated on seeds 130000+ and are reported separately; they are not added to the 20.
- **No re-tuning** on 140000+. A negative or mixed result is reported as such; there is no second v7 run.

### Result of v7 (seeds 140000-140199, `static`, run once; policies committed at 7358de9, training from bf0a87c)

**Primary:** **7 of 20 training seeds succeed** against the extended-search constant (median difference positive, 95 % interval excluding zero); Wilson 95 % interval for the share 0.18 to 0.57. By the rule fixed beforehand (15 or more reliable, 5 or fewer rare), the reading is: **training sometimes yields a policy above the well-tuned constant on this plant.** It does not do so reliably.

**Size and spread:** per-seed median differences from -0.113 to +0.065 (quartiles -0.030 / -0.006 / +0.028), i.e. at most a few hundredths of a return unit either way. A positive median in 8 of 20 seeds, a positive mean in 13 of 20. After Holm adjustment over 20 tests the same 7 seeds remain significant.

**Adaptation:** none of the 20 seeds beats the scenario-conditioned rule by the same success definition (0 of 20, Wilson 0.00 to 0.16); the median seed is about 0.1 below it. No adaptation claim.

**Descriptive, as pre-specified:** the v6 protocol repeated on four groups of five seeds (pick the highest validation return in each group) picked a succeeding seed in 4 of 4 groups (+0.050, +0.065, +0.021, +0.036); the Spearman correlation between a seed's validation return and its test median difference is +0.82. So validation selection is informative on this plant, which is why v6's selected seed passed while four unselected ones did not. Only four groups: this is a pattern, not a test.

**Reading:** a learned residual controller can be selected to beat a well-tuned constant by a small margin, but only about one training run in three is above it, none is above the simple rule, and the benefit depends on a validation step that costs extra simulation. v7 is a further experiment on the same question; v5's negative result and the withdrawal of the original claim stand. Not pooled with the five v6 seeds (different test seeds). The headers of `results/v7_sensitivity/summary.md` say "post hoc": fixed wording of the script.

## Pre-specification of benchmark B1: published tuning rules vs this repository's analytic stage (written and committed before motors 2000-2099 were run)

- **What it is, and what it is not:** a simulation benchmark of re-implementable published rules (`tuning/published.py`: Ziegler-Nichols closed-loop in three variants, Tyreus-Luyben, Ziegler-Nichols reaction curve, Cohen-Coon integrating limit, SIMC tight and spec-aware) against this repository's analytic stage (`pole_placement_design`: pole placement at half the allowed settling time, lowered until 45 degrees / 6 dB margins hold). Proprietary autotuners (drive firmware, MATLAB/Simulink PID Tuner, vendor tools) are not reproduced; nothing is claimed about them.
- **Cases:** zoo motors with seeds 2000-2099 (zoo seeds 0-19 were used earlier; 1000-1007 were used for development), three load inertia ratios (0, 1, 4 times the rotor inertia reflected to the motor shaft; point mass on a 0.1 m arm, no gravity), two information settings: `true` (exact linear plant) and `datasheet` (plant derived from the published-style datasheet text only). 300 cases per setting. Every method's gains are judged on the TRUE nonlinear twin (`tuning.optimize.evaluate`: voltage saturation, encoder quantisation, digital delay, derivative filter of 10 ms).
- **Spec and metrics:** stable, overshoot <= 5 %, settling <= 1 s, steady-state error <= 0.5 deg. Cost: the repository's tuning cost (`tuning/optimize.py`). Reference: best cost of a 150-candidate random search around the analytic design, reported as a ratio, not an oracle.
- **Fixed before the run (development only on zoo seeds 1000-1007):** the spec-aware methods aim at HALF the allowed settling time, the convention of `tuning.zoo.run_one`; a first version aiming at the limit itself sat on the edge of the spec and was changed. No other parameter was adjusted.
- **Primary:** with `datasheet` information, per published rule, the paired per-case cost difference (rule minus `pole_placement_design`): median, 95 % bootstrap interval, Wilcoxon p, Holm over the 8 rules. "The analytic stage costs less than rule X on this benchmark" only if the interval is above zero. Meeting-spec shares (Wilson intervals), noise-limit shares and the `true` setting are descriptive.
- **Stated caveats, before seeing results:** the analytic stage is designed around this very spec and cost while the published rules target other objectives (quarter-decay disturbance rejection, a fixed response shape), so a gap shows that spec-blind rules do not meet this spec, not that they are poor rules. The rules assume an ideal derivative; the controller has the fixed 10 ms filter. The reaction-curve rules use the exact slope and apparent dead time of the linear model (a noise-free step test). Zoo assumptions (`tuning/zoo.py`) apply; this says nothing about real motors.
- **Run once** on 2000-2099; no re-tuning; negative or unflattering results are reported as such.

### Result of benchmark B1 (zoo seeds 2000-2099, run once at commit 363b23d; `results/bench_published/`)

**Primary (as pre-specified):** with `datasheet` information, every published rule costs more than the analytic stage, paired over 300 cases, Holm-adjusted p below 1e-15 for all eight: median cost difference (rule minus analytic stage) +4.17 [+2.97, +6.00] ZN closed-loop, +1.20 [+0.77, +1.98] ZN some overshoot, +3.35 [+2.66, +4.68] ZN no overshoot, +1.26 [+0.70, +2.29] Tyreus-Luyben, +11.53 [+7.35, +14.18] ZN reaction curve, +8.35 [+5.19, +10.72] Cohen-Coon (integrating limit), +1.04 [+0.34, +2.08] SIMC tight, +5.98 [+5.31, +6.41] SIMC spec. By the rule fixed beforehand, the analytic stage costs less than each published rule on this benchmark.

**Descriptive:** the analytic stage meets the spec (stable, overshoot <= 5 %, settling <= 1 s, error <= 0.5 deg) in 93 % [90, 95] of the 300 cases with datasheet information (95 % with the exact plant); the best published rule (Tyreus-Luyben) in 47 % [41, 52]; ZN closed-loop 11 %; SIMC tight 4 % (linearly unstable in 93 % of cases with the 10 ms derivative filter). The spec was met by some candidate of the reference search in every case where any rule met it, and the analytic stage's median cost is 1.47 times the best of the 150-candidate reference search, so it is not optimal either. Using the datasheet-derived plant instead of the exact one cost about two points of spec-meeting share.

**Reading, as stated before the run:** this shows that spec-blind rules do not meet this spec, not that they are poor rules; the analytic stage is designed around this spec and cost. No claim about proprietary tools, real motors or gravity loads (the reaction-curve rules need an integrating plant). The reference search finding about half the cost of the analytic stage in some cases is what the universal tuner (phase 9) is meant to address, fitted on separate training motors.

## Pre-specification of experiment U1: the universal tuner (written and committed before zoo motors 3000-3099 were run)

- **What it is:** `tuning/universal.py`, a closed-form law with five fitted numbers: pole placement (`tuning.analytic.design`) at the fastest bandwidth that keeps the requested phase and gain margins, with integral action only for loads that declare a constant disturbance (gravity or Coulomb friction). "Universal" means one parameter set serves every motor and load the plant model can describe. It is not a claim about real hardware, and not a claim of optimality (a reference search can still find cheaper gains).
- **Fit (development; TRAINING motors only, zoo seeds 1000-1023, 4 load families, datasheet information, judged on the true twin, objective mean(cost + 5 x violation), Nelder-Mead):**
  1. First fit, floors of 20 degrees / 2 dB: every parameter ended on a bound (fastest settling target, highest damping, lowest margins). It lowered the training objective by 23 % at almost no margin against model error; **discarded for robustness reasons, before any held-out motor was run.** The floors became 35 degrees / 4 dB (a judgement, not tuned).
  2. Second fit: the gravity-loaded family scored the failure cap in every case because a fixed integral ratio cannot serve both free and loaded joints (with a ratio large enough for gravity the free-inertia loads got overshoot). **Structural fix, not a re-tune:** integral action only when the load declares a constant disturbance.
  3. Third fit (the one used): settle_frac 0.05 (bound), zeta 1.12, minimum phase margin 46.1 degrees, minimum gain margin 10.0 dB, ki_ratio 0.065. Training objective 3.48; the analytic stage scores 18.9 on the same training cases (60 on every gravity case).
  The fitted file `tuning/universal_params.json` is committed with this pre-specification.
- **Comparators:** the analytic stage (`pole_placement_design`, no integral action) and **Tyreus-Luyben**, the published rule with the lowest median datasheet-information cost on the training motors (`python -m tuning.universal_eval --choose-published --first-seed 1000 --n 24`: Tyreus-Luyben 6.70, SIMC tight 7.14, ZN some overshoot 7.32, ... Ziegler-Nichols reaction curve 17.1).
- **Test cases:** zoo seeds 3000-3099 (reserved; never used), load families ratio 0, 1, 4 and a gravity arm at feasibility margin 2 (payload whose holding torque is half the torque the motor can deliver, 0.1 m arm, target 90 degrees), 400 cases per information setting. Gains from the datasheet-derived plant are judged on the TRUE nonlinear twin. Run once.
- **Primary (datasheet information, paired per case, Holm over 3):** comparator cost minus universal cost (positive = the comparator costs more), median with 95 % bootstrap interval and Wilcoxon p, for (a) free-inertia loads vs the analytic stage, (b) free-inertia loads vs Tyreus-Luyben, (c) the gravity arm vs Tyreus-Luyben. The analytic stage is not compared on the gravity arm: it has no integral action and fails it by construction. "The universal tuner costs less than X" only if the interval is above zero.
- **Guards, reported next to the primary whatever it shows:** share of cases meeting the spec (stable, overshoot <= 5 %, settling <= 1 s, error <= 0.5 degree; Wilson intervals); the 90th-percentile cost; and the robust share (cases still meeting the spec when rotor inertia is x 0.67 / 1.5 and the motor constant x 0.8 / 1.25, with the controller using the nominal datasheet plant). If the universal tuner's robust share on free-inertia loads is more than 10 percentage points below the analytic stage's, the gain is reported as bought with robustness.
- **Stated caveats:** the law was fitted on motors from the same synthetic generator it is tested on, so the test measures generalisation across motors and loads inside the zoo, not to real drives; five parameters on 96 training cases; the reference search is not an oracle; no backlash, nonlinear friction or noise beyond encoder quantisation; no proprietary tools.
- **No re-fit and no re-run** after 3000-3099; unflattering results are reported as such.

### Result of U1 (zoo seeds 3000-3099, 400 cases, run once at commit 00aa59b; `results/universal_u1/`)

**Primary (datasheet information, paired, Holm over 3), comparator cost minus universal cost:**
- free-inertia loads vs the analytic stage: **+1.68 [+1.52, +1.87]**, comparator costs more in 92 % of 300 cases, Holm p 2e-31. Established by the rule.
- free-inertia loads vs Tyreus-Luyben: **+4.50 [+3.20, +6.41]**, 92 % of 300 cases, Holm p 3e-47. Established.
- **gravity arm vs Tyreus-Luyben: +0.13 [-0.06, +1.31]**, comparator costs more in only 54 % of 100 cases (mean +1.33, Wilcoxon p 4e-4). **By the pre-specified rule (interval above zero) the cost advantage is NOT established** on the gravity arm; the paired differences are skewed (a few large wins) around a median near zero.

**Guards:**
- Meeting the spec (datasheet information): universal 93 % [90, 95] over all 400 cases; analytic stage 70 % (0 % on the gravity arm by construction, 93 % on the free-inertia loads); Tyreus-Luyben 47 %. On the gravity arm: universal 93 % [86, 97], Tyreus-Luyben 61 % [51, 70].
- **Weak point:** on the heaviest free-inertia loads (ratio 4) the analytic stage meets the spec slightly more often (93 % [86, 97]) than the universal tuner (88 % [80, 93]); the intervals overlap, the 90th-percentile cost of the universal tuner is higher there (11.6 against 9.1). The faster law gives up some reliability on heavy loads.
- Robustness: robust share (inertia x 0.67 / 1.5 and motor constant x 0.8 / 1.25) 89 / 96 / 87 % for the universal tuner on ratio 0 / 1 / 4 against 82 / 82 / 82 % for the analytic stage and 56 / 44 / 27 % for Tyreus-Luyben. The pre-specified guard (not more than 10 points below the analytic stage) holds: the universal tuner is not faster by being more fragile in this perturbation set. The perturbation set is small (4 combinations of two parameters).
- With the exact plant instead of the datasheet-derived one the universal tuner meets the spec in 96 % of cases.

**Reading:** inside this synthetic zoo, one defined five-parameter law, fitted on 24 motors, beats the earlier analytic stage and the best published rule on free-inertia loads in cost and in meeting the spec, and is the only one of the three that handles the gravity arm well; its cost advantage over Tyreus-Luyben on the gravity arm is not established by the interval rule, though its spec-meeting share is higher. It is not optimal, its heavy-load reliability is a little below the analytic stage's, and the zoo generator is the same one it was fitted on. Nothing here is validated on a real motor.

## Pre-specification of experiment B2: bench-test identification and relay autotuning (written and committed before zoo motors 4000-4099 were run)

- **Question:** (a) does replacing the datasheet plant by a fit to a 1-4 s simulated pulse test improve the universal tuner; (b) how do the universal tuner and the published rules fed by a relay-feedback test (what a commercial autotune button does: Astrom-Hagglund relay -> Ku, Tu -> Ziegler-Nichols / Tyreus-Luyben) compare, with measurement noise?
- **Code:** `tuning/identify.py` (pulse-train output-error fit of the plant coefficients b and a, starting from the datasheet plant, pulse length and amplitude sized from it with a 0.5 rad travel limit; relay with 2-LSB hysteresis, amplitude stepped 0.3/0.6/1.0 V_max until the swing exceeds 6 LSB, first third discarded, at least 6 cycles, a test that fails counts as a failure), `tuning/identification_eval.py`, `tests/test_identification.py`. `tuning/published.py` gained `ULTIMATE_RULES` (the four ultimate-gain rules as functions of (Ku, Tu); the plant-based versions are unchanged). `tuning.benchmark.run_case` gained `extra_plants` and `fixed_gains` (no change when they are absent).
- **What the simulated tests contain:** exact zero-order-hold sampling at the control period, one sample of command latency, voltage saturation, additive Gaussian noise of 0.5 count rms (main run) before encoder quantisation. They run on the TRUE linear plant and contain no friction, backlash or electrical pole (the zoo's true plants have none). **Therefore identification here is an upper bound: with a matched model it recovers b and a to within a fraction of a percent on the development motors (1000-1007), so `identified` is practically the exact plant.** The relay test is the part with real measurement error (describing-function approximation, hysteresis, quantisation).
- **Development (training/development motors 1000-1023 only):** the relay comparator is chosen as the relay rule with the lowest median cost on 96 training cases: **tyreus_luyben** (6.49; zn_some_overshoot 8.23; zn_closed_loop 9.29; zn_no_overshoot 12.54; no relay failures). A 4-motor pipeline check on 1000-1003 (not reported as a result) showed the universal tuner's cost with the datasheet plant LOWER than with the exact plant (median 3.09 vs 3.61): the law was fitted with datasheet information, so its five numbers partly absorb datasheet error.
- **Test cases:** zoo seeds 4000-4099 (reserved; never used), load families ratio 0, 1, 4 and the gravity arm at feasibility margin 2 (400 cases), gains judged on the true nonlinear twin, universal parameters as committed for U1 (no refit).
- **Primary (paired per case, cost of the first minus cost of the second, median with 95 % bootstrap interval, Wilcoxon, Holm over 3, two-sided):** (1) universal with the datasheet plant minus universal with the identified plant, all loads (a positive difference would mean that identification helps; given the development observation above I expect a difference near zero or negative and will report it whichever way it falls); (2) relay-based Tyreus-Luyben minus universal(datasheet), free-inertia loads; (3) the same on the gravity arm.
- **Guards, reported next to the primary:** share of cases meeting the spec (stable, overshoot <= 5 %, settling <= 1 s, error <= 0.5 degree; Wilson intervals) for every method and information setting, relay failures counted as failures; 90th-percentile cost; accuracy of the tests (median and 90th percentile of |ln(estimate/truth)| for b, a, Ku, Tu, with the datasheet plant's own error alongside); share of relay tests that oscillate.
- **Sensitivity (descriptive, declared now):** the same 400 cases with 2.0 counts rms noise. Not part of the primary; reported as a table next to it.
- **Stated caveats, before seeing results:** the tests are idealised (above), so nothing here supports a claim about identification on hardware; the zoo has no friction, so relay autotuning's well-known difficulty with friction limit cycles is absent; the universal law was fitted on the same synthetic generator; published rules are spec-blind (see B1); proprietary autotuners are not reproduced and nothing is claimed about them.
- **Run once** on 4000-4099 (and the declared sensitivity run); no re-tuning of the tests or the tuner afterwards; unflattering results are reported as such.

### Result of B2 (zoo seeds 4000-4099, 400 cases, noise 0.5 count rms, run once at commit 9f342c9; `results/identification_b2/`)

**Primary (as pre-specified, paired, Holm over 3, first named minus second):**
- universal(datasheet) minus universal(identified), all loads: **-0.009 [-0.014, -0.002]**, the datasheet plant costs more in 44 % of 400 cases, Holm p 0.17. **No practical difference:** identifying the plant did not improve the universal tuner. (Identified b and a equal the true values to within rounding in this idealised test, so `identified` and `true` rows are identical; the datasheet plant is off by a median factor of 1.19-1.20 in b and a, 90th percentile about 2x, and the law, fitted with datasheet information, is insensitive to that.)
- relay Tyreus-Luyben minus universal(datasheet), free-inertia loads: **+2.89 [+2.14, +3.96]**, the relay rule costs more in 97 % of 300 cases, Holm p 1e-46.
- relay Tyreus-Luyben minus universal(datasheet), gravity arm: **+0.09 [-0.06, +0.93]**, costs more in 52 % of 100 cases, mean +1.47, Holm p 2.5e-4 (Wilcoxon). The median interval includes zero, so as in U1 the cost advantage on the gravity arm is **not established by the interval**, although the paired distribution is shifted (mean and Wilcoxon).

**Guards:** meeting the spec over all 400 cases: universal 96 % [93, 97] (datasheet), 97 % [95, 98] (identified); analytic stage 71 / 72 %; Tyreus-Luyben from the plant 47 / 48 %; relay-fed rules 25 % (ZN classic), 41 % (ZN some overshoot), 27 % (ZN no overshoot), **55 % [50, 59] (Tyreus-Luyben, the best)**. On the gravity arm relay Tyreus-Luyben meets the spec in 73 % [64, 81] against 95 % [89, 98] for the universal tuner. Relay tests oscillated in 100 % of cases; the relay estimates are off by a median factor of about 1.18 in Ku and 1.10 in Tu (90th percentile 3.3x and 1.8x). Median pulse test 1.5 s.

**Reading:** inside this simulation, (a) a short bench test adds nothing once the law is fed a datasheet plant that is within a factor of two, because the five fitted numbers absorb that error (the same reason the exact plant costs no less); this does not say a bench test is useless on hardware, where the datasheet can be far worse and where friction, not modelled here, matters; (b) the relay-feedback route, the closest re-implementation of an autotune button, costs more than the universal law with a datasheet and meets the spec in about half the cases at best; it is spec-blind like the other published rules, so this is again not a statement about commercial products. Caveats as pre-specified: tests are idealised upper bounds, no friction, same generator for fit and test.

**Declared sensitivity (2.0 count rms noise, same 400 cases, `results/identification_b2_noise2/`, descriptive):** the picture does not change. Universal(datasheet) minus universal(identified) -0.009 [-0.014, -0.003] (Holm p 0.08); relay Tyreus-Luyben minus universal +3.16 [+2.26, +4.32] on free-inertia loads and +0.23 [-0.05, +1.18] on the gravity arm. Relay Tyreus-Luyben meets the spec in 52 % [47, 57] of cases (55 % at 0.5 counts); relay Ku error median factor 1.23 (90th percentile 3.4x), Tu 1.11. The pulse-test fit stays within 0.1 % of the true coefficients.

## Pre-specification of experiment B3: stress test against non-idealities the design never saw (written and committed before zoo motors 5000-5099 were run)

- **Question:** U1 and B2 judged gains in a simulator without friction, backlash or extra latency. Do the rankings survive when the true joint has them and the gain computation does not know?
- **Method:** gains from the datasheet-derived linear plant exactly as in U1 (universal parameters unchanged, no refit), judged in the full Python twin (`models.digital_twin`) of the true motor. Conditions: ideal; Coulomb friction 5 % of the true output stall torque (smooth-sign model, no true stiction); backlash 1.0 degree (encoder on the joint side); 2 extra samples of command delay plus 1 count rms encoder noise; all together. These sizes are assumptions chosen as plausible for a small gearmotor, not measurements.
- **Methods:** `universal`; `universal_declared` (the same law with the load definition stating the friction, which switches integral action on for free-inertia loads; this tests that designed feature); the analytic stage `pole_placement_design`; `tyreus_luyben` from the datasheet plant.
- **Spec per case:** overshoot <= 5 %, last exit from the 2 % band <= 1 s, mean absolute error over the last 10 % of the 2 s run <= 0.5 degree. Code: `tuning/stress.py`, `tests/test_stress.py`.
- **Development (motors 1000-1002, pipeline check only; no parameter or size was changed afterwards):** the ideal twin agrees with the batch simulator; the analytic stage often failed to settle with friction (low proportional gain); declaring friction did not help in this tiny sample (the added integral action produced overshoot).
- **Test cases:** zoo seeds 5000-5099 (never used) x load families ratio 0, 1, 4 and the gravity arm (400 cases).
- **Primary (share of cases meeting the spec, paired, exact McNemar, Holm over 3; 95 % interval by bootstrap over motors):** (1) universal minus Tyreus-Luyben, all loads, all non-idealities; (2) universal minus analytic stage, free-inertia loads, all non-idealities; (3) universal_declared minus universal, free-inertia loads, friction only (two-sided; from the development sample I expect zero or negative).
- **Descriptive:** the same table per condition and load group, including the share of runs that never settle.
- **Stated caveats:** non-ideality sizes are assumed; smooth friction without true stiction; the full twin is still a simulation; the universal law was fitted on the same generator; published rules are spec-blind.
- **Run once** on 5000-5099; no re-tuning afterwards; unflattering results are reported as such.

### Result of B3 (zoo seeds 5000-5099, 400 cases, run once at commit 8f492cc; `results/stress_b3/`)

**Primary (as pre-specified; share of cases meeting the spec, paired, Holm over 3):**
- universal minus Tyreus-Luyben, all loads, all non-idealities: **+68.0 points [+61.8, +73.5]** (273 cases only universal, 1 only Tyreus-Luyben), Holm p 5e-80.
- universal minus analytic stage, free-inertia loads, all non-idealities: **+81.7 points [+75.7, +87.3]** (245 / 0), Holm p 7e-74.
- universal_declared minus universal, free-inertia loads, friction only: **-16.7 points [-22.7, -11.0]** (6 / 56), Holm p 3e-11. **Telling the law about friction makes it worse.** The integral action it switches on adds overshoot (median 3.1 % against 0.0 %) and slows settling; the same loss shows in the ideal condition (68 % vs 95 %).

**Per condition (all 400 cases, universal / Tyreus-Luyben / analytic stage):** ideal 95 / 52 / 70 %; friction 85 / 55 / 0 %; backlash 94 / 33 / 70 %; latency and noise 94 / 43 / 70 %; all together **83 / 15 / 0 %** (universal Wilson [79, 87]). The analytic stage's low proportional gain cannot overcome friction (it fails to settle in 78 % of cases with friction).

**Reading:** under the assumed non-ideality sizes the universal law keeps most of its spec-meeting share (95 % to 83 %) without knowing about them, mostly lost to friction; the published rule and the analytic stage lose far more. The declared-friction branch of the law is a design flaw at this friction level: it was part of the law as specified before U1, was never tested there (zoo loads declare no friction) and is not changed here; any change needs a new pre-specified test on fresh motors. `tuning.auto_tune` now warns when a load file declares Coulomb friction without gravity. Caveats as pre-specified: sizes assumed, smooth friction without stiction, simulation only, same generator for fit and test.

## Pre-specification of experiment B4: no integral action for declared friction? (written and committed before zoo motors 6000-6099 were run)

- **Background:** B3 showed the law's friction branch (integral action whenever Coulomb friction is declared) meets the spec less often at 5 % friction.
- **Development (training motors 1000-1023, friction 0/2/5/10/20 % of stall torque):** a candidate replacement, integral action only when the predicted friction error exceeds the accuracy limit (`universal.universal_gains_v2`, no new fitted number), beat the old branch (+8.0 points) but was WORSE than never adding integral action for friction (-9.7 points). **The candidate is rejected on development data and not tested further.** The remaining question is whether simply dropping the branch holds at friction sizes B3 did not cover.
- **Test:** zoo seeds 6000-6099 (never used), free-inertia loads (ratio 0, 1, 4), friction 0/2/5/10/20 % of stall torque, gains from the datasheet plant, full twin. Code: `tuning/friction_rule.py`, `tests/test_friction_rule.py`.
- **Primary (one test):** share meeting the spec, never-integral minus always-integral, pooled over friction 2, 10 and 20 % (5 % was tested in B3), motors as the unit, bootstrap 95 % interval, sign-flip p.
- **Decision rule, fixed now:** if the interval is above zero, the friction branch is removed from `universal_gains` (integral action for gravity loads only); otherwise the law stays as it is. Past experiments declare no friction, so their numbers cannot change either way.
- **Descriptive:** per friction level, all three variants (the rejected candidate included).
- **Caveats:** smooth friction without stiction; friction sizes assumed; simulation only.
- **Run once.**

### Result of B4 (zoo seeds 6000-6099, run once at commit c55378c; `results/friction_b4/`)

**Primary:** never-integral minus always-integral for declared friction, share meeting the spec pooled over friction 2/10/20 %: **+15.7 points [+11.8, +19.8]**, sign-flip p 5e-5 (100 motors, 900 case-levels). The interval is above zero, so by the rule fixed beforehand **the friction branch is removed**: `universal_gains` adds integral action for gravity loads only. No earlier result changes (no zoo load declared friction; B3 and B4 request the old branch explicitly).

**Descriptive, never-integral / always / rejected candidate:** 0 %: 94 / 94 / 94; 2 %: 93 / 66 / 84; 5 %: 84 / 65 / 72; 10 %: 66 / 54 / 59; 20 %: 55 / 47 / 47. **Weak point that remains:** without any friction compensation the share meeting the spec falls from 94 % to 55 % as friction grows to 20 % of stall torque; integral action of the size the law uses does not fix this. A friction compensation term (feedforward) would be the next candidate and is not implemented or tested here. Smooth friction without stiction, simulation only.

## Pre-specification of experiment B5: opt-in friction compensation (written and committed before zoo motors 7000-7099 were run)

- **Background:** after B4 the share of cases meeting the spec still falls with friction (94 % to 55 % at 20 % of stall torque) because the joint stops short of the target.
- **Candidate:** `controllers.feedforward.FrictionCompensation`: `V * clip(error / accuracy_limit, -1, 1)` added to the PID output, with V = HALF the voltage equivalent of the declared Coulomb friction. Gains unchanged. Off unless friction is declared.
- **Development (training motors 1000-1023; smooth friction):** full-strength compensation raised the share meeting the spec at 20 % friction from 49 % to 99 % with friction alone, but with delay, noise and backlash an OVER-declared friction was harmful (true 0 %, declared 20 %: 97 % to 19 %). Compensating half the declared value kept 97-99 % for 2x over-declaration; declaring 5 % when there is none cost 97 % to 88 %. The fraction one half and the linear zone equal to the accuracy limit were chosen on these data (widths of 0.5, 1 and 2 times the limit behaved alike at the first check); nothing is tuned after this point.
- **Test:** zoo seeds 7000-7099 (never used), free-inertia loads, true friction 5/10/20 % x declared/true 0.5/1/2, plus a guard case (no friction, 5 % declared); full twin with 1 degree backlash, 2 samples delay, 1 count rms noise; universal gains from the datasheet plant. Code: `tuning/friction_comp.py`, `tests/test_friction_comp.py`.
- **Primary (one test):** compensated minus uncompensated share meeting the spec, pooled over the nine friction/estimate cases, motors as the unit, bootstrap 95 % interval, sign-flip p.
- **Decision rule:** if the interval is above zero the compensation is offered by `auto_tune` (as a number with its conditions) when a load declares friction; it stays opt-in and the guard result is stated next to it. Otherwise nothing changes.
- **Caveats, before results:** smooth friction model without true stiction or Stribeck effect, which makes compensation easier than on hardware; assumed non-ideality sizes; gravity loads not tested; simulation only.
- **Run once.**

### Result of B5 (zoo seeds 7000-7099, run once at commit d0e7d65; `results/friction_comp_b5/`)

**Primary:** compensated minus uncompensated share meeting the spec over true friction 5/10/20 % x declared/true 0.5/1/2: **+14.2 points [+10.6, +18.1]**, sign-flip p 5e-5 (100 motors, 2700 case-level pairs). The interval is above zero: by the rule the compensation is offered by `auto_tune` for free-inertia loads that declare friction, opt-in.

**Per case (descriptive, none -> compensated):** 5 % friction 86 % -> 92-94 %; 10 % 76 % -> 83 % (half-declared) / 92 % / 95 % (double-declared); 20 % 62 % -> 74 % / 83 % / 95 %. Because only half the declared value is applied, over-declaring by 2x did no harm in these cases and gave the largest gain; under-declaring gives less. **Costs:** guard case (no friction, 5 % declared) 93 % -> 90 %; command activity rises in every case (90th-percentile mean voltage step 0.050 to 0.055-0.10 of V_max).

**Reading:** inside this simulation a simple, parameter-light term recovers much of what friction takes away. The smooth friction model has no true stiction or Stribeck effect, so the gain on hardware is likely smaller and a limit cycle is possible; gravity loads were not tested; the exported controller does not include the term.

## Correction to the B3 pre-specification: motor 5001 had been used before (2026-12-08)

The B3 pre-specification calls zoo motors 5000-5099 "never used". That is wrong for one of them: motor 5001 supplied the synthetic datasheet of the `auto_tune` demo (`results/auto_tune_demo/`) and of `tests/test_auto_tune.py`, both written before B3. No parameter, rule or threshold was changed from what that motor showed. Recomputing the three B3 primary comparisons without motor 5001 (post hoc) gives +67.9 pp [+61.4, +73.7], +81.5 pp [+75.4, +86.9] and -16.8 pp [-23.2, -11.1], against the reported +68.0, +81.7 and -16.7 pp. The B3 conclusions are unchanged.

## CORRECTION (2026-12-08): the friction results of B3, B4 and B5 are not valid

B3, B4 and B5 modelled joint Coulomb friction with the twin's smooth term `tau_c tanh(omega / 0.01)`, evaluated once per control step. It is zero at zero speed, so it cannot hold a joint at rest; the joint creeps onto the target. For a PD loop the steady-state error under Coulomb friction is `tau_c / (Kp x output torque per volt)`. On 24 training cases at 10 % friction: textbook 1.715 deg, a stick-slip model 1.714 deg, the smooth model 0.109 deg. Sharpening the smooth term does not fix it.

Affected: every number involving friction in B3 (the `friction` and `all` conditions, and the "declaring friction hurts" comparison), the whole of B4 and therefore the removal of the law's friction branch, the whole of B5, and the friction text printed by `tuning.auto_tune`. Not affected: B1, U1, B2 and the RL studies (no joint friction), and B3's `ideal`, `backlash` and `latency` conditions. These results are WITHDRAWN until re-measured (B6).

## Pre-specification of B6: friction with a stick-slip model (recorded BEFORE zoo motors 8000-8099 were run)

- **Seen before this was written:** training motors 1000-1007 only. There, under stick-slip friction, integral action and full-strength compensation met the spec more often than doing nothing and than half-strength compensation.
- **Model:** `tuning.stiction.StictionMotor`; breakaway = 1.5 x sliding friction (assumed). Sensitivity run of part 1 with 1.0.
- **Test motors:** zoo seeds 8000-8099, not used before. Run once.
- **Part 1:** free-inertia loads (ratio 0, 1, 4) with 1 deg backlash, 2 extra samples of delay, 1 count noise. Methods: `none` (universal law), `integral` (the removed friction branch), `comp_half`, `comp_full`. Sliding friction 5, 10, 20 % of stall torque x declared/true 0.5, 1, 2.
- **Primary (Holm over 3):** share meeting the spec, `comp_half - none`, `integral - none`, `comp_full - comp_half`; motors are the unit (bootstrap interval, sign-flip p).
- **Secondary:** the same shares when 5, 10 or 20 % friction is declared and none is present.
- **Part 2 (descriptive):** B3's `friction` and `all` conditions at 5 %, four load families, B3's four methods.
- **Rules fixed now** (`tuning.stiction.decide`): the friction branch of the universal law is restored if the 95 % interval of `integral - none` is entirely above 0. Compensation stays on offer if `comp_half - none` or `comp_full - none` is entirely above 0. Its strength becomes full only if `comp_full - comp_half` is entirely above 0 AND full strength with 5 % falsely declared loses at most 10 points against `none`; otherwise half.


## Outcome of B6 (run once on zoo motors 8000-8099, 2026-12-08)

| primary comparison (free-inertia loads, friction there) | difference in share meeting the spec [95 % CI] | Holm p |
|---|---|---|
| comp_half - none | +27.6 pp [+24.8, +30.4] | 0.00015 |
| integral - none | +19.0 pp [+12.7, +25.4] | 0.00015 |
| comp_full - comp_half | +13.8 pp [+11.9, +15.8] | 0.00015 |

Pooled shares: none 38 %, integral 57 %, comp_half 66 %, comp_full 80 %. Friction declared but absent (5 % declared): integral -29.3 pp, comp_half -7.7 pp, comp_full -21.0 pp; larger false declarations cost compensation more (comp_half -38.0 pp at 20 %). The sensitivity run with breakaway = sliding friction gives the same picture (+28.4, +20.6, +13.4 pp).

**Rules applied as fixed:** the friction branch of the universal law is restored (the default is again `integral_on_friction=True`); compensation stays on offer at half strength (full strength exceeds the 10-point limit on a false 5 % declaration).

**B3 again (descriptive, 5 % stick-slip friction):** with all non-idealities the universal law as it was in B3 (no integral action for friction) meets the spec in 64 % of cases (reported before: 83 %), with the restored branch 72 %, Tyreus-Luyben 15 %, the analytic stage 0 %. Post hoc, universal (restored) minus Tyreus-Luyben: +57.5 pp [+50.2, +64.5]. B3's third primary comparison ("declaring friction hurts") is reversed: friction only, free-inertia, 47 % without integral action against 66 % with it.

**Post hoc:** comp_half minus integral +8.6 pp [+3.0, +14.1]. Not pre-specified, and no rule follows from it.

**What this does not settle:** the stick-slip model is itself idealised (no velocity or position dependence, assumed breakaway ratio); compensation on gravity loads and in combination with integral action is untested; integral action leaves 9-24 % of cases still moving at the end of the run.

## Pre-specification of B7: conditional integral action for declared friction (recorded BEFORE zoo motors 9000-9099 were run, 2026-12-08)

- **Question:** B6 restored integral action for ANY declared friction, which costs 29 points when the friction is not there. Should it be switched on only when the PD loop's predicted error `tau_c / (Kp x torque per volt)` exceeds the accuracy limit?
- **Candidate:** `universal.universal_gains_v2`, written for B4 and unchanged; no fitted or chosen number. It was rejected then on the friction model that B6 showed to be wrong. Under stick-slip friction it has only been run in a one-motor code test (training motor 1000).
- **Test motors:** zoo seeds 9000-9099, not used before. Run once. Free-inertia loads, stick-slip (breakaway 1.5), backlash, delay, noise.
- **Cases:** sliding friction 2, 5, 10, 20 % x declared/true 0.5, 1, 2; and 2, 5, 10, 20 % declared with no friction.
- **Primary (Holm over 2):** conditional minus always, share meeting the spec, (1) friction present, (2) friction declared but absent; motors are the unit.
- **Rule fixed now:** adopt the conditional branch only if the 95 % interval of (1) lies above -5 points AND that of (2) lies above 0. Otherwise the law stays as B6 left it.

## Outcome of B7 (run once on zoo motors 9000-9099, 2026-12-08)

Conditional minus always, share meeting the spec: friction present -0.2 pp [-1.9, +1.6]; friction declared but absent +3.5 pp [+2.1, +5.1] (Holm p 0.0001). **Rule applied as fixed:** the conditional branch is adopted (`tuning.auto_tune` now uses `universal_gains_v2`).

The pooled figures hide a trade-off (descriptive): under-declared by half, the conditional rule does worse than always (10 % friction 54 % against 65 %, 20 % friction 41 % against 56 %), because the predicted error then stays below the limit more often than it should; at 2 % friction and in the absent cases with a small declaration it does better (for example 85 % against 74 %, and 83 % against 71 %). The tool therefore tells the user to declare the upper estimate. Doing nothing at all (`none`) is still best when there is no friction (92 %).

## Model check: gear play and encoder placement (2026-12-08; development diagnostic, training motors 1000-1023, not pre-specified)

Checked because the friction error (B6) showed that a model feature had never been compared with theory. `tuning/backlash_check.py` adds a two-mass model with a gap, itself tested against momentum conservation, free coasting and the rigid twin.

- **Kinematic play understates hunting.** Universal law, 1 deg play, output encoder: 0 % of cases still moving at the end (swing above the accuracy limit) with the twin's model, 67 % with two masses; insensitive to the assumed contact stiffness and damping. The share meeting the spec changes little (100 % to 96 %), because the spec (2 % settling band, mean error) does not see a rattle of about the size of the play.
- **Affected:** the "never settles" / "still moving" figures and any statement about limit cycles in B3 and B5-B7, which had 1 deg of kinematic play. Their spec shares are not shown to be wrong: on these 48 training cases the two models differ by a few points for the universal law, and Tyreus-Luyben fails under both. Not checked: gravity loads, play together with friction.
- **Encoder placement is an open question.** The project assumes an output-shaft encoder; the datasheet points to the motor shaft. With a motor-side encoder the final joint error is half the play (hand calculation; 0.495 deg for 1 deg in the twin's model), and no gain removes it. Nothing in the code's default was changed. To be settled on the physical motor (test T0 in `docs/validation_plan.md`).

## Pre-specification of B8: an impulsive "knocker" that needs no friction estimate (recorded BEFORE zoo motors 10000-10099 were run, 2026-12-09)

- **Question:** B6/B7 left friction remedies that depend on a declared estimate (integral action costs 29 points when the declared friction is absent; half compensation 8; the best remedy still leaves 9-24 % of cases moving). Does an impulsive controller (Hagglund-style: a short voltage pulse when the joint is stuck away from the target), told nothing about friction, do better?
- **Candidate:** `controllers/knocker.py::Knocker.standard`. Stuck = measured angle moved less than 0.25 x accuracy over 75 ms while the error exceeds 0.5 x accuracy; pulse 10 ms in the direction of the error, doubling after each pulse that fails to move the joint, halving when the joint has crossed the target, starting at 2 % and capped at 40 % of the voltage limit. It is added to the universal law's PD gains.
- **Development (not held-out):** two rounds of settings on training motors 1000-1011 (11 variants of wait time, growth, start and cap; the first version, wait 30 ms and tolerance 0.1 x accuracy, caused hunting without friction); settings frozen as above; one check on training motors 1012-1023 (not tuned on) gave, at friction 0/5/10/20 %: meets the spec 97/92/78/81 % for the knocker against 100/56/33/11 % for PD alone and 58/64/42/39 % for integral action. Descriptive; these motors were development data.
- **Test motors:** zoo seeds 10000-10099, not used before. Run once. Free-inertia loads, stick-slip (breakaway 1.5), backlash, delay, noise. True sliding friction 2, 5, 10, 20 % and none.
- **Primary (Holm over 3), share meeting the spec, motors as the unit:** (1) knock - none, friction present; (2) knock - v2_true (the adopted law told the true friction, i.e. a user who had measured it), friction present; (3) knock - none, no friction.
- **Guard:** rise in the share still moving at the end (swing above the accuracy limit) with no friction. Development data suggested about 10 points.
- **Rule fixed now:** recommend the knocker for UNKNOWN friction only if (1) has its lower bound above 0, (3) above -5 points, and the hunting rise is at most 15 points (point estimate). Whether it beats exactly-known friction (2) is reported but decides nothing. Not a claim about hardware: the pulse needs a real driver, encoder resolution and motor to be checked.

## Outcome of B8 (run once on zoo motors 10000-10099, 2026-12-09)

Share meeting the spec, motors as the unit: knock - none, friction present **+37.3 pp [+32.9, +41.7]**; knock - v2_true (the adopted law told the true friction) **+20.8 pp [+15.5, +26.4]**; knock - none with no friction +0.3 pp [0.0, +1.0] (Holm p 0.00015, 0.00015, 1). Guard: share still moving at the end with no friction rises by **+9.3 pp [+5.0, +14.3]** (limit 15, point estimate; 14 % against 5 %). **Rule applied as fixed:** the knocker is recommended for unknown friction; `auto_tune` offers it (free-inertia loads only, opt-in, not in the exported controller).

Descriptive, by true friction (knock / PD alone / integral law told the true friction): 2 % 94/82/83 %, 5 % 90/64/72 %, 10 % 83/36/56 %, 20 % 79/14/51 %.

**Post hoc (training motors 1000-1011, 24 cases, not pre-specified):** with a two-mass model of 1 deg of gear play (`tuning/backlash_check.py`) and 10 % stick-slip friction, the knocker meets the spec in 92 % against 8 % for PD alone; with no friction the knocker rattles as much as PD (71 % still moving, both). So the gear-play model used in B8 (kinematic) did not hide a failure of the knocker in this small check.

**What this does not settle:** a real driver (minimum pulse, dead time, current limit), encoder resolution and noise, velocity-dependent friction, other breakaway ratios, gravity loads (not offered), and a motor-side encoder. Pulses of up to 40 % of the voltage limit are a mechanical-shock risk on real gears: choose the cap with the person running the rig. The comparison with declared-friction remedies is for a user who has NOT measured friction; none of this is evidence about real hardware.

## Pre-specification of B9: where does the knocker break? (recorded BEFORE zoo motors 11000-11049 were run, 2026-12-09)

- **Question:** B8's knocker (settings unchanged) under conditions B8 did not test: breakaway 1.0 and 3.0 x sliding friction (3.0 x 20 % = 60 % of stall torque, more than the 40 % voltage cap can deliver, so a failure is expected there), and 3 counts rms of encoder noise instead of 1.
- **Run:** zoo seeds 11000-11049, once; free-inertia loads; sliding friction 5, 10, 20 %; methods none, knock, v2_true. **Descriptive only: there is no adoption rule.** The output decides the wording of the `auto_tune` offer (a condition in which the knocker is below PD alone or below the adopted law is named there).

## Outcome of B9 (run once on zoo motors 11000-11049, 2026-12-09; descriptive)

Share meeting the spec (knock / PD alone / adopted law told the true friction), friction 5 / 10 / 20 %:
- base (breakaway 1.5, 1 count noise): 89/69/75, 85/47/62, 75/22/59 %.
- breakaway 1.0: 91/71/77, 85/49/65, 77/23/58 %.
- noise 3 counts: 90/75/75, 85/61/61, 76/27/54 %.
- **breakaway 3.0: 85/65/68, 85/45/55, 33/19/45 %.**

The knocker's advantage over PD and over the adopted law holds in every condition but one: breakaway 3.0 x sliding friction at 20 % of stall torque (breakaway torque 60 % of stall, above what the 40 % pulse cap delivers), where it falls below the adopted law (33 % against 45 %) but stays above PD. As expected before the run. `auto_tune` now says so. Not tested: a higher cap (it would raise the shock risk), velocity-dependent friction, hardware.

## Pre-specification of B10: the knocker on gravity-loaded arms (recorded BEFORE zoo motors 12000-12099 were run, 2026-12-09)

- **Question:** B8/B9 covered free-inertia loads only; gravity loads were left out because the law already gives them integral action. Does adding the B8 knocker (settings unchanged, nothing refitted) to the law's gains help on a horizontal arm with friction, and does it do harm without friction?
- **Test:** zoo seeds 12000-12099, not used before; run once. Two arms per motor (holding torque 1/2 and 1/4 of the deliverable torque, `benchmark.make_gravity_load`); true sliding friction 2, 5, 10, 20 % and none; stick-slip (breakaway 1.5), backlash, delay, noise. Methods: `law` (the law's gains, which carry integral action on gravity loads, no friction declared), `law_knock` (same gains plus the knocker). A smoke test on training motors 1000-1002 only checked that the code runs.
- **Primary (Holm over 2):** share meeting the spec, law_knock minus law, motors as the unit: (1) friction present, (2) no friction.
- **Guard:** rise in the share still moving at the end with no friction.
- **Rule fixed now:** offer the knocker on gravity loads (remove "not offered") only if (1) has its lower bound above 0, (2) above -5 points, and the hunting rise is at most 15 points (point estimate). Otherwise `auto_tune` keeps offering nothing on gravity loads and says what was found.

## Outcome of B10 (run once on zoo motors 12000-12099, 2026-12-09)

Law with knocker minus law, share meeting the spec, motors as the unit: friction present **+7.0 pp [+5.0, +9.1]**; no friction **-0.5 pp [-1.5, +0.0]** (Holm p 0.0001, 1). Guard: still moving at the end without friction **+7.0 pp [+3.0, +11.5]** (limit 15, point estimate). **Rule applied as fixed:** `auto_tune` offers the knocker on gravity loads too (on top of the law's gains with their integral action).

Descriptive: the gain is small on the heavier arm (holding torque 1/2 of the deliverable torque: +0 to +7 points, 80 to 87 % at 10 % friction) and larger on the lighter one (1/4: +3 to +18 points, 73 to 91 % at 10 % friction). Without friction 10-12 % of cases are still moving at the end against 3-5 %, as on free-inertia loads.

**Not covered:** other arm lengths and target angles (one horizontal arm at 90 degrees), the B9 exception (breakaway torque above the pulse cap) on a gravity load, velocity-dependent friction, hardware.

## Pre-specification of B11: a breakaway probe from a voltage ramp and the encoder (recorded BEFORE zoo motors 13000-13049 were run, 2026-12-11)

- **Question:** can the static friction of a joint, as a share of the motor's stall torque (the unit in which friction is declared to `auto_tune`), be read from an open-loop voltage ramp and the output encoder alone, with no current sensor, accurately and without much joint travel? It would give the one number the B6-B10 results depend on and that nobody has measured (the project has no friction data).
- **Candidate:** `tuning/friction_probe.py` (ramp 2 % of the voltage rating per second, onset = 0.1 deg or 3 counts on a 20-sample mean, abort at 40 %, both directions, median). Developed on training motors 1000-1011 (not held out): a first version that also read the sliding friction from the stop voltage of a ramp-down was dropped (it let the joint run away, up to 40 degrees, and the stop voltage lags with inertia); an early false onset on a coarse encoder (one count above 0.1 deg) and a ramp too slow for a 48 V motor were fixed by the 3-count rule and by scaling the slope to the voltage rating.
- **Test:** zoo seeds 13000-13049, run once; free-inertia loads (ratios 0/1/4); stick-slip friction with sliding 2/5/10/20 % of stall torque and breakaway 1.0/1.5/3.0 times sliding; 1 deg of play, 2 samples of delay, encoder noise 1 and 3 counts; both directions.
- **Criteria (all must hold, on cases whose true breakaway share lies between 5 % and 40 %):** (a) both directions break away in at least 99 %; (b) estimate / truth has median 0.95-1.15 and 90th percentile at most 1.30; (c) 95th percentile of joint travel at most 10 deg and maximum at most 30 deg; (d) no estimate at all where the true breakaway share is above 45 % (the probe must say "not found", not invent a number).
- **If a criterion fails,** the result is reported as a failure and the tool stays documented as not validated even in simulation.

## Outcome of B11 (run once on zoo motors 13000-13049, 2026-12-11): criteria NOT all met

Accuracy, detection and travel passed (on 2700 cases with true breakaway between 5 % and 40 % of stall torque: both directions broke away in 100 %; estimate / truth median 1.015, 90th percentile 1.105; travel 95th percentile 3.3 deg, maximum 9.8 deg). Estimates were high rather than low for friction below 5 % (1.3 times the truth at 2 % sliding with breakaway = sliding), as expected from the ramp's lateness. **Criterion (d) failed:** where the true breakaway is above the cap the probe must say "not found", and it returned an estimate in 3 of 300 cases (0.25 of stall torque against a truth of 0.60, an underestimate by 58 %). All three are one motor (13028; 640 counts per revolution, 0.56 deg per count) at 3 counts of noise: the 20-sample mean of that noise crossed the fixed onset threshold of 3 counts (1.7 deg) by chance during the long ramp, so the probe reported motion that was not there. An underestimate is the dangerous direction (it would tell the user the knocker is adequate).

**Post-hoc change (made after seeing this result; hence B11b below):** the onset threshold also has to exceed 6 standard errors of the 20-sample mean, with the noise measured from the 0.2 s rest at the start of each run. B11b re-runs the same criteria once on motors not used before (14000-14049).

## Pre-specification of B11b: the amended breakaway probe (recorded BEFORE zoo motors 14000-14049 were run, 2026-12-11)

Same probe plus the noise-scaled onset threshold above; same cases and the same four criteria as B11 (all must hold); zoo seeds 14000-14049, run once. If it fails again, the tool stays documented as not validated.

## Outcome of B11b (run once on zoo motors 14000-14049, 2026-12-11): all four criteria met

On 2700 cases with true breakaway between 5 % and 40 % of stall torque: both directions broke away in 100 %; estimate / truth median 1.018, 90th percentile 1.126; joint travel 95th percentile 3.0 deg, maximum 10.4 deg; no estimate in any of the 300 cases above the cap (the probe says "not found"). Descriptive: the estimate is high rather than low (conservative for declaring friction), and noticeably so only for small friction: 1.3 times the truth at 2 % sliding with breakaway equal to sliding, because the ramp and the joint's acceleration are slightly late. **This is a simulation check of the measurement method, not evidence about any real motor:** a real driver (dead band, PWM resolution), supply sag, temperature, stick of brushes and gears, viscous or position-dependent friction and real encoder faults are not modelled. `auto_tune` and `docs/validation_plan.md` now point to `docs/friction_probe.md`. The development of the probe is itself a lesson recorded here: a first version that also read the sliding friction from the stop voltage was dropped, and the first held-out run (B11) exposed a false-onset failure that development on 12 motors had not.
