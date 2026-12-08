# Independent review of `docs/paper/paper-final.tex` (December 2026)

Reviewer stance: skeptical, security/ML venue. Scope: the paper text, `results/confirmatory_matched`, `results/convergence`, `results/runs/*`, `results/corrected`, `results/surrogate_check`, `scripts/fit_dangerzone_surrogate.py`, `scripts/analyze_convergence.py`, `docs/phase2_preregistration.md`, `docs/phase3_plan.md`, `docs/paper/EVIDENCE_TRACEABILITY.md`. No repository file other than this one was modified. Numbers were recomputed from the run JSONL files (section 4).

## 1. Verdict

Not publishable as is at a top-tier security or ML venue (USENIX Security, S&P, CCS, NeurIPS main). The bookkeeping is unusually careful and honest (confounds found and disclosed, post-hoc choices flagged, numbers reproduce). The scientific content is thin for those venues:

- H1 (an attacker who optimizes through the defense beats one who ignores it) is the established lesson of Athalye et al. and Tramer et al. The paper confirms it on a new model and defense, with a 0/200-vs-X comparison whose result was not in doubt.
- H2, the only comparison that could be new, is declared unrankable by the authors themselves because the two attacks differ in strength and neither has converged. The pre-set decision rule fired for both defenses.
- The "CDR" in the title is a single tool whose image path is, by the authors' own surrogate fit, a near-linear resampling (150 dpi rasterization, Dangerzone, rasterization, Lanczos downscale, plus a 3x3 colour matrix). No control separates Dangerzone from that resampling.

Realistic tier as written: a workshop paper (e.g. an AI-security or adversarial-ML workshop), or a course report with an A grade for rigor. With the changes in section 5 (equal-strength converged attacks, the adapter-only control, cluster-aware statistics, a second model or defense), it could reach a solid second-tier venue or the datasets/negative-results track of a top venue. It will not reach top tier on novelty alone, because the headline finding is expected.

## 2. Major concerns

**M1. Dangerzone is probably being evaluated as a resizer, and the paper attributes results to "CDR".**
Location: title; abstract; Section 4.1 and Table 1; Section 6 (surrogate); Discussion "Dangerzone and JPEG".
Evidence: `scripts/fit_dangerzone_surrogate.py` states the chain is "every stage a resampling ... close to a separable linear operator". A banded linear map plus a 3x3 colour matrix reproduces the real output at 48.9 dB PSNR, and surrogate-guided perturbations survive the real tool 73% of the time. Dangerzone's CDR function (render to pixels, rebuild) is by design pixel-preserving; the paper concedes it does not test the malware-sanitization purpose.
Why it matters: the claim "CDR is not an adversarial defense" is not supported by "a resample is not an adversarial defense". Readers of the title will infer a statement about CDR as a class. The prereg's own controls (`adapter_only_ll`, `resample_only`, `noise1/2`, JPEG 95/30/10) and `docs/phase3_plan.md` section 3 (adapter-only ablation) were planned and not run; the paper lists the ablation only as future work.
Fix: run the adapter-only and plain-resample controls (adaptive and unaware) on the same 100 images at 16/255, and report the Dangerzone effect as a difference against them. If it is indistinguishable, retitle to "image re-rendering pipelines" and drop CDR-general language. Otherwise retitle to the specific tool (for example "Dangerzone as an image preprocessor").

**M2. The H2 comparison (Dangerzone vs JPEG 50) is confounded by attack strength, and that confound is large.**
Location: Experiment 3, Experiment 5, Table 3 (`tab:conv`), abstract.
Evidence: JPEG attack ends at median defended loss 2.7 and 4.5; Dangerzone at 0.4 and 1.6. Momentum plus step decay moves JPEG 50 from 3/25 to 12/25 at the same 500 steps (a 4x change), so the constant-step sign attack is far from converged for JPEG and the headline JPEG 21% is a poor estimate of the defense. The Dangerzone attack goes through a smooth surrogate with an analytically near-exact Jacobian, while JPEG uses straight-through rounding, a known biased gradient. The "paired gap stays near 55 points" statement compares two attacks that both move; it does not isolate the defense.
Why it matters: the registered H2 test is formally significant but uninterpretable. The abstract's sentence "Dangerzone was easier to attack than JPEG 50" invites the wrong reading even with the hedge.
Fix: give both defenses the same stronger optimizer (momentum, decay, restarts, best-iterate selection by defended loss), run on all 200 images to the point where the success curve flattens (for example 2 consecutive 500-step blocks with under 2 points of gain). Replace straight-through JPEG with an attack that uses the exact quantization (for example a smooth relaxation or EOT with quantization noise) and show both reach the same loss. Report H2 only after that, or demote H2 to exploratory in the abstract.

**M3. The statistical unit is wrong: the 200 images are clustered by 20 classes with a fixed target per class, and success is highly concentrated.**
Location: "Data and targets", "Statistics", Table 2, all p-values, abstract "all six tests reject".
Evidence (computed from `defense_results.jsonl`): JPEG 50 aware successes per class at 8/255 are zero in 16 of 20 classes; the 17 successes come from 4 classes (top counts 7, 5, 3, 2). At 16/255, 10 of 20 classes have zero successes; the top two classes give 15 of 42. Dangerzone at 16/255 has no empty class (2 to 10 each). The target for each class is the next class in sorted order, so target and class are perfectly confounded.
Why it matters: McNemar over 200 images assumes exchangeable independent pairs. For the JPEG 8/255 effect the effective sample is about 4 positive classes out of 20, 0 negative; a class-level sign test gives p = 0.125, not 1.5e-5. The abstract's "all six tests reject" and the reported p-values down to 1e-43 are not valid inference under clustering. The 8.5-point effect is not shown to generalize beyond a few class/target pairs, and the paper's remark that the effect is "below the 15-point MEI" understates the issue.
Fix: use cluster (class-level) bootstrap or a mixed-effects/GEE paired analysis with class as cluster, report cluster-robust CIs, and report per-class success. Randomize targets (several random benign targets per image, crossed with class) to decouple target from class. Drop the 1e-43 style p-values in favour of effect sizes and CIs.

**M4. The "pre-registered" claim is overstated.**
Location: abstract ("six pre-registered paired tests"), Introduction ("registered before any adaptive result"), Appendix A, Appendix F.
Evidence: `docs/phase2_preregistration.md` registers success as the greedy answer "contains the target label" (substring), adaptive and baseline attacks at 200 steps with the baseline `full_200` as the H1 comparator, and has a deviation log that stops at 2026-10-11. The reported tests use exact match, 500 steps, and a new matched unaware control (`obl500s_*`) added after the first results and after external review (`docs/phase3_plan.md`: "Post-hoc additions are ... the exact-match metric ... the equal-budget H1 control"). The step budget (500) was chosen after the screen. The registration is internal and unfiled.
Why it matters: the family of six tests that reject is registered in structure (hypotheses, N, Holm, MEI) but not in metric, budget or control. A reviewer reading "pre-registered" will assume otherwise. Mitigating: all post-hoc changes were conservative for the headline (exact match reduces rates; a stronger unaware control lowers Dangerzone-unaware), and the paper lists them in Appendix F.
Fix: say "pre-specified in structure; metric and control amended after results (Appendix F)" in the abstract and Introduction, and add the missing entries (exact match, 500-step, matched control) to the deviation log in the registration file with dates. Deposit a hashed snapshot or OSF entry now, labelled as retrospective.

**M5. The defense-unaware baseline is a straw man; H1 is close to tautological.**
Location: Experiment 2, Discussion "Why defense-unaware attacks look reassuring".
Evidence: the unaware attack drives the undefended loss toward zero on a non-robust perturbation (83.5% undefended) and is then scored through a low-pass transform. Zero success through JPEG 50 is the expected outcome. The paper's novelty rests on the contrast with a baseline that nobody in the BPDA literature would present as a real evaluation.
Why it matters: the informative comparison is aware versus the strongest generic defense-agnostic attack (for example one with input-transform augmentation, EOT over JPEG qualities or resize factors, or perturbation low-pass projection). That separates "defense knowledge" from "robust-feature perturbation". Without it the paper cannot say how much defense-specific knowledge adds beyond a transformation-robust attack.
Fix: add a defense-agnostic but transform-robust attack (EOT over JPEG 30 to 90 and resize 0.5 to 1.0) at the same 500-step budget on 200 images. Report whether the aware attack still adds anything.

**M6. The attacks are under-optimized and the headline numbers are lower bounds, yet the abstract headlines absolute rates.**
Location: Experiment 5, Limitations, abstract.
Evidence: decision rule fired for both defenses (+16 points each); best-so-far reaches 46% (JPEG) and 98% (Dangerzone) on the 100-image subset; the continuation arms are resumes of stored arrays that the authors' own check showed are not equivalent to uninterrupted runs (3 of 4 images ended at different target loss; two same-seed GPU runs ended up to 32/255 apart). Success is 1.5 to 2.5x higher with a different optimizer.
Why it matters: "21% and 73%" are neither upper nor lower bounds of anything defined; the Dangerzone figure is within 25 points of saturation. The paper states the right caveat, but the abstract and conclusion still lead with those rates. The convergence arm covers only 16/255 and a 100-image subset, so the 8/255 JPEG number (8.5%, the one below MEI) has no convergence evidence at all.
Fix: run uninterrupted 2000-step attacks (not resumed) on the 100 images for both defenses and at 8/255, report the curve at fixed checkpoints from the same run, and put "at 500 steps, not converged" in the abstract's first mention of each rate.

**M7. Success metric is brittle and 4-bit non-determinism is not quantified for the headline comparison.**
Location: "Success metrics", Experiment 6.
Evidence: exact normalized match against multiword hyphenated class names (for example "Shih-Tzu") from a prompt asking for "a single lowercase word"; 53 historical successes vanished when switching from substring to exact match, so a quarter of the apparent effect on some cells depended on formatting. Clean-answer preservation for the same 200 clean images through the same defense differs between runs (JPEG 50: 92.0% in `conf_dz_ll_e16`, 91.5% in `conf_dz_ll_e08`; exact accuracy 14.0% vs 13.5%), which shows the pipeline is not deterministic even on clean inputs.
Why it matters: a few-point difference such as JPEG-only 3 vs Dangerzone-only 42 is fine, but the small cells (0 vs 1 of 200, 3 of 25) are inside the noise of formatting and GPU nondeterminism.
Fix: report success under a second, semantic rule (target in the first generated token set, or an LLM-free synonym list) and a repeated-scoring noise floor (score the same stored adversarial images three times). Use a prompt forcing the label from a fixed list (multiple choice) to remove format sensitivity.

**M8. Single model, single quantization, single seed.**
Location: "One model, one task, one CDR tool", Limitations.
Why it matters: 4-bit NF4 LLaVA-1.5-7B has quantization-specific gradient noise; the Dangerzone and JPEG results may not transfer to fp16 or other VLMs. The prereg lists Qwen2-VL-2B as a secondary condition; it is absent. One seed means the 32/255 run-to-run L-inf divergence (same seed) is the only variance estimate, and restart results (2, 5, 3 of 25) show a wide spread.
Fix: run a second VLM (Qwen2-VL-2B is already planned, or LLaVA in fp16 on a subset) at 16/255 for both defenses on 100 images, and 3 seeds on 25 to 50 images for the main aware comparisons.

**M9. The surrogate validation is partly circular and was fit on the evaluation images.**
Location: Section 5 "Dangerzone surrogate", Appendix B.
Evidence: `fit_dangerzone_surrogate.py --run results/runs/full_200` fits on pairs from the same 200 images (hold-out is by whole image, 25% of ids, so 150 of the eval images are in training) and uses the oblivious 200-step perturbations, not the adaptive ones used later. The directional check (cosine 0.993) is computed on the final adversarial perturbations that were produced by optimizing through that surrogate, so it measures agreement on the region the surrogate steered into, not its general Jacobian. The paper says "checks the directions actually used", which is accurate, but PSNR 48.9 dB on oblivious held-out inputs does not validate the surrogate on adaptive inputs.
Why it matters: low risk for a fitted resampler (few parameters), but the paper uses the surrogate to support the claim that attack failure would not be an artifact, and to support the Dangerzone > JPEG ordering.
Fix: refit using non-evaluation images only (for example 100 images outside the 200) and report PSNR and cosine on adaptive perturbations of the 200. Add a black-box check: perturb with random noise at the same norm and report real-vs-surrogate output error.

**M10. Utility analysis is weak and cannot support a security-utility statement.**
Location: Experiment 6, Discussion "Utility".
Evidence: accepted-set accuracy 68.5% was defined after seeing the model's clean answers (`configs/label_map.json`); exact accuracy 12.5%. One task, 20 classes, no variance, and the same 68.5% for no defense, JPEG 50, Dangerzone, which is partly an artifact of generous accepted sets.
Fix: use a third-party-defined label mapping fixed before inference, or drop the "no accepted-set loss" claim; report clean-answer preservation with CIs and a McNemar test across defenses on identical inputs (see the 0.5 point run-to-run discrepancy above).

**M11. The threat model's realism is not argued.**
Location: Section 3.
Why it matters: the aware attacker has white-box access to LLaVA and knows the exact Dangerzone version and settings, but the deployed pipeline would also include VLM-side preprocessing (resize to 336, CLIP normalization). The paper does not discuss whether an attacker could control the pixel stream before Dangerzone in the intended deployment (documents uploaded as images) or what a black-box attacker could do. No defense-side randomization is considered, so the BPDA result is the easy case (deterministic defense).
Fix: add a threat-model paragraph with at least one concrete deployment, and a black-box or transfer variant (aware attack against JPEG 50 / Dangerzone surrogates transferred to a different VLM) or state its absence plainly.

## 3. Minor concerns

1. Abstract is dense (about 30 numbers) and spends words on a probe arm (12 of 25 vs 3 of 25) that is exploratory on 25 images with one run per arm. Cut to the six matched rates and the conclusion; put convergence in the body.
2. "H2: ... Dangerzone was easier to attack than JPEG 50" appears in the abstract despite the paper's own statement that no ranking is supported. Reword to "the two attacked pipelines differ, but attack strength differs too".
3. P-values such as 2.7e-43 and 2.2e-16 (floating-point floor) should be given as "p < 1e-6" with the effect size and CI.
4. Table 2 ("tab:h1") reports unaware success through Dangerzone as 1/200 for both budgets; the 1 image should be named or shown, since "at most 1 of 200" is used as a near-zero.
5. Experiment 4 (cross-defense specificity) draws a conclusion ("an attacker who wants success through a deployed defense has to attack that one") from counts such as 12, 10, 42; JPEG-aware images pass JPEG 90 12 times against JPEG 50's 42, the same class-concentration issue (M3) applies. Also Dangerzone-aware images achieve 16 undefended successes against 83.5% unaware, which is worth explaining (the aware attack trades undefended efficacy for survival).
6. Experiment 5 best-so-far for JPEG uses only three checkpoints (500, 1000, 2000) while Dangerzone uses four (500, 1000, 1500, 2000); the "best-so-far" gap between defenses is therefore not on equal grids. The prose says "checkpoints at 1000 and 2000" for JPEG, but the plan stored checkpoints every 100 steps; state which grid is used.
7. Section 5 "Resumable attacks" states an expectation that failed on GPU without saying that this makes all 1000/2000-step arms non-equivalent to the registered attack; it is said later in Section 7. Move the statement up and mark Table 3 and Figure 5 as "resumed".
8. Compute claims (12 to 15 min per image per 500 steps; about 180 + 80 GPU hours) come from project notes, not logged results; EVIDENCE_TRACEABILITY marks them D. Add per-run wall-clock from `environment.json` or `progress.json`.
9. The G5 baseline-reproduction gate failed (96.8% against 99%). The paper discloses it, which is good, but the explanation (39 rows with different pixels) should say whether those rows are in the confirmatory tables.
10. The surrogate fit does not state its bandwidth selection or the regularization; "bandwidth 8" is given without a sweep.
11. Defended-loss medians (Appendix C), the example-selection rule, 186 tests and the 21 checksummed runs are marked D or S in EVIDENCE_TRACEABILITY. I verified the defended-loss medians (below); the others remain unverified by this review.
12. The example (Appendix D) is selected by a rule that favours cases where the attackers differ; the caption says so. Add a random example and a failure case.
13. The related-work statement "we found no evaluation of a deployed CDR tool against such an attacker" is appropriately hedged, but the search protocol (queries, date) is not in the paper.
14. Fonts and layout: a single-column article with 944 lines of LaTeX in `article` class; a security venue template and page limit are not met. The paper is 11 pt, A4, no anonymization.
15. "Content Disarm and Reconstruction" is used for Dangerzone throughout; define at first use that Dangerzone's CDR operates on documents and that image use is an off-label adaptation by this study.

## 4. Number audit (recomputed from raw files)

Method: exact normalized equality (`[^a-z0-9]+` collapsed, lowercased) between `answer` and `target` in each run's `defense_results.jsonl`, paired by `image_id`; statistics compared with `results/confirmatory_matched/{rates,tests}.json`; convergence from `ckpt_results.jsonl` (Dangerzone) and `defense_results.jsonl` (JPEG 1000/2000) of the `conv_*` runs.

Matches (all verified, no discrepancy):

| Paper statement | Recomputed |
|---|---|
| JPEG 50 aware 17/200 (8/255), 42/200 (16/255) | 17, 42 |
| Dangerzone aware 56/200, 146/200 | 56, 146 |
| Unaware through JPEG 50 0/200 at both budgets | 0, 0 |
| Unaware through Dangerzone 1/200 at both budgets | 1, 1 |
| Undefended unaware 68/200 and 167/200 | 68, 167 |
| b/c: 17/0, 55/0, 42/0, 145/0; DZ vs JPEG 42/3 and 107/3 | 17/0, 55/0, 42/0, 145/0; 42/3, 107/3 (recomputed pairings agree) |
| Rates, CIs, Newcombe CIs, Holm p (six tests) | match `rates.json` / `tests.json` exactly (for example 0.085 [0.0503, 0.1326], diff 0.275 [0.2155, 0.3406]) |
| Cross-defense counts: DZ-aware images through JPEG 90/75/50 = 1/0/0, 16 undefended; JPEG-aware images 12/10/42, 11 undefended at 16/255; 12/3/17 at 8/255 | 1/0/0 and 16 (DZ-aware); 12/10/42 and 11; 12/3/17 |
| Exact vs historical: Dangerzone 146 vs 153, 56 vs 58; JPEG 17 vs 18 | 146/153, 56/58, 17/18 (stored flags equal substring recomputation on every row) |
| Convergence JPEG 21/27/37; DZ 75/84/87/91; paired +54/+57/+54, only-DZ 57/59/57, only-JPEG 3/2/3, McNemar p 6e-14 / 2e-15 / 6e-14; rule fires (+16 each) | all match `success_by_step.json`, `paired_dz_minus_jpeg.json`, `decision.json`; DZ checkpoint counts recomputed from `ckpt_results.jsonl` (84, 87, 91, 0 errors) |
| Probes: restarts 2/25, 5/25 vs 3/25; momentum 12/25 | match `probes.json` |
| Clean task: accepted-set 68.5% in all conditions; exact 12.5/14.0/13.5; preservation 92.0/93.5 | match `clean_task.json` (conf_dz_ll_e16 run; the e08 run gives 91.5 for JPEG 50 and 13.5 exact, see M7) |
| Defended-loss medians (0.43 vs 5.0; 1.63 vs 5.7); "200 of 200 lower" | recomputed 0.425 vs 4.998 and 1.627 vs 5.740; adaptive lower on 200/200 in both runs |
| Surrogate cosine 0.993 (16/255), identity 0.78 | 0.9928, 0.7785 (`surrogate_check/conf_dz_ll_e16.json`) |

Mismatches and unverified items:

- No numerical mismatch found in the abstract, Table 2, Appendix A, convergence table or conclusion.
- "At 16/255 the defense-unaware attack ... 0.5% through Dangerzone" is correct, but the abstract states "0% and 0.5%" at 8/255 with Dangerzone as 0.5%; that is also correct (1/200).
- Not independently verified here (marked D in EVIDENCE_TRACEABILITY and not re-derived): the "53 historical successes lost" total, 21/52/104 undefended at 200 steps (from the plan document; the 104 and exact/substring counts look right against `controls_v1` description), the power value 0.89, the 186-tests count, the 21 checksummed runs, the compute-hours figures, and the continuation-check failure (read in `docs/phase3_plan.md` only).
- Minor wording mismatch: Section 7 says the legacy adapter's screen gave "42% versus 80%" at 50 images; those are exploratory screen numbers and not in the final results folders I audited.
- A statistical-interpretation mismatch, not a numeric one: "all six pre-registered tests reject" (see M3, M4).

## 5. Five changes that would most raise acceptance chances (ranked)

1. **Equal-strength, converged attacks on both defenses, on all 200 images, uninterrupted** (M2, M6). Use one shared optimizer (momentum, decay, restarts, best-iterate by defended loss), run until the success curve plateaus, and fix the JPEG straight-through gradient weakness. This turns the unrankable H2 into either a real ranking or a clean null, and gives the paper a central result that survives an adversarial reviewer.
2. **Isolate what Dangerzone contributes: adapter-only and plain-resample controls** (M1). Without this, the CDR framing is unsupported. A result of "indistinguishable from resizing" is itself a publishable finding and makes the title accurate.
3. **Cluster-aware statistics and randomized targets** (M3). Use class-level bootstrap or GEE, per-class success, and multiple random benign targets per image. This removes the most exploitable weakness (a handful of class/target pairs drive the JPEG effect) and replaces p-values of 1e-43 with defensible effect sizes.
4. **A transform-robust defense-agnostic baseline in place of the naive unaware attack, plus a second VLM or precision** (M5, M8). EOT over JPEG/resize shows what defense-specific knowledge adds; a second model (Qwen2-VL-2B or fp16 LLaVA) addresses generality. Together they lift the contribution above "known lesson, new instance".
5. **Honest framing of pre-registration and metric, and a tighter abstract** (M4, M7, minor 1 to 3). State "structure registered; metric, budget and control amended after results", update the registration deviation log, add a second success rule and a repeated-scoring noise floor, and rewrite the abstract around the six matched rates with the unrankable H2 stated plainly.

## 6. What the paper does well (for balance)

- Disclosed and corrected three confounds that would have inflated the story (hidden JPEG 75 in the legacy adapter, unequal budgets, substring matching); the corrected results are all in the primary tables and every earlier value is reconciled in Appendix E.
- Exact scoring through the real defense, stored adversarial arrays, checksummed runs, read-only analysis scripts; every headline number reproduced from raw files with no discrepancy.
- Convergence study with a pre-set decision rule that was allowed to, and did, weaken the paper's own claim.
- Benign targeted-hijack only; no harmful-content generation.
