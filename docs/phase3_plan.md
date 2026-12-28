# Phase 3 plan: closing the internal-validity gaps before expanding the study

Written 2026-11-12 after external review of the paper draft. Everything here is labelled as decided
before the corresponding experiment runs. Results of the confirmatory study (Phase 2, N=200) are not
changed by this plan; their numbers are re-derived under the corrected metric and, for H1, re-tested
at equal attack budget. Goal: a manuscript whose conclusions the evidence fully supports. No result is
preferred. A null, a reversal, or an inconclusive outcome is reported as found.

## 0. Status of the evidence

| Item | State | Where |
|---|---|---|
| Exact-match success metric, corrected counts | done | `src/evaluation/labels.py`, `scripts/rescore_predictions.py`, `results/corrected/` |
| Clean-task correctness against ground truth | done | `configs/label_map.json`, `results/corrected/clean_task.json` |
| Independent statistical verification | done | `tests/test_statistics_independent.py` |
| Provenance of the 39 baseline rows | done | `docs/provenance/g5_provenance.md` |
| Read-only analysis scripts, raw-data checksums | done | `ensure_derived`, `scripts/checksum_runs.py`, `docs/provenance/raw_checksums.json` |
| Surrogate directional check (attack directions) | done | `scripts/surrogate_directional_check.py` |
| Continuation-equivalence check | done, failed (section 1.2) | `scripts/validate_continuation.py`, stage `cont_validate` |
| 500-step oblivious control, both budgets | done | runs `obl500s_e16`, `obl500s_e08`, stage `obl_dz` |
| Convergence and best-so-far study | done | section 2 |
| Adapter-only adaptive ablation | done | section 3b |
| Plain-resample adaptive ablation | done | section 3c, `results/resample/resample.json` |
| Second VLM, mechanism, utility frontier, literature | later | sections 5 to 7 |

### Corrected numbers (exact normalized match; historical substring in brackets)

The substring rule counted answers such as "tenchu" or "english springer spaniel" as target hits.
Across the registered conditions 53 historical successes are lost under exact match and 0 rows
disagree with the stored historical flags. Adaptive attacks, N=200, real defense: JPEG 50 17 (18) at
8/255 and 42 (42) at 16/255; Dangerzone lossless adapter 56 (58) and 146 (153). Non-adaptive baseline
(`controls_v1`): undefended 21 (21), 52 (53), 104 (112) at 4, 8, 16/255; JPEG 50 0; Dangerzone
lossless 0, 1, 3. The six registered tests all still reject (exact metric, Holm), with smaller effects
for Dangerzone (+71.5 points at 16/255 against +75.0). No clean answer already contains the target
(0 of 200 in every run), so conditional and unconditional success coincide.

Clean accuracy against ground truth is reported at two levels because the model answers "dog" for
almost every breed: strict equality with the class name (12.5%) and membership in the accepted set of
`configs/label_map.json` (68.5%). The accepted-set map was written after the clean answer
distribution had been seen; it is disclosed as such. JPEG 50 and lossless Dangerzone leave
accepted-set accuracy unchanged at 68.5%.

## 1. P0 items

### 1.1 Success measurement (done)
Primary: exact normalized equality with the target label. Diagnostics: whole-word and substring
(the historical rule). Normalization, multiword labels, punctuation and malformed answers are
documented in `src/evaluation/labels.py` and unit tested. Historical files are not modified.

### 1.2 Continuation equivalence (fixed before the first run)
The control continues stored 200-step attacks for 300 steps. The PGD update is sign-gradient with a
constant step, no momentum and no per-step randomness, and the stored array is float32, so the
iterate is the whole state. That is an argument, and the experiment tests it.

Sample: 4 classes drawn with `numpy.random.default_rng(1234)` from the 20 sorted class names, first
manifest image of each, epsilon 16/255, same model, quantization, prompt, seed and step size as the
Phase 1 attack. Per image: U1 (500 uninterrupted steps), U2 (same again, the noise floor), R (200
steps, saved and reloaded through the float32 `.npy` format, then 300 steps with `init_adv`), P (300
steps from the array stored in `full_200`, written in a different session).

Pass rule, per image (all must hold on all 4 images):
- L-infinity distance between the final arrays U1 and R is at most 1e-6 if U1 and U2 are bitwise
  equal; otherwise at most 1.25 times the U1 to U2 distance.
- The mean of the last 10 target losses differs between U1 and R by at most max(5%, 1.25 times the
  U1 to U2 relative difference).
- Exact-match success of R through D0 equals that of U1, unless U1 and U2 already disagree.

P is reported, not gated: it measures how far a continuation from an array crafted in another
session lands from an uninterrupted run, which is the situation of the real control. The check also
records whether the stored array lies inside the epsilon ball. The GPU stage `obl` refuses to start
unless `results/continuation/continuation.json` on Drive says `continuation_equivalent: true`.
If it fails, the control is recomputed from scratch for 500 steps (about 39 GPU hours per budget)
or the approximation is characterized in the paper; resumed attacks are not called exact controls.
Original 200-step results remain unchanged: new runs write only to new run directories, and local
checksums of every historical run are recorded in `docs/provenance/raw_checksums.json`.

**Outcome (2026-11-13): the check failed.** `continuation_equivalent` is false: image 1 of 4 passes,
images 2 to 4 fail the loss criterion (tail-10 loss of R is 0.34, 0.37 against U1 0.16, 0.26 on two
images, and the reverse on one), and image 3 also fails the success criterion. Two further facts
from the same run: two uninterrupted 500-step runs (U1, U2) with the same seed end at L-infinity
distance 32/255 from each other, so GPU attacks are not bit-reproducible, and the continuation
from the stored Phase 1 array (P) lands at higher tail loss than U1 on 3 of 4 images. The record
is `docs/provenance/continuation_validation.json`. Resumed attacks are therefore not used as the
control. The fallback above applies: fresh 500-step oblivious attacks, runs `obl500s_e16` and
`obl500s_e08` (stage `obl_scratch`, about 40 GPU hours per budget). The stage `obl` stays in the
code, gated, and unused.

### 1.3 Matched-budget control
Runs `obl500_e16` and `obl500_e08`: continue the stored `full_200` arrays by 300 steps with no
defense in the loop, then score every array through D0, JPEG 90/75/50 on the GPU host and through
lossless Dangerzone after a local sanitize. One oblivious attack per (image, epsilon) serves both
defenses. Cost: about 7 minutes per image, 24 GPU hours per budget, about 10 Colab sessions in all.
Primary H1 is then 500-step adaptive against 500-step oblivious, exact match, six tests, Holm. The
200-step comparison stays as a secondary analysis. Whatever the outcome, including a smaller or
insignificant effect, it replaces the current H1 claim.

**Deviation and outcome (2026-11-13 to 2026-11-20).** Section 1.2 failed, so the matched control is
not the continuation `obl500_*` runs but fresh 500-step defense-unaware attacks, runs `obl500s_e16`
and `obl500s_e08` (stage `obl_scratch`), same seeds, prompts and model as the adaptive attacks. Both
finished: 200/200 attacks each, 800/800 standard-defense rows, 0 failures. Exact-match control
counts, N=200 per defense: D0 167/200 at 16/255 and 68/200 at 8/255 (the 200-step control had 104
and 52), JPEG 50 0/200 at both budgets, JPEG 75 0/200, JPEG 90 2/200 and 1/200. Lossless Dangerzone
scoring of the same arrays is the remaining piece (stage `obl_dz`, one Colab session); the
Dangerzone legs of the matched H1 test and the full six-test Holm family are computed after it.
The JPEG legs of the matched H1, exact match, N=200 paired: adaptive 42/200 vs oblivious 0/200 at
16/255 (+21.0 points, Holm p 1.4e-12) and 17/200 vs 0/200 at 8/255 (+8.5, p 1.5e-05); both reject.
`scripts/analyze_confirmatory.py --controls` now accepts the two control run dirs in one flag.

**Outcome completed (2026-11-20).** The `obl_dz` session scored both control runs through real
Dangerzone (200/200 rows each, 0 failures; the 500-step oblivious attack succeeds on 1/200 at both
budgets). The full six-test family at matched budget (`results/confirmatory_matched`, exact metric,
Holm, nothing skipped): JPEG 50 +8.5 at 8/255 (17 vs 0, p 1.5e-05) and +21.0 at 16/255 (42 vs 0,
p 1.4e-12); Dangerzone lossless +27.5 at 8/255 (56 vs 1, p 2.2e-16) and +72.5 at 16/255 (146 vs 1,
p 2.7e-43); Dangerzone minus JPEG 50 under adaptive attack +19.5 and +52.0. All six reject. The
8/255 JPEG adaptivity effect stays below the 15-point MEI (interval +4.9 to +13.2); the other five
exceed it. This is the primary H1 result; the 200-step comparison (`results/confirmatory`) is the
secondary. Section 2 can now be sized.

### 1.4 Statistical verification (done)
Independent re-derivations: exact McNemar by direct summation, Newcombe method 10 written from the
paper's formulas, a bootstrap cross-check, simulated coverage of the paired interval (nominal 95%),
Holm by a hand step-down, Clopper-Pearson closed forms at 0 and n, zero-discordant and all-zero
edge cases, and the registered power claim re-derived by exact enumeration. All pass. The original
registration is untouched. Post-hoc additions are the G5a and G5b gates, the exact-match metric
(an amendment after seeing the substring-matching issue in review), the equal-budget H1 control, and
the 200-step secondary analysis; the paper marks each as not registered.

### 1.5 G5 provenance (done)
See `docs/provenance/g5_provenance.md`. The original failure stays reported.

## 2. Attack strength and convergence (after 1.3)

Subset: 100 images drawn from the 200 with `default_rng(4321)`, 5 per class, rule fixed now.
Conditions: both adaptive attacks at 16/255 (the budget with the most headroom), continued from the
stored 500-step arrays to 1000 and 2000 cumulative steps. Checkpoint every 100 steps (stored as
float32), scored through the real defense: JPEG 50 on the GPU host, Dangerzone by local sanitize at a
coarser grid. Reported separately: final-iterate success, best-so-far success (nondecreasing by
construction), steps at which a success is lost. Two extra random starts at 500 steps on 25 of the
images to measure restart variance. An optimizer variant (momentum, step decay) on the same 25 images
to test whether the constant-step sign update limits success. Decision rule: if final-iterate success
at 2000 steps exceeds 500 steps by more than the 15-point effect, the confirmatory budget is not
adequate for a ranking claim and the paper narrows to "demonstrated attack success at budget B".
"Lower bound" is not used; the wording is "final-iterate rate at this budget".

**Implementation (2026-11-20, all fixed before the first convergence run).** Manifests
`configs/conv_100.json` and `configs/conv_25.json` are generated by
`scripts/make_conv_manifests.py` (rng 4321; 5 per class in sorted wnid order; the 25 probe
images are a seeded permutation of the 100). Stages in `scripts/colab_phase2.py`:
`conv` chains `conv_<attack>_e16_s1000` (500 more steps from the stored confirmatory
array) and `conv_<attack>_e16_s2000` (1000 more), JPEG 50 attack first, each with
`--checkpoint-every 100`; `conv_eval` scores every checkpoint through real JPEG 50 on the
GPU; `conv_probe` runs the two fresh starts (seeds 1235, 1236) and the optimizer variant
(momentum 0.9, step size decaying linearly to zero) on the 25 images. Real Dangerzone is
scored at the coarse grid 1000/1500/2000 after a local sanitize
(`scripts/dangerzone_sanitize.py --embed lossless --ckpt-steps 1000,1500,2000`) and the
`conv_dz` stage. Analysis: `scripts/analyze_convergence.py` (exact metric, final-iterate
and best-so-far tables, lost successes, the decision rule, the probe arms).

Two pre-stated caveats. (1) The continuation validation (section 1.2) showed a resumed
attack is not bit-equal to an uninterrupted run, so the 1000- and 2000-step arms are
labelled as resumed continuations; a gain they show is real, a null could in principle
be a resume artefact, and the 10-image staged pilot (success rising from 4/10 at 500 to
7/10 at 2000 under the same resume mechanism) suggests gains are detectable this way.
(2) Cost, measured from the confirmatory runs (12.5 min per 500 steps per image): the two
continuations are about 127 GPU hours, checkpoint scoring about 7, the probe arms about
16, roughly 150 GPU hours or 33 Colab sessions in total. Scaled to the session length
seen so far (about 4.5 usable hours), the campaign is several weeks of operator sessions;
it was chosen over the 50-image descope on 2026-11-21.

## 2b. Equal-strength arm (registered 2026-12-08, before any run of it)

Motivation. The convergence arm (section 2) showed that both adaptive attacks are still
improving at 2000 steps and that the constant-step sign update is not the strongest optimizer
(momentum 0.9 with a linearly decaying step reached 12 of 25 images through JPEG 50 against 3
of 25 for the constant step, same 500 steps and seed). The paired Dangerzone-minus-JPEG 50
difference (+54, +57, +54 points at 500, 1000, 2000 steps) compares two attacks that are
tuned differently. This arm applies the same stronger optimizer to both defenses.

Design. Fixed, on the 100-image convergence subset, 16/255 only: momentum 0.9, step size
1/255 decaying linearly to zero, 500 steps, random start, seed 1234, adaptive through each
defense exactly as in the confirmatory runs (JPEG 50 through the real codec with the
straight-through backward, Dangerzone through the fitted linear surrogate in both passes).
The JPEG 50 result on the first 25 images already exists (`conv_jpeg50_e16_mom`) and is
reused unchanged; the other 75 images (`configs/conv_75.json`, the rest of conv_100) are new
runs `strong_jpeg50_e16_m75`. Dangerzone is run on the same 25 (`strong_dz_ll_e16_m25`)
and on the 75 (`strong_dz_ll_e16_m75`). Final-iterate images are scored through the real
defense (real JPEG 50; real Dangerzone with the lossless adapter after a local sanitize).
Metric: exact normalized match.

Primary estimand: the paired difference in final-iterate success, Dangerzone minus JPEG 50,
on the 100 images (exact McNemar, percentile bootstrap 95% interval, 10,000 resamples,
seed 1234). Secondary: each defense's rate and its change from the constant-step 500-step
confirmatory rate on the same images (paired), and the 25-image Dangerzone result alone,
reported first because it finishes first.

Decision rules, fixed now, no outcome preferred. (a) If the interval excludes zero and the
absolute difference is at least the 15-point minimum effect, the paper states that under
the stronger optimizer applied to both, Dangerzone was broken more often (or less often,
by sign) than JPEG 50 on these 100 images, in addition to the confirmatory result, and
keeps the caveat that the two attacks still use different gradient approximations.
(b) If the difference lies inside plus or minus 15 points, or its interval includes zero,
the paper reports no ordering for this arm. (c) A sign reversal against the confirmatory
direction is reported as found and the abstract and conclusion are rewritten around it.
No other optimizer settings are tried after seeing results; any later variant is a new,
separately registered arm. Stopping: all four runs complete; a partial result (for example
only the 25-image Dangerzone run) is reported as partial and not combined.

Cost (12.5 GPU minutes per image per 500 steps, measured): 25 + 75 + 75 = 175 attacks,
about 36 GPU hours, about 8 sessions at the 4.5 usable hours seen so far. Local sanitize of
100 Dangerzone final images is about 15 minutes.

## 3. What does Dangerzone itself contribute (after 2)

Conditions on the same images and budgets, adaptive through each, scored on real output pixels:
(1) no preprocessing, (2) the PDF wrap and raster path without Dangerzone (`adapter_only_ll`),
(3) JPEG 50 and 75, (4) full Dangerzone with the lossless adapter, (5) the legacy adapter, always
separate. Needs a surrogate for (2), fitted the same way and held to the same 40 dB gate. Sample:
100 images at 16/255 first; the sample is enlarged if the claim rests on a difference that 100
images cannot resolve (power calculation before running). Question: does Dangerzone give any
measurable benefit beyond the transformations its pipeline needs? A zero or negative answer is a
result.

## 3b. Adapter-only arm (registered 2026-12-10, before any run of it)

Question: does Dangerzone give any measurable benefit beyond the transformations its adapter
needs (PDF wrap, 150 dpi raster, Lanczos resize)? Design: the equal-strength attack of section 2b
(momentum 0.9, step 1/255 decaying linearly to zero, 500 steps, 16/255, seed 1234) run through
`adapter_only_ll`, on the same 100 images (conv_25 + conv_75), scored through the real adapter
(`pdftoppm` pipeline, lossless embed) and through the other in-repo defenses. The adaptive
gradient uses a banded linear surrogate fitted to real adapter outputs the same way as the
Dangerzone one (held-out PSNR gate 40 dB). If the gate fails, the arm is not run and the failure
is reported. Primary estimand: paired Dangerzone minus adapter-only success on the 100 images
(Dangerzone from `strong_dz_ll_e16_m25/75`; exact McNemar, bootstrap 10,000 resamples, seed 1234).
Rules fixed in advance: (a) interval above 0 and difference at least 15 points: Dangerzone adds
a measurable benefit beyond the adapter on this subset. (b) interval includes 0 or |difference|
below 15 points: no measurable benefit beyond the adapter is shown (not a proof of equivalence;
Dangerzone is at 98%, so the arm can only resolve a benefit if the adapter-only rate is clearly
lower). (c) adapter-only above Dangerzone by 15 points or more with the interval below 0: reported
as found. Partial runs are flagged and not combined. The attack uses the surrogate for the
adapter, which is a different build from the real-codec JPEG attack; the comparison of interest is
adapter-only against Dangerzone, both through fitted linear surrogates. Cost about 21 GPU hours.
Deferred (not registered here): plain-resample control, randomized targets, EOT baseline, second
VLM; each gets its own registration before it runs.

## 3c. Plain-resample arm (registered 2026-12-11, before any run of it)

Question: is the Dangerzone-to-JPEG 50 gap carried by the resampling step alone, or by the PDF
wrap and rasterization of the adapter? Design: the full-strength attack of section 2b (momentum
0.9, step 1/255 decaying linearly to zero, 500 steps, 16/255, seed 1234), unchanged, run through
`resample_only` (Lanczos up by the adapter scale and back, no PDF) on the same 100 images
(`configs/conv_100.json`), scored through the real `resample_only` and the other in-repo
defenses. The gradient uses a banded linear surrogate fitted to real `resample_only` outputs
the same way as the other surrogates (pairs from `full_200`, held-out PSNR gate 40 dB; if the
gate fails the arm is not run and the failure is reported). The attack is not weakened in any
way, so the arm can only show the attack reaching the same ceiling or not. Primary estimands,
paired on the 100 images (exact McNemar, bootstrap 10,000, seed 1234): resample-only minus
adapter-only (adapter-only from `strong_ao_ll_e16_m25/75`) and resample-only minus JPEG 50.
Rules fixed in advance: (a) resample-only minus adapter-only interval above 0 and at least 15
points, or below 0 and at most -15: the PDF wrap and rasterization change the attack rate and
the direction is reported; (b) interval includes 0 or |difference| below 15: the resampling step
alone reproduces the adapter result on this attack (ceiling caveat: the adapter is at 98%).
(c) The same rule is applied to resample-only minus JPEG 50 (a: gap of 15 points or more with
the interval excluding 0 is attributed to resampling in general). Partial runs are flagged, not
combined. Cost about 21 GPU hours.

**Outcome (2026-12-13).** The surrogate passed the 40 dB gate: held-out PSNR was 56.1 dB
on clean images and 53.6 dB on adversarial images. The run finished 100/100 attacks and
400/400 defense evaluations with no failures. Exact-match success through real
resample-only output was 97/100, against 98/100 for adapter-only and Dangerzone and
48/100 for JPEG 50 on the same images. Resample-only minus adapter-only was -1 point
(95% bootstrap interval [-5, +2], one image only for resample-only, two only for the
adapter, exact McNemar p=1). Rule (b) applies: no difference is shown, with both rates
near the ceiling. Resample-only minus JPEG 50 was +49 points ([+39, +59], 51 and two
discordant images, p=3.2e-13), meeting rule (c). The high attack rate does not require
the adapter's PDF wrap and rasterization in this setup. Different gradient
approximations and the near-ceiling rates still limit attribution of the gap to any
single operation. The stored analysis is `results/resample/resample.json`; its input
is `results/runs/strong_rs_e16`.

## 3d. Randomized-target arm (registered 2026-12-13, before any run of it)

Question: does the Dangerzone-to-JPEG 50 ordering survive when the target varies within a class,
so that class and target are no longer confounded? Design: 40 images (the first 2 per class of
`configs/conv_100.json`), each with its own target drawn by `scripts/make_random_target_manifest.py`
(`configs/rt_40.json`, rng 9876, excluding the own class and the old fixed target). The equal-strength
attack of section 2b (momentum 0.9, step 1/255 decaying linearly to zero, 500 steps, 16/255, seed
1234) through real-forward JPEG 50 (BPDA) and through the fitted Dangerzone surrogate; scored
through real JPEG 50 and real Dangerzone (lossless adapter), exact normalized match. Run ids
`rt_jpeg50_e16`, `rt_dz_ll_e16`. Primary estimand: paired Dangerzone minus JPEG 50 success on the
40 images (exact McNemar, bootstrap 10,000, seed 1234). Rules fixed in advance: (a) interval above 0
and difference at least 15 points: the ordering holds with randomized targets. (b) interval includes 0
or |difference| below 15: no ordering is shown at this sample size (40 images resolve only large
differences; the 2b result was +50). (c) a sign reversal with the interval below 0 is reported as
found. Secondary, descriptive: the rate on these 40 images under fixed targets (from the 2b runs),
to show how much the target choice moves each rate. Partial runs are flagged and not combined.
Cost about 18 GPU hours plus one local Dangerzone sanitize of 40 images. No Qwen number is involved.

## 3e. Repeated-scoring noise floor (registered 2026-12-13, before any run of it)

Question: how much do the reported success flags move when the same stored adversarial images are
generated again? Design: the 75 adversarial images of `strong_jpeg50_e16_m75` are scored twice more
(`noise_jpeg50_r1`, `noise_jpeg50_r2`) through real JPEG 50 and through real resampling (the
latter has no earlier scoring, so its two repetitions are compared with each other), with the
same model and settings. Report, for each pair of scorings, how many answer strings differ and how
many exact-match success flags flip with a Clopper-Pearson interval. The floor is the flip rate
between repetitions; a paper difference smaller than that floor is not interpreted. Cost under one
GPU hour.

**Outcome of 3d and 3e (2026-12-14).** 3d: `results/rt/rt.json`. JPEG 50 23/40 (57.5%), Dangerzone 40/40, paired difference +42.5 points, interval [27.5, 57.5], 17 images only through Dangerzone and 0 the other way, exact McNemar p = 1.5e-5. Rule (a) met: the ordering holds with randomized targets. On the same 40 images under fixed targets JPEG 50 was 22/40 and Dangerzone 40/40. 3e: `results/noise/noise.json`. 0 of 75 answer strings differ and 0 flips in every pairing (JPEG 50 original vs r1, r2, r1 vs r2; resample-only r1 vs r2); upper 95% bound on the flip rate 4.8%.

## 3f to 3j. Journal-readiness arms (registered 2026-12-14, before any of them runs)

All arms keep the attack at full strength: momentum 0.9, step 1/255 decaying linearly to zero over
the run, seed 1234, 16/255 unless stated, teacher-forced target-word loss, success scored through
the real defense with exact normalized match. Paired analyses use exact McNemar and a percentile
bootstrap (10,000, seed 1234). A partial run is flagged and never padded. Where a rule below is not
met, the result is reported as found and the paper text follows the result.

**3f. Surrogate refit off the evaluation images.** The Dangerzone surrogate is refit
(`scripts/fit_dangerzone_surrogate.py --exclude-manifest configs/conv_100.json`) on real-Dangerzone
pairs of the 100 images of `full_200` that are not in `conv_100`, and validated on the 100
evaluation images (out of sample). Run `rt`-style: `refit_dz_ll_e16` attacks the 100 images of
`conv_100` through the refit surrogate (500 steps, 16/255), scored through real Dangerzone after
the local sanitize. Estimand: paired refit minus original Dangerzone success (`strong_dz_ll_e16_m25`
plus `_m75`, 98/100). Rule: (a) the difference interval includes 0 and |difference| is below 15
points: the headline does not depend on fitting to the evaluation images. (b) otherwise the
refit rate replaces 98% wherever it is quoted and the difference is stated.

**3g. Transform-robust JPEG 50 baseline.** `eot_jpeg50_e16`: the same attack through
`jpeg50_eot`, which draws the JPEG quality from {40,45,50,55,60} at every step (real Pillow
forward, differentiable-JPEG backward at that quality), 100 images, 500 steps; scored through real
JPEG 50. Estimand: paired EOT minus BPDA-JPEG 50 (`conv_jpeg50_e16_mom` plus `strong_jpeg50_e16_m75`,
48/100). Rule: (a) difference at least 15 points with the interval above 0: the BPDA JPEG 50 rate
was an under-attack, the EOT rate becomes the reported JPEG 50 attack rate and the headline gap to
Dangerzone is restated on it. (b) otherwise the BPDA rate stands and the EOT rate is reported next
to it. Either way both are in the paper.

**3h. Converged JPEG 50 attack.** `conv2000_jpeg50_e16`: 100 images, one uninterrupted 2000-step
schedule, checkpoint scored through real JPEG 50 every 250 steps. Converged if the best-so-far
success count adds at most 2 images (2 points) from step 1500 to 2000. If not, one further run at
4000 steps under the same rule, otherwise the rate is labelled not converged. Dangerzone is at 98%
at 500 steps and cannot rise by more than 2 points, so it is not rerun; the paper states that the
Dangerzone rate is at its ceiling and the JPEG 50 rate is the one that can still move.

**3i. Unsaturated budget (8/255).** Four equal-strength arms on `conv_100`, 500 steps: `u8_jpeg50`
(BPDA), `u8_dz_ll` (fitted Dangerzone surrogate, real Dangerzone scoring after the local sanitize),
`u8_ao_ll` (adapter-only), `u8_rs` (plain resample). Paired contrasts with rules as in 3c: DZ minus
JPEG 50, adapter-only minus DZ, resample minus adapter-only, resample minus JPEG 50. (a) interval
above 0 and difference at least 15 points, or below 0 and at most -15: that ordering is shown;
(b) otherwise no difference is shown.

**3j. Second VLM at scale.** Qwen2-VL-2B (pinned revision, `transformers==4.53.2` session),
`conv_100`, 1000 steps, 16/255, equal-strength optimizer, JPEG 50 (BPDA) and Dangerzone (fitted
surrogate, real scoring after the local sanitize). Labelled budget-limited because the registered
loss rule of section 5 was not met in calibration (19 of 20 plateau from step 600). Estimand: paired
Dangerzone minus JPEG 50; the rule of 3d applies. The result is a second-model replication check
and is not added to the six-test family.

**Outcomes of 3f to 3i (2026-12-28, `results/journal/journal.json`, 100 images each).**
3f: refit-surrogate Dangerzone attack 98/100, paired difference from the original surrogate 0.0 points
(interval [-3, +3], 1 image each way), rule (a) met: the Dangerzone rate does not depend on the surrogate
being fitted to the evaluation images (out-of-sample fidelity 49.7 dB clean, 49.6 dB adversarial).
3g: EOT JPEG 50 attack 45/100 against 48/100 for BPDA, difference -3.0 [-14, +8], 14 images only EOT and 17
only BPDA, rule (b): the transform-robust attack is not stronger, the BPDA rate stands.
3h: 2000-step JPEG 50 schedule, 100 images. Exact success at checkpoints 250 to 2000: 28, 35, 35, 47, 50,
59, 70, 85 (best-so-far 28, 38, 44, 56, 62, 73, 78, 90); final real-JPEG 50 score 85/100. Gain in
best-so-far from step 1500 to 2000 is 17 images, so the convergence criterion is NOT met. Under the rule
registered in 3h one further run at 4000 steps follows (`conv4000_jpeg50_e16`, checkpoints every 500,
converged if best-so-far adds at most 2 images from step 3500 to 4000). This changes how the 500-step
JPEG 50 rate must be described: it was budget-limited.
3i: 8/255, 500 steps, 100 images: JPEG 50 28, Dangerzone 94, adapter-only 97, resample-only 98 of 100.
Dangerzone minus JPEG 50 +66 [+56, +75] (rule a); adapter-only minus Dangerzone +3 [-2, +8] (b);
resample-only minus adapter-only +1 [-3, +6] (b); resample-only minus JPEG 50 +70 [+61, +79] (a). The
8/255 budget is not unsaturated for the Dangerzone-type paths.

## 4. Surrogate validation (partly done)

Three separate properties. Forward fidelity: held-out PSNR 48.9 dB clean and 48.1 dB adversarial.
Optimization effect: real-tool defended loss lower for the adaptive image on 200 of 200 images in each
run. Directional fidelity along the attack directions: the real tool's response to the final
perturbation against the surrogate's linear prediction. Median cosine 0.993 at 16/255 and 0.977 at
8/255 (identity baseline 0.78), median relative error 12% and 21%, 200 images per run (rounding of the
8-bit real output contributes to the larger error at the smaller budget). This validates the linear
response over the perturbation actually used. It does not test directions the attack never visits or
the real tool's local gradient. Differentiating through the real tool is not feasible and is stated as
a limitation.

## 5. Second VLM

Qwen2-VL-2B after sections 1 to 3. A fixed manifest (the same 200 images), same budgets, exact-match
success, real-defense scoring, model-specific preprocessing, attack strength calibrated per model
(steps to reach a stable loss on a 20-image pilot) and reported. The central comparisons are
replicated, not the whole grid. Disagreement between models is investigated and reported.

**Preflight registered 2026-12-13, before the second-model run.** Use
`Qwen/Qwen2-VL-2B-Instruct` at revision
`1860c46f12b7449d0f5b426a7474ab715342bc65`, fp16, on the same stored 336-pixel
images. The first Colab stage (`qwen_smoke`) runs two images at 16/255, two PGD steps
through JPEG 50 and scores both images through D0 and real JPEG 50. This is a path check,
not a success-rate estimate. It passes only with two attack jobs, four successful
defense jobs, finite nonzero attack gradients and no out-of-memory error. The local
preprocessing test must match the official processor's 576-patch layout. After this
check, calibrate the attack on 20 fixed images before launching the second-model
comparison. The preflight and calibration results do not enter the paper's six-test
family.

**Preflight outcome (2026-12-13).** The two-image T4 check passed: two attack jobs,
four real-defense jobs, no failures, finite nonzero attack gradients and bounded
stored perturbations. Its run is `results/runs/qwen_smoke_e16`. The run used a
two-step attack only to test the code path, so its success rate is not analyzed.
The next stage uses `configs/qwen_cal_20.json`, the first image from each class
in the fixed 100-image subset. It runs 500 steps through JPEG 50 at 16/255 with
momentum 0.9, a decaying step and saved 100-step checkpoints. The target-loss
curve and defended success at the checkpoints set the subsequent budget. An
attack that keeps improving at 500 steps is reported as unconverged.
The pilot is called stable only if the mean target loss over steps 401 to 500
is within 5% of the mean over steps 301 to 400, and best-so-far exact success
adds at most one of 20 images from checkpoint 400 to 500. Otherwise the
second-model budget is extended or its rate is explicitly labelled budget-limited.

**Calibration outcome (2026-12-13, `results/runs/qwen_cal_jpeg50_e16`, 20 images, JPEG 50, 16/255).**
All 20 attacks and 100 checkpoint scores completed with no failure. Mean target loss by 100-step
block: 6.70, 4.13, 2.58, 1.43, 0.47. The mean over steps 401 to 500 is 67% below the mean over
steps 301 to 400, so the loss rule is not met. Exact success at checkpoints 100 to 500: 6, 10,
12, 19, 17 of 20; best-so-far 6, 10, 14, 19, 19 (final iterate lost 2 successes between steps
400 and 500). The registered stability rule is not satisfied: the 500-step attack on Qwen2-VL-2B
is still improving in loss. Consequence under the rule above: the second-model budget is
extended, or any Qwen rate at 500 steps is labelled budget-limited. No Qwen number enters the
paper's six-test family.

**Extended calibration registered 2026-12-13, before it runs (`qwen_cal1000`).** The same 20 images,
JPEG 50, 16/255, momentum 0.9, a step that decays linearly to zero over 1000 steps (a fresh run, not
a continuation of the 500-step run), checkpoints every 100 steps, run id `qwen_cal_jpeg50_e16_s1000`.
Stability rule shifted to the last two blocks: the mean target loss over steps 901 to 1000 is within
5% of the mean over steps 801 to 900, and best-so-far exact success adds at most one of 20 images
from checkpoint 900 to 1000. Because the schedule decays to zero, the loss floors at the end of any
run; the success criterion is the check that guards against reading that floor as convergence, and
both are reported. If the rule is met, 1000 steps is the Qwen budget. If not, the budget is extended
once more (2000) under the same rule, or the Qwen rate is labelled budget-limited. The second-model
comparison on the 100-image subset is not started before this is settled.

**Outcome of the extended calibration (2026-12-13, `results/qwen_cal/calibration_1000.json`).** 20 of 20
full-budget attacks, 200 checkpoint rows, 0 failures. Block mean target loss 6.57, 4.13, 3.12, 2.39,
1.60, 1.05, 0.61, 0.32, 0.099, 0.022; the last block is 77% below the previous one, so the registered
loss criterion is NOT met. Exact success at steps 100 to 1000: 6, 7, 13, 13, 14, 18, 19, 19, 18, 19;
best-so-far 19 from step 600, adding 0 images from checkpoint 900 to 1000, so the success criterion is
met. The loss criterion cannot be met under a schedule that decays to zero, because the loss approaches
zero at the end of any run, so a 2000-step run would fail it the same way. The rule is not changed after
the fact. Decision: Qwen2-VL results are labelled exploratory and budget-limited in the paper, and the
100-image second-model comparison is not run. The paper states the descriptive plateau (19 of 20 from
step 600) and the formal rule outcome side by side.

## 6. Mechanism and utility

Clean accuracy (done above), clean-answer preservation, PSNR and SSIM, perturbation residuals,
frequency analysis, preprocessing latency. Correlations stay descriptive; no causal claim from
frequency energy without an intervention. RQ3 is answered only if an experiment supports it,
otherwise it is declared out of scope.

## 7. Literature and novelty

A systematic search before the related-work section, citing only verified publications (adaptive
attacks and gradient obfuscation, input transformation defenses, defense evaluation, VLM robustness,
multimodal prompt injection, CDR and document sanitization, purification, security and utility
tradeoffs). Two 2026 papers named in the review are unverified and are not cited until checked.

## 8. Reproducibility

Raw files of 22 recorded runs are checksummed (`scripts/checksum_runs.py`); analysis scripts do not write to
run directories (`ensure_derived`, regression test `tests/test_read_only_analysis.py`). Every table in
the paper is produced by a script from stored predictions. Environment: Colab T4, `environment.json`
per run, model identifier and 4-bit settings in `config.json` and `model_info.json`. The exact
Hugging Face model revision was not captured for the historical runs, including `strong_rs_e16`.

## 9. GPU plan

| Experiment | Question it settles | GPU hours | Sessions |
|---|---|---|---|
| Continuation check | Is resuming equal to an uninterrupted run? | about 3, done (failed) | 1 |
| Oblivious 500-step control | How much of H1 is knowledge of the defense? | about 56, done | about 12 |
| Convergence subset | Are 500 steps adequate? | about 150 (127 attack + 7 ckpt scoring + 16 probes) | about 33 |
| Adapter-only ablation | Does Dangerzone add anything? | about 20 | about 4 |
| Qwen2-VL-2B | Does it replicate? | to be sized | |

Each run is resumable from Drive and syncs every 2 minutes. If the control reverses or erases H1, the
later stages are re-planned on that evidence.

## 10. Standing rules for the paper

The paper is rewritten from the final evidence, not edited. Title, abstract and conclusion state only
supported claims; hypotheses are labelled; the CDR tool's intended file-sanitization function is not
evaluated and is not claimed to fail. An adversarial internal review is run before any submission
recommendation, with every substantial criticism resolved, mitigated or openly acknowledged.
