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
