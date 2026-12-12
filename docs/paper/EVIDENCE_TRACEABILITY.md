# Evidence traceability for paper-final.tex

Status: V = value checked against the raw result file this session; D = taken from a repository document (not re-derived); S = statement about code, checked by reading the file name or script only.

| Claim | Source | Script | Status |
|---|---|---|---|
| Matched rates (0/17/0/42, 1/56/1/146 of 200) and 95% CIs | `results/confirmatory_matched/rates.csv` | `scripts/analyze_confirmatory.py --controls obl500s_e16,obl500s_e08` | V |
| Differences, Newcombe CIs, b/c, Holm p (six tests) | `results/confirmatory_matched/tests.json` | same | V |
| Undefended unaware 68/200 and 167/200 | `docs/PROGRESS.md`, `docs/phase3_plan.md` section 1.3 | scoring of `obl500s_*` | D |
| 200-step undefended 21/52/104 and exact vs substring counts | `results/corrected/exact_match_counts.csv`, `docs/phase3_plan.md` | `scripts/` corrected-metric analysis | V (csv) |
| 53 historical successes lost under exact match | `docs/phase3_plan.md` | | D |
| Cross-defense counts (1/0/0; 12/10/42; 12/3/17; undefended 16, 11) | `results/corrected/exact_match_counts.csv` | | V |
| Convergence 21/27/37% final, 21/35/46% best; rule fires (+16) | `results/convergence/success_by_step.json`, `decision.json` | `scripts/analyze_convergence.py` | V |
| 16 lost successes (8 + 8) | `results/convergence/lost_successes.json` | same | V |
| Dangerzone 75/84/87/91% final, 75/93/97/98% best at 500/1000/1500/2000; rule fires (+16) | `results/convergence/success_by_step.json`, `decision.json`, `results/runs/conv_dangerzone_ll_e16_s{1000,2000}/ckpt_results.jsonl` | `scripts/analyze_convergence.py` | V |
| Dangerzone lost successes 9 + 8 + 6 | `results/convergence/lost_successes.json` | same | V |
| Paired DZ minus JPEG 50: +54 / +57 / +54 points (500/1000/2000), only-DZ 57/59/57, only-JPEG 3/2/3, McNemar p 6e-14 to 2e-15 | `results/convergence/paired_dz_minus_jpeg.json` | `scripts/convergence_paired.py` | V |
| Plain-resample arm: 97/100, adapter and Dangerzone 98/100, JPEG 50 48/100; paired resample minus adapter -1 point (CI -5 to +2, discordant 1/2, p=1); minus JPEG 50 +49 (CI +39 to +59, discordant 51/2, p=3.2e-13) | `results/runs/strong_rs_e16/defense_results.jsonl`, `results/resample/resample.json` | `scripts/analyze_resample.py`; counts and exact p independently recomputed from raw answers | V |
| Probes: restart 2/25 and 5/25, momentum + step decay 12/25, baseline 3/25 | `results/convergence/probes.json` | `scripts/analyze_convergence.py` | V |
| Continuation check failed; U1 vs U2 up to 32/255 | `docs/phase3_plan.md` 1.2, `docs/provenance/continuation_validation.json` | | D |
| Clean accuracy 68.5% (all three), exact 12.5/14.0/13.5, preservation 92.0/93.5 | `results/corrected/clean_task.json` | | V |
| Surrogate cosine 0.993 / 0.977, identity 0.78; PSNR 48.9 / 48.1 dB | `results/surrogate_check/*.json` (both medians read); PSNR 48.9/48.1 dB confirmed in `docs/phase3_plan.md` | `scripts/fit_dangerzone_surrogate.py` | V / D |
| Loss tail drops (21.9, 14.7, 9.2, 2.3%) and final loss (0.41, 1.55, 2.74, 4.53) | `results/runs/conf_*/jobs/attack/*.json` | `scripts/loss_tail_stats.py` | V (recomputed; replaces the old 17.7/13.6/7.8/1.9, whose definition could not be reproduced) |
| Defended-loss medians (0.43 vs 5.0 etc.) | old `paper.tex` | | D (not re-derived) |
| G5 gate 96.8% (581/600), 39 rows, 561/561 | `docs/provenance/g5_provenance.md` | | V |
| 194 tests, checksums for 22 runs | `pytest --collect-only -q`, `pytest -q`, `docs/provenance/raw_checksums.json` | | V |
| Implementation list | `src/`, `scripts/` file names | | S |
| Model ID and 4-bit settings recorded, immutable Hub revision absent | `results/runs/strong_rs_e16/config.json`, `model_info.json`; `src/models/llava.py` | | V |
| Power 0.89 at N=200, discordant 0.3 | `docs/phase2_preregistration.md` | `scripts/power_analysis.py` | D |
| Compute (12 to 15 min per image, ~180 + ~80 GPU hours) | `docs/phase3_plan.md` (about 7 minutes per image per 300 steps), project notes on Colab T4 throughput | | D |
| Example image and rule | `scripts/select_example_image.py` (run, 94 candidates) | same | V |
| Class-level analysis of the six tests: JPEG 50 at 8/255 carried by 4 of 20 classes, sign p 0.12 (Holm 0.12); the other five Holm-adjusted sign p from 4e-3 to 1e-5; class-bootstrap CIs | `results/clustered/clustered.json` | `scripts/analyze_clustered.py` | V |
| Independent review, recomputed numbers matching the paper | `docs/paper/independent_review_2026-12.md` | reviewer agent, raw files | V |
