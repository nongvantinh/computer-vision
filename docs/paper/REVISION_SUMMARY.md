# Revision summary: paper-final (2026-11-30)

`paper.tex` and `paper.pdf` are unchanged. The new manuscript is `paper-final.tex` / `paper-final.pdf` (15 pages, references in `references.bib`).

## What was rewritten
- Whole manuscript restructured: Introduction with contributions, Related Work with a research gap, Problem Formulation and Threat Model (with equations), Evaluation Framework, Implementation (existing vs implemented), Experimental Setup, six experiments (question, design, observation, interpretation, limit), Issues Found, Discussion, Limitations, Future Work, Conclusion, six appendices.
- Abstract rewritten around the matched-budget results.
- Reference list rebuilt from verified records (see REVIEW_CHECKLIST.md).

## Numbers that changed against `paper.tex`
| Quantity | Old | New | Reason |
|---|---|---|---|
| Unaware budget | 200 steps | 500 steps (fresh runs `obl500s_*`) | matched-budget control |
| Success metric | substring | exact normalized match | 53 historical successes were not exact |
| JPEG 50 aware 8/255 | 18 (9%) | 17 (8.5%) | metric |
| Dangerzone aware 8/255 | 58 (29%) | 56 (28%) | metric |
| Dangerzone aware 16/255 | 153 (76.5%) | 146 (73%) | metric |
| Dangerzone unaware 16/255 | 3 (1.5%) | 1 (0.5%) | budget and metric |
| Undefended unaware 16/255 | 104 | 167 (83.5%) | budget |
| Dangerzone minus JPEG 50, 16/255 | +55.5 | +52.0 | metric |
| Limitation "no 500-step control" | present | removed (control done) | matched control |

## Conclusions adjusted
- H1 is now a matched-budget claim; its direction is unchanged.
- The 8/255 JPEG effect (+8.5, CI 4.9 to 13.2) is stated as detected but below the 15-point effect.
- H2 is reported as an observation about two attacks, not a ranking, and the convergence result (final iterate 21% to 37% for JPEG 50 and 75% to 91% for Dangerzone from 500 to 2000 steps; paired gap +54/+57/+54 points) is used to explain why.
- Clean accuracy is described as accepted-set accuracy defined post hoc.
- Dangerzone convergence arm added (real Dangerzone scoring of the 1000/1500/2000 checkpoints), plus the three probe arms (two restarts, momentum + step decay on JPEG 50, 25 images). Table 4 and Figure 6 now cover both defenses; the text says the gap did not move with budget but remains a comparison of unequal attacks.
- Novelty statement limited to "we found no evaluation", with the search stated as non-exhaustive.

## Limitations added or sharpened
Stronger optimizer run on JPEG 50 only (25 images, single runs), no equal-strength attacks, rates still rising for both defenses; continuation arms not equivalent to uninterrupted runs; post hoc accepted-answer set; unequal attack approximations; internal registration; scope limited to the tested pipelines.

## New figures and tables
- TikZ: Fig. 1 overview, Fig. 2 defense pipelines, Fig. 3 PGD+BPDA iteration.
- `scripts/make_paper_final_figures.py`: Fig. 4 main results, Fig. 5 paired differences, Fig. 6 convergence (data: `results/confirmatory_matched`, `results/convergence`).
- Reused: loss curves (`scripts/make_paper_figures.py`), example image (`scripts/select_example_image.py`, assets from `slides/presentation/assets`).
- Tables: contribution split, matched results, full six tests, reconciliation with the old draft.

## Update 2026-12-01 (supervisor feedback)
- Section 4.1: purposes and workflows of JPEG 50 and Dangerzone, new Table 1 (comparison), why the lossless adapter matters, and the caveat that lossless refers to the PDF embedding only. Fig. 2 relabelled (lossless PDF embedding, sandbox and rasterization, document reconstruction, image extraction).
- Section 4.2: target-answer objective, worked fish to "Shih-Tzu" example (links to Appendix D), Algorithm 1 (targeted PGD with optional defense approximation), defense-unaware vs defense-aware, BPDA for JPEG (real forward, differentiable backward) and the fitted surrogate for Dangerzone, and the note that a finished perturbation does not guarantee success. Details checked against `src/attacks/targeted_pgd.py` (uniform random start, sign step, projection) and `src/defenses/differentiable.py` (BPDA).
- No results, numbers or conclusions changed. Paper is now 16 pages.
