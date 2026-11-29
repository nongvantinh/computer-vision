# Sources of every number and claim

Status date: 2026-11-29. All values are read from files in this repository. Figures in the PPTX are native charts built from these files by `build_presentation.py`; figures in the Claude artifact were typed from the same files (checked below).

| Claim or figure | Value | Source file | Produced by |
|---|---|---|---|
| Aware vs unaware success, JPEG 50 and Dangerzone, 8 and 16/255 | 8.5%, 28%, 21%, 73% vs 0%, 0.5%, 0%, 0.5% (17, 56, 42, 146 of 200) | `results/confirmatory_matched/rates.csv` | `scripts/analyze_confirmatory.py --controls obl500s_e16,obl500s_e08 --out results/confirmatory_matched` |
| Six paired tests, differences, intervals, Holm p | +8.5, +27.5, +19.5, +21.0, +72.5, +52.0 points | `results/confirmatory_matched/tests.json` | same |
| 500-step unaware attack, no defense | 68/200 (8/255), 167/200 (16/255) | `results/runs/obl500s_e08`, `obl500s_e16` (`defense_results.jsonl`, exact match via `src/evaluation/labels.py`) | `scripts/run_experiment.py`, stage `obl_scratch` |
| Unaware attack through JPEG 50 and Dangerzone | 0/200 and 1/200 at both budgets | same | same |
| Continuation check failed | 1 of 4 images passes | `docs/provenance/continuation_validation.json`, `docs/phase3_plan.md` 1.2 | `scripts/validate_continuation.py` |
| Phase 1 undefended successes | 21, 52, 104 of 200 (4, 8, 16/255) | `results/corrected/exact_match_counts.json`, `docs/phase3_plan.md` | `scripts/rescore_predictions.py` |
| First adapter embeds JPEG 75; 39 rows rescored | n/a | `docs/report/ERRATUM.md`, `docs/provenance/g5_provenance.md` | n/a |
| Convergence, JPEG 50, 100 images, 16/255 | final 21, 27, 37%; best-so-far 21, 35, 46%; rule fires (+16 vs 15) | `results/convergence/success_by_step.csv`, `decision.json` | `scripts/analyze_convergence.py` |
| Clean accuracy and preservation | 68.5% all three; exact class 12.5, 14.0, 13.5%; preservation 100, 92.0, 93.5% | `results/corrected/clean_task.json` (run `conf_dz_ll_e16`) | `scripts/rescore_predictions.py` |
| Surrogate fidelity and direction | 48.9 and 48.1 dB; cosine 0.993 and 0.977; identity 0.78 | `results/surrogate_check/*.json`, `docs/PROGRESS.md` | `scripts/surrogate_directional_check.py` |
| Model, prompt, steps, step size | LLaVA-1.5-7B 4-bit; "What is the main object in this image? Answer with a single lowercase word."; 500 steps, 1/255, random start, seed 1234 | `results/runs/obl500s_e16/config.json`, `src/datasets/imagenet_vqa.py` | n/a |
| Example images | tench, id `n01440764_10342`, 16/255 | `results/runs/obl500s_e16/{adv,dz_ll}`, `results/runs/conf_dz_ll_e16/adv` | `scripts/select_example_image.py`, `scripts/make_presentation_assets.py` |
| Status of unfinished experiments | Dangerzone convergence 30/100; probes not run; checkpoint scoring not done | Drive `results/runs/conv_*` (checked 2026-11-29), `docs/PROGRESS.md` | n/a |

## Old numbers to avoid

`docs/paper/paper.pdf` and the old Beamer deck predate the matched-budget control. They show 200-step controls, the substring metric (for example 9% where the exact value is 8.5%), and 76.5% and 29% where the exact matched values are 73% and 28%.

## Example selection rule

The example image is the first image in sorted order that satisfies: correct clean answer, oblivious 500-step attack gives the target without a defense (exact), fails through lossless Dangerzone, and the aware attack succeeds through lossless Dangerzone. 94 images qualify. It illustrates the attack and is not representative of rates.
