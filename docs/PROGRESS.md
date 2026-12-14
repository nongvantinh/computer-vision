# Phase 2 progress

Live status file. Updated at each step; the commit history has the details.

## Done

- Baseline `full_200` preserved (tags `phase1-nonadaptive-baseline`, `baseline-nonadaptive-v1`).
- `controls_v1`: 13 defenses on the stored baseline images (600 attacks, 0 failures).
- Adaptive pilot, N = 10, 16/255, 200 steps: JPEG 50, Dangerzone lossless, Dangerzone legacy.
  Real Dangerzone scored. Results in `results/pilot/` (not versioned).
- Protocol revision 1 (`docs/phase2_screen_plan.md`): G5a and G5b, extended JPEG 50 stopping
  rule, screen design and criteria.
- Code: same-input reproducibility gates, attack continuation (`--init-from`), loss curves and
  `adv_sha256` in every job, `--manifest`, staged-attack decision rule, screen stages.
- Screen manifest `configs/screen_50.json` (50 images, 20 classes, seed 1234).

## In progress

- Extended adaptive JPEG 50 pilot (stage `jpeg_ext`, Colab, started 2026-10-11 14:53 UTC).
  - 500 cumulative steps done: 4/10 succeed through real JPEG 50 (0/10 at 200 steps), median
    defended loss 2.55 to 1.87 (26.6% lower), decision `continue`. JPEG 75 and 90 and D0 stay 0/10.
  - 1000 cumulative steps done (2026-10-12): 6/10 succeed through real JPEG 50, median defended
    loss 1.92 to 1.42 (26.1% lower), decision `continue` (S1 needs 8/10, S2 needs under 10%
    improvement).
  - 2000 cumulative steps done (2026-10-12, second attempt; the first was lost with its
    Colab session before reaching Drive): 7/10 succeed through real JPEG 50, median defended
    loss 1.42 to 1.19 (16.1% lower). Stop reason S3, the maximum budget. S1 (8/10) was not
    reached and S2 (under 10% improvement) did not fire, so the attack had not converged.
    Success by budget through JPEG 50: 0/10 (200), 4/10 (500), 6/10 (1000), 7/10 (2000).
    JPEG 75 and JPEG 90 reach 1/10 each at 2000 steps (0/10 before). D0 stays 0/10.
    Cost: about 22 to 24 minutes per image for the last 1000 steps.
  - Incident: the first resume in a new session re-crafted images 1 and 2 of the 500-step
    stage, because the stage script pulled job files without the stored images (fixed in
    112b0ba). The Drive copy of `pilot_jpeg50_s500` now holds re-crafted pixels for those two
    images (loss 2.43 to 2.37, 1.30 to 1.38; GPU runs are not bit-reproducible). The original
    500-step result (4/10, median 1.87) is in the local `results/runs/pilot_jpeg50_s500` and in
    the earlier commit f9bed45. The 1000-step stage continues from the Drive copy, so it is a
    valid 500+500 continuation of those images, but its 500-step reference median is 1.92.

- Screen run 1 of 6, `screen_dz_ll_e16` (lossless Dangerzone adapter, 16/255, 500 steps, 50 images),
  started 2026-10-12 09:34 UTC on Colab: about 755 s per image, so about 10.5 hours. First
  image loss 6.88 to 0.37 on the surrogate. Runs after it: `screen_jpeg50_e16`, `screen_dz_e16`,
  then the three 8/255 runs, each one Colab session with `SCREEN_ONLY` set.
  - Lost (2026-10-12): that run reached 20 of 50 images (last seen 13:51 UTC) and was never copied
    to Drive. Cause: the notebook's shell autosync never ran, because Colab's `/bin/sh` is dash
    and rejects `exec -a`; with no browser tab open, Colab then released the runtime. No screen
    result exists. Fixed in c644c6c: the stage script copies every run directory to Drive every
    2 minutes and logs `SYNC <run>: adv local N, on Drive M`. Run 1 restarts from image 1.
  - Run 1 finished (2026-10-26): 50/50 attacks, 200/200 defense rows, 0 failures. Through the
    standard defenses D0 7/50, JPEG 90/75/50 0/50. Real Dangerzone (lossless adapter) sanitize
    done locally: 50 new, 0 failed, uploaded to Drive as `dz_ll/`. Next Colab session:
    `screen_eval,screen_dz` for run 1, then run 2 (`screen_jpeg50_e16`).
  - Run 1 scored on real Dangerzone (2026-10-27, `screen_dz`, exploratory): adaptive through the
    lossless adapter succeeds on 40/50 images (80%, 95% CI 66.3 to 90.0%) against 2/50 for the
    non-adaptive attack (4%, CI 0.5 to 13.7%); paired difference 76 points (CI 60.7 to 84.9%),
    38 discordant pairs one way and 0 the other, exact McNemar p 7e-12 (single-test family).
    The same images give D0 7/50 and JPEG 90/75/50 0/50, so this attack works on Dangerzone and
    does not transfer to JPEG. Replicates the 8/10 pilot at 50 images over 20 classes. The
    result is for the lossless adapter at 16/255 and 500 steps and says nothing about the legacy
    adapter. Output in `results/screen/` (not versioned).
  - Defect: `screen_eval` pulled run 1 without the stored images, so the first
    `defended_loss_dangerzone_ll.json` had 0 adaptive entries. Fixed (pull_npy, pushed) and rerun.
  - Run 2 `screen_jpeg50_e16` finished (2026-10-27, after 4 launches): 50/50 attacks, 200/200
    defense rows. Adaptive JPEG 50 at 500 steps succeeds through real JPEG 50 on 12/50 (24%, CI
    13.1 to 38.2%) against 0/50 non-adaptive (paired difference 24 points, CI 12 to 37%, 12
    discordant one way, 0 the other, Holm-adjusted p 5e-4). JPEG 75/90 3/50 each, D0 2/50.
    JPEG 50 is not robust to this attacker; 24% is a lower bound, since the 10-image pilot rose
    from 4/10 at 500 steps to 7/10 at 2000.
  - Gate G3 (defended loss, scored with the fixed stage): adaptive below non-adaptive on 50/50
    images for both runs. Median defended loss: lossless Dangerzone surrogate 0.40 vs 4.83;
    JPEG 50 3.0 vs 7.6.
  - Exploratory comparison, lossless Dangerzone vs JPEG 50, each attacked through its own defense
    at the same 500 steps: 40/50 vs 12/50, difference 56 points (CI 39 to 68%), Holm p 1e-7.
    Read with care: the JPEG 50 attack had not converged at 500 steps and the Dangerzone surrogate
    is fitted, so the comparison measures how far each attack got at equal effort. It does not say
    Dangerzone is weaker than JPEG at convergence, and it does not support CDR over JPEG.
  - Run 3 `screen_dz_e16` (legacy Dangerzone adapter, 16/255, 500 steps) attack finished (2026-10-28,
    2 launches): 50/50 attacks, 200/200 standard-defense rows. Real Dangerzone sanitize done locally
    with the legacy embedding (`--embed jpeg`): 50 new, 0 failed, uploaded to Drive as `dz/` (101
    files).
  - Run 3 scored (2026-10-28). Real Dangerzone with the legacy adapter (embeds a JPEG 75): adaptive
    21/50 (42%, CI 28.2 to 56.8%), non-adaptive 0/50; paired diff 42 points (CI 27.5 to 55.8%),
    21 vs 0 discordant, Holm p about 3e-6. G3 passes (50/50 images, medians 1.12 vs 7.45). Same
    attacker and budget on the lossless adapter reached 40/50, so the JPEG 75 stage in the legacy
    adapter roughly halves attack success at 500 steps. Exploratory legacy Dangerzone vs JPEG 50
    (adaptive, equal 500 steps): 21/50 vs 12/50, diff 18 points (CI 5.8 to 29.5%), 10 vs 1
    discordant, Holm p about 0.012. The JPEG 50 attack is unconverged and the Dangerzone
    surrogate is fitted, so this does not rank the defenses. Lossless and legacy stay separate.
  - Next: the three 8/255 runs (about 11 GPU hours each), starting with `screen_dz_ll_e08`.
  - Run 4 `screen_dz_ll_e08` (lossless adapter, 8/255, 500 steps) attack finished (3 launches): 50/50
    attacks, 200/200 standard-defense rows. Local lossless sanitize: 50 new, 0 failed, uploaded as
    `dz_ll/` (101 files).
  - Run 4 scored (2026-10-29), lossless adapter, 8/255, 500 steps, exploratory: through real
    Dangerzone adaptive 13/50 (26%, CI 14.6 to 40.3%) vs non-adaptive 1/50 (2%); paired diff 24
    points (CI 10.2 to 37.8%), 13 vs 1 discordant, Holm p about 0.004. G3 passes (50/50, medians
    1.74 vs 5.46). Transfer to JPEG 50/75/90 is 0/50. Success at 8/255 (26%) is about a third of
    16/255 (80%) for the same attacker and budget. Undefended D0 reaches 6/50 under the adaptive
    images and 13/50 under the non-adaptive ones at 8/255.
  - Next: `screen_jpeg50_e08` attack.
  - Run 5 `screen_jpeg50_e08` attack, launch 4 (2026-10-29): watched from 10:30. About 12.3 minutes per
    image, 45/50 attacked on Drive when the runtime stopped at about 19:50 (9 h 20 min after start,
    no error before it; the cell 6 copy and `phase2_last.log` did not run). The in-script sync had
    kept Drive current, so nothing was lost. Likely cause: Colab's per-session runtime cap, since
    the attack itself ran steadily. The same settings finish the last 5 images (about 1 h).
  - Run 5 attack finished (launch 4 resumed the last 7 images, 50/50, 200/200 rows). Next session: `screen_eval` for run 5 (JPEG 50 needs no sanitize), then the attack for `screen_dz_e08`.
  - Run 5 scored (2026-10-29), JPEG 50 adaptive, 8/255, 500 steps, exploratory: through real JPEG 50
    adaptive 6/50 (12%, CI 4.5 to 24.3%) vs non-adaptive 0/50; paired diff 12 points (CI 2.4 to
    23.8%), 6 vs 0 discordant, Holm p 0.0625 (not below 0.05 in the family of 5). G3 passes (50/50,
    medians 4.64 vs 7.79). Exploratory lossless Dangerzone vs JPEG 50 at 8/255 (adaptive, equal
    steps): 13/50 vs 6/50, diff 14 points (CI 0.1 to 27.8%), 10 vs 3 discordant, Holm p 0.09. Both
    attacks are unconverged at 500 steps, so neither number is a ceiling.
  - Next: `screen_dz_e08` attack (last screen run), then local legacy sanitize and scoring.
  - Run 6 `screen_dz_e08` (legacy adapter, 8/255, 500 steps) attack finished (3 launches): 50/50
    attacks, 200/200 rows. Local legacy sanitize (`--embed jpeg`): 50 new, 0 failed, uploaded as
    `dz/` (101 files). Next Colab session: `screen_eval,screen_dz` for run 6, the last screen run.
  - Run 6 scored and screen complete (2026-10-30). Legacy Dangerzone 8/255: adaptive 7/50 (14%, CI
    5.8 to 26.7%) vs 0/50; diff 14 points, Holm p 0.063; G3 50/50 (medians 3.11 vs 7.61). All six
    runs scored, gates written to `results/screen/gates/`, report in `docs/phase2_screen_report.md`.
  - Confirmatory stage started (2026-10-30), by the user's choice of 500 steps per attack condition
    (about 40 GPU hours each). Runs follow the registered family: JPEG 50 and lossless Dangerzone
    at 16/255 and 8/255 on the full 200 images (`conf_dz_ll_e16`, `conf_jpeg50_e16`,
    `conf_dz_ll_e08`, `conf_jpeg50_e08`, in that order). The legacy adapter is not in the registered
    family and is not rerun at N=200. Same attack and seed as the screen, fresh run directories, so
    the screen images are attacked again and the screen stays a separate exploratory record. Colab
    stages `conf`, `conf_eval`, `conf_dz` added (dry-run checked). About 4 sessions per run, 16
    sessions in total. Reporting limits: attacks stay unconverged at 500 steps (screen S2 proxy), so
    rates are lower bounds and a null at N=200 would not show robustness.
  - `conf_dz_ll_e16` attack finished (9 launches, 200/200 images, 800/800 standard rows). Local
    lossless sanitize: 200 new, 0 failed, uploaded as `dz_ll/` (401 files). The Colab scoring stages
    now skip runs whose attack is incomplete or already scored, so one session can score this run
    (`conf_eval,conf_dz`) and then start the `conf_jpeg50_e16` attack (`conf`). The rclone login
    expired once and was reconnected by the user.
  - `conf_jpeg50_e16` attack finished (11 launches, 200/200 images, 800/800 rows). Real JPEG 50
    success under the adaptive attack: 42/200 (21%), JPEG 75 10/200, JPEG 90 12/200, D0 11/200
    (descriptive; the paired test against `full_200` waits for the final analysis). The screen
    gave 12/50 (24%). Notebook now scores it (`conf_eval`) and starts `conf_dz_ll_e08` (`conf`).
  - `conf_dz_ll_e08` attack finished (9 launches, 200/200 images, 800/800 rows). Local lossless
    sanitize: 200 new, 0 failed, uploaded as `dz_ll/` (401 files). Standard rows: D0 17/200,
    JPEG 90/75/50 0/200 (descriptive). Notebook now scores it through real Dangerzone
    (`conf_eval,conf_dz`) and starts `conf_jpeg50_e08` (`conf`).
  - `conf_dz_ll_e08` scored through real Dangerzone (lossless adapter): 58/200 (29%).
    `conf_jpeg50_e08` attack finished (11 launches, 200/200 images): JPEG 50 18/200 (9%),
    JPEG 75 3/200, JPEG 90 12/200, D0 11/200. All four confirmatory attacks are complete. The
    notebook now runs `conf_eval` only, to score the defended loss and G3 for the last run.
  - Confirmatory analysis (`scripts/analyze_confirmatory.py`, six tests, Holm, N=200 paired,
    oblivious condition from `controls_v1`). Adaptive minus oblivious through the real defense:
    JPEG 50 +9.0 points at 8/255 (18 vs 0 discordant, Holm p 8e-6) and +21.0 at 16/255
    (42 vs 0, p 1e-12); Dangerzone (lossless adapter) +28.5 at 8/255 (57 vs 0, p 6e-17) and
    +75.0 at 16/255 (150 vs 0, p 8e-45). Dangerzone minus JPEG 50 under adaptive attack:
    +20.0 at 8/255 (43 vs 3, p 9e-10), +55.5 at 16/255 (113 vs 2, p 2e-30). All six reject
    at the family level and the intervals exclude the 0.15 effect except the 8/255 JPEG 50
    adaptivity effect, whose interval (+5.3 to +13.8) lies below it. Direction: an adaptive
    attacker reaches higher success against Dangerzone than against JPEG 50 at equal steps.
    Caveats: 500 steps unconverged, the Dangerzone attack uses a fitted surrogate and the JPEG
    attack a differentiable JPEG, so the two attacks are not equally strong by construction.
  - Confirmatory gates (`results/confirmatory/gates/<run>.json`, not versioned). All four runs:
    G1 pass (200 jobs), G3 pass (adaptive loss below oblivious on 200/200 images), G4 pass (0 failed
    rows, all inside the ball), G5 fail as recorded in the pilot (96.8%), G5a and G5b pass. G2 passes
    for the Dangerzone surrogate (48.9 and 48.1 dB held out) and is not evaluated for the JPEG runs
    (no fitted surrogate report; the JPEG model is analytic). Median defended loss after the attack:
    Dangerzone 0.43 (16/255) and 1.63 (8/255); JPEG 50 2.70 (16/255) and 4.46 (8/255), against
    oblivious medians of 5.0 to 7.7. The JPEG 50 attack ends at higher loss than the Dangerzone
    attack, which fits unconverged optimization and weakens the defense comparison. No more Colab
    sessions are needed for the confirmatory stage.
  - Paper draft written: `docs/paper/paper.tex` and `paper.pdf` (7 pages), figures from
    `scripts/make_paper_figures.py` (`docs/paper/figures/`). Content: six registered tests, transfer
    counts, convergence and gates, the exploratory legacy-adapter screen, limitations (unconverged
    attacks, 500 vs 200 steps between conditions, unequal attack strength, one model and one CDR
    tool) and a deviation appendix. Not yet done: Qwen2-VL-2B replication, typographic family,
    500-step non-adaptive control, Phase 1 report erratum, slides.
  - Note: `scripts/check_gates.py` rebuilds the derived tables when a run directory lacks defense
    jobs and emptied the local `defense_results.jsonl` of the pulled runs. Drive copies were intact
    and were pulled again. Do not run it on a partial local copy without re-pulling afterwards.

## Pending

- Screen step budget: the JPEG 50 stop point is 2000, so the 500 cap binds (plan section 4). The screen reports at 500 steps, where the pilot JPEG 50 attack had not converged. A 500-step attack takes about 14 minutes per image, so one 50-image run is about 11.5 GPU hours.
- Screen runs in priority order (stage `screen`), local Dangerzone sanitize, stage `screen_dz`.
- Screen analysis, figures, report; Phase 1 report erratum for the 39 rows.

## Blockers

None.

## Phase 3 (internal validity, started 2026-11-12)

Plan, pre-specified rules and GPU estimates: `docs/phase3_plan.md`. Review feedback accepted; the
equal-budget control comes before the second VLM.

- Done without GPU: exact-match success metric (`src/evaluation/labels.py`, `configs/label_map.json`,
  `scripts/rescore_predictions.py`; 53 historical successes lost under exact match across all runs, 0
  rows disagree with the stored flags); corrected confirmatory tests (`scripts/analyze_confirmatory.py
  --metric exact`: all six still reject, Dangerzone 16/255 effect +71.5 points instead of +75.0); clean
  accuracy against ground truth (68.5% accepted-set, 12.5% exact class name, unchanged by JPEG 50 or
  lossless Dangerzone); independent statistics tests (24 checks); G5 provenance
  (`docs/provenance/g5_provenance.md`: for 39 of 39 differing rows the adversarial array was written after
  its D0 job, for 560 of 561 agreeing rows before it); read-only analysis guard (`ensure_derived`, the
  checksum tool and `docs/provenance/raw_checksums.json`); surrogate directional check (median cosine 0.993
  at 16/255 and 0.977 at 8/255 against 0.78 for identity).
- Continuation check ran and failed (2026-11-13, see the plan section 1.2 outcome), so the control uses
  fresh 500-step attacks instead: runs `obl500s_e16` (19 launches) and `obl500s_e08` (11 launches),
  stage `obl_scratch`. Both finished 2026-11-20: 200/200 attacks, 800/800 standard-defense rows
  (D0, JPEG 90/75/50), 0 failures. Exact-match counts for the control, N=200 per defense:
  D0 167/200 at 16/255 and 68/200 at 8/255 (against 104 and 52 for the 200-step control), JPEG 50 0/200
  and 0/200, JPEG 75 0/200 and 0/200, JPEG 90 2/200 and 1/200. The stored `target_success` flag in the
  new runs is still the substring tier; the exact metric is applied at analysis time, as before.
- `analyze_confirmatory.py --controls` now takes comma-separated run dirs, so the same script runs the
  matched-budget primary (obl500s runs) and the 200-step secondary (controls_v1). Preview with the JPEG
  legs only (`results/confirmatory_matched_preview`): adaptive vs oblivious at equal 500 steps through
  JPEG 50 is +21.0 points at 16/255 (42 vs 0 discordant, Holm p 1.4e-12) and +8.5 at 8/255
  (17 vs 0, p 1.5e-05); both reject. The 500-step oblivious attack reaches 83.5% undefended at 16/255,
  so the gap through JPEG 50 is knowledge of the defense, not attack strength. The Dangerzone legs and
  the full six-test Holm family wait for the `obl_dz` scoring session.
- Local lossless sanitize of both control runs done (2026-11-20): `obl500s_e16` 200 new, 0 failed;
  `obl500s_e08` 200 new, 0 failed (18 minutes). Both `dz_ll/` dirs uploaded to Drive (401 files each,
  counts verified). The notebook is set to `obl_dz` and pushed (2a6cfdd); one Colab session scores both
  runs through real Dangerzone (about 400 generations per run). After it: pull, rerun
  `analyze_confirmatory.py` with `--controls obl500s_e16,obl500s_e08 --out results/confirmatory_matched`
  for the full six-test family, which replaces the H1 claim in the paper.
- `obl_dz` scoring session done (2026-11-20): both runs 200/200 dangerzone_ll rows, 0 failures
  (`defense_results.jsonl` now 1000 rows per run, local and Drive md5 equal). The 500-step oblivious
  attack through real lossless Dangerzone succeeds on 1/200 at both budgets (exact and substring).
- **Matched-budget primary analysis complete** (`results/confirmatory_matched`, exact metric, N=200
  paired, Holm over the six tests, nothing skipped). Adaptive vs oblivious at equal 500 steps through
  the real defense: JPEG 50 +8.5 points at 8/255 (17 vs 0, p 1.5e-05) and +21.0 at 16/255
  (42 vs 0, p 1.4e-12); lossless Dangerzone +27.5 at 8/255 (56 vs 1, p 2.2e-16) and +72.5 at 16/255
  (146 vs 1, p 2.7e-43). Dangerzone minus JPEG 50 under adaptive attack: +19.5 at 8/255 and +52.0 at
  16/255. All six reject. Caveat carried over: the 8/255 JPEG adaptivity effect is significant but its
  interval (+4.9 to +13.2) lies below the 15-point minimum effect of interest; the other five exceed
  it. This replaces the H1 claim based on the 200-step control, which stays as the secondary analysis
  (`results/confirmatory`). The H1 conclusion is unchanged by the budget match: the oblivious attacker
  reaches 83.5% undefended at 16/255 and still 0/200 through JPEG 50 and 1/200 through Dangerzone.
- Section 2 (convergence) implemented (2026-11-21), all rules fixed before the first run
  (plan section 2 has the parameters). `configs/conv_100.json` and `conv_25.json`
  (`scripts/make_conv_manifests.py`, rng 4321). PGD stores checkpoints every 100 steps with
  cumulative labels and supports the momentum+step-decay variant (`src/attacks/targeted_pgd.py`,
  `--checkpoint-every/--momentum/--step-decay/--attack-seed` in `scripts/run_experiment.py`).
  Stages `conv` (500 then 1000 more steps from the confirmatory arrays, JPEG 50 attack first),
  `conv_eval` (every checkpoint through real JPEG 50), `conv_probe` (two fresh seeds plus the
  variant, 25 images), `conv_dz` (coarse Dangerzone grid 1000/1500/2000 after a local sanitize).
  `scripts/score_checkpoints.py`, `scripts/analyze_convergence.py` (final-iterate vs best-so-far,
  lost successes, the 15-point decision rule, probe arms). 186 tests pass. The notebook is set to
  `conv_eval,conv,conv_probe`; about 150 GPU hours, about 33 sessions. The operator runs the same
  notebook repeatedly; `conv_dz` is queued later, after the local sanitize of the completed runs.
- Convergence, first result (2026-11-29, `results/convergence`, exact metric, 100 images, 16/255, JPEG 50 attack
  scored through real JPEG 50): final-iterate success 21/100 at 500 steps, 27/100 at 1000, 37/100 at 2000;
  best-so-far 21, 35, 46. The pre-specified rule fires (2000 vs 500 is +16 points against the 15-point MEI),
  so for JPEG 50 the 500-step budget is not adequate for a ranking claim; the paper must say
  "final-iterate rate at this budget". Successes are also lost along the grid (best-so-far exceeds
  final-iterate). Still missing: checkpoint scoring (`conv_eval`, `ckpt_results.jsonl` is empty on Drive although
  1000 checkpoint files are stored), the Dangerzone arm (`conv_dangerzone_ll_e16_s1000` 30/100 attacked) and
  the three probe arms. Resumed-continuation caveat of plan section 2 applies.
- Final paper drafted (2026-11-30): `docs/paper/paper-final.tex` (matched-budget, exact-match). `docs/PROGRESS.md` entry above that says Dangerzone convergence is 30/100 is stale: `results/convergence` has only the Dangerzone 500-step point (75/100).
- Colab convergence session done, results pulled 2026-12-08 (`results/convergence` regenerated). JPEG 50 grid unchanged
  (final iterate 21/27/37%, best-so-far 21/35/46%). Probe arms now scored on the 25-image subset at 16/255 (same images:
  confirmatory 3/25): restart seed 1235 2/25, restart seed 1236 5/25, momentum 0.9 + linear step decay 12/25 (48%). The
  optimizer variant reaches 48% at the same 500 steps, so the constant-step sign update is far from the strongest attack.
  Dangerzone arm: 100 attacks each at s1000 and s2000 done, but not yet scored through real Dangerzone. Local lossless
  sanitize done (s1000: step 1000; s2000: steps 1500 and 2000; 0 failed, dz_ll dirs on Drive, file counts 302 and 402
  equal local). Notebook set to `conv_dz`; next Colab session scores them, then rerun `analyze_convergence.py`.
- conv_dz Colab session (2026-12-08) crashed before scoring: `score_checkpoints.py` read `cfg["dataset"]` but the saved run config nests it under `experiment` (KeyError, both runs, nothing scored, no GPU time used). Fixed (`cfg.get("experiment", cfg)`), 186 tests pass, sid/PNG matching checked locally (100 jobs, 200 PNGs, 200 matched). Notebook still `conv_dz`; the operator runs it again with no changes.
- Second conv_dz session (2026-12-08) also scored nothing: `score_checkpoints.py` lacked `import numpy as np` (NameError, 100 + 200 error records written to Drive `jobs/ckpt_score`, no GPU work lost). Fixed; error records are now retried instead of skipped, and the notebook stage counts only error-free records. Verified end to end locally with a stub model on a copy of the s1000 run (100 jobs, 0 failed). Notebook still `conv_dz`; run it again unchanged.
- Dangerzone convergence scored (2026-12-08, third conv_dz session, run by the agent through the Colab MCP; commit 1d81847 code, 300 checkpoints, 0 failed). Final iterate 75/84/87/91%, best-so-far 75/93/97/98% at 500/1000/1500/2000 steps (100 images, 16/255, exact match); 9, 8 and 6 successes lost between consecutive checkpoints. The 15-point rule fires for both defenses (+16 each). Paired Dangerzone minus JPEG 50: +54 [+43,+65], +57 [+46,+67], +54 [+43,+65] points at 500/1000/2000 (`scripts/convergence_paired.py`, `results/convergence/paired_dz_minus_jpeg.json`). The gap did not move with the budget; it is still a comparison of unequal attacks, so no ranking. Paper-final updated (abstract, Sec. 7.5 with Table 4 and Fig. 6 for both defenses, discussion, limitations, future work, conclusion), 17 pages, no LaTeX warnings. Open: the momentum + step-decay attack has only been run on JPEG 50 (12/25 vs 3/25).
- Equal-strength arm registered and implemented (2026-12-08, `docs/phase3_plan.md` 2b, written before any run): momentum 0.9 + linear step decay, 500 steps, 16/255, applied to both defenses on the 100-image subset (JPEG 50 first 25 reused from `conv_jpeg50_e16_mom`). New `configs/conv_75.json`, stages `strong` / `strong_dz` in `scripts/colab_phase2.py`, `scripts/analyze_strong.py` (registered decision rule, partial results flagged), tests (189 pass). Cost about 36 GPU hours, about 8 sessions. Notebook set to `strong`; not launched yet, waiting for go because of the GPU cost. After the first Dangerzone-25 run finishes, its 25 final images need a local lossless sanitize (stage `strong_dz`).
- Independent review received (2026-12-08, `docs/paper/independent_review_2026-12.md`): number audit found no mismatch; verdict workshop level as written. Done without GPU: class-level analysis (`scripts/analyze_clustered.py`, `results/clustered`): 5 of 6 comparisons hold with classes as the unit, JPEG 50 at 8/255 does not (4 of 20 classes, sign p 0.12); paper abstract, statistics, Experiment 2, Table 4, limitations and deviation log updated, "pre-registered" changed to "pre-specified" with the amendments listed, floor p-values shown as p < 1e-6; registration deviation log extended. Still open (ranked by the review): equal-strength converged attacks (registered 2b, waiting for GPU go), adapter-only and plain-resample controls, randomized targets, transform-robust (EOT) baseline, second VLM or precision, repeated-scoring noise floor, surrogate refit off the evaluation images.

## 2026-12-10 Equal-strength arm complete (registered in docs/phase3_plan.md 2b)
Momentum 0.9 + linear step decay, 500 steps, 16/255, 100 images, both defenses attacked through their own surrogate, scored through the real defense. JPEG 50 48/100 (constant step 21/100, +27 pts, p=1.4e-5). Dangerzone 98/100 (constant step 75/100, +23 pts, p=2.4e-7). Paired DZ minus JPEG 50 +50 pts, bootstrap CI [+40,+60], only-DZ 50, only-JPEG 0, exact McNemar p=1.8e-15. Registered rule (a) fires: ordering stated with caveats (differently built attacks, not converged, one seed, 20 classes with one target each, no class-level test on this arm). Output: results/strong/strong.json. Paper sec 7.5, discussion, limitations, future work and abstract updated. Colab runtime released.

## 2026-12-11 Adapter-only arm complete (registered in docs/phase3_plan.md 3b)
Equal-strength attack (momentum 0.9, decaying step, 500 steps, 16/255, 100 images) through a fitted surrogate of the Dangerzone adapter WITHOUT Dangerzone (held-out PSNR 50.1/51.5 dB, gate 40), scored through the real adapter pipeline. Adapter-only 98/100, Dangerzone 98/100, no discordant image (paired diff 0, CI [0,0], p=1); adapter-only minus JPEG 50 +50 pts [+40,+60]. Rule (b): no benefit beyond the adapter shown (ceiling caveat: both 98%). Adversarial images differ between arms (distinct hashes). Output results/adapter/adapter.json via scripts/analyze_adapter.py. Paper: new Adapter-only paragraph in 7.5, limitations, future work, abstract; title changed to name the Dangerzone image pipeline. Colab runtime released. Remaining reviewer items (plain resample, randomized targets, EOT, second VLM) not started.

## 2026-12-13 Plain-resample arm complete (registered in docs/phase3_plan.md 3c)

The 100-image, 16/255 attack used the same momentum and step schedule as the equal-strength
arms. Its fitted surrogate passed the 40 dB gate (held-out PSNR 56.1 dB clean, 53.6 dB
adversarial). The run finished 100 attacks and 400 defense evaluations with zero failures,
and Colab released its T4. Exact-match success through real resampling was 97/100, against
98/100 for adapter-only and Dangerzone and 48/100 for JPEG 50. Paired resample-only minus
adapter-only: -1 point, 95% bootstrap interval [-5, +2], one and two discordant images,
exact McNemar p=1. Paired resample-only minus JPEG 50: +49 points, interval [+39, +59],
51 and two discordant images, p=3.2e-13. Registered rule (b) applies against the adapter;
rule (c) applies against JPEG 50. Plain resampling reaches the same near-ceiling rate
without the PDF path under this attack. Separate gradient approximations and the ceiling
limit attribution of the JPEG gap. The raw run is `results/runs/strong_rs_e16`; the analysis
is `results/resample/resample.json` from `scripts/analyze_resample.py`. The paper and
evidence traceability were updated. The full raw run was copied from Drive and added to
the checksum ledger (22 recorded runs); all 194 local tests pass. Remaining review work
includes randomized targets,
an attack below the ceiling, an EOT baseline, a second VLM and a repeated-scoring noise floor.

## 2026-12-13 Presentation and Qwen2-VL preflight

The main Beamer deck now reflects the final LLaVA paper, including the paired
matched-budget rates, class-level caveat, attack convergence and resampling
controls. `make slides` builds its 11-page PDF. The second-model path is pinned
to Qwen2-VL-2B-Instruct revision `1860c46f12b7449d0f5b426a7474ab715342bc65`.
Its differentiable 336-pixel preprocessing matched the official processor's
patch tensor exactly in a local test. A two-image T4 preflight completed two
attacks and four real-defense evaluations with no failure. A fixed 20-image
JPEG 50 calibration is running to choose the second-model attack budget.

## 2026-12-13 Qwen2-VL calibration complete
20 images, JPEG 50, 500 steps, 16/255, momentum plus decaying step, 100-step checkpoints, 0 failures. Block mean target loss 6.70, 4.13, 2.58, 1.43, 0.47 (last 100 steps 67% below the previous 100). Exact success 6, 10, 12, 19, 17 of 20 at steps 100 to 500 (best-so-far 19 from step 400). Registered stability rule not met, so the second-model budget must be extended or its rate labelled budget-limited (phase3_plan section 5). Colab runtime released by the notebook; the stage log is now copied to Drive every minute.

## 2026-12-13 Qwen2-VL extended calibration (1000 steps)
20 images, JPEG 50, 16/255, 1000 steps, 0 failures. Exact success 6, 7, 13, 13, 14, 18, 19, 19, 18, 19 of 20 at steps 100 to 1000 (best-so-far 19 from step 600, +0 from 900 to 1000). Last-block loss 0.022, 77% below the previous block, so the registered loss criterion is not met (it cannot be under a schedule that decays to zero). Rule left unchanged; Qwen reported as exploratory and budget-limited, second-model comparison not run.

## 2026-12-14 Randomized-target arm and noise floor
Randomized targets, 40 images, 16/255 equal-strength: JPEG 50 23/40, Dangerzone 40/40, paired +42.5 points [27.5, 57.5], rule (a) met. Noise floor: 0 of 75 flips in all pairings, upper bound 4.8%. Paper section 4b, limitations, abstract, deviation list and checklist updated. One Dangerzone sanitize timed out once and was rerun.
