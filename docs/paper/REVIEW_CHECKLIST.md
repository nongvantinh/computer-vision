# Review checklist for paper-final (2026-11-30)

Done by the author of the revision. No independent human reviewer has read it.

## Scientific review
- [x] Matched-budget numbers match `results/confirmatory_matched`.
- [x] Statistical significance and practical significance separated (8/255 JPEG effect below the 15-point MEI).
- [x] No ranking claim; H2 tied to unequal attack strength and the convergence result (both defenses still rising; stronger optimizer run on JPEG 50 only).
- [x] Novelty stated as "we found no", search non-exhaustive.
- [x] Dangerzone's malware function stated as untested.
- [x] Dangerzone convergence reported only as measured (75/84/87/91% final iterate at 500/1000/1500/2000, rule fires); gap to JPEG 50 stated as paired and not as a ranking; probes labelled exploratory (25 images, single runs).
- [x] Loss tail statistics recomputed from raw attack jobs (values in the paper changed accordingly). G5 and PSNR confirmed in repository provenance documents.
- [ ] Not re-derived: defended-loss medians and compute hours (repository documents only).
- [ ] Not run: new experiments. The paper reports the existing results only.

## Language review
- Written in plain academic English; dash and "not X but Y" patterns avoided. A full reader pass by a second person is still advisable.

## References (checked online this session)
- Verified on an official or registry page: Athalye (PMLR), Tramèr (NeurIPS), Carlini 2019 (arXiv), Radford (PMLR), Deng, Qi, Newcombe, Clopper, McNemar (Crossref), Das (arXiv, ACM pages and DOI from search results), Dziugaite, Räber, Zhang (arXiv).
- Partly verified: Madry, Guo, Szegedy, Goodfellow (ICLR venue taken from arXiv comments or task description; OpenReview was not reachable); Holm 1979 (volume and pages from search snippets, no primary page); Dettmers (NeurIPS page seen, NF4 claim not checked on it); Belkind (arXiv only, first names from a summary).
- LLaVA-1.5 pages: fetched the CVF page directly (26296 to 26306, matches the paper). Crossref for the IEEE DOI lists 26286 to 26296; the CVF proceedings page is followed.
- Madry confirmed as ICLR'18 from the arXiv record. Holm 1979 is not in Crossref; its details are standard but were not seen on a primary page.
- The Dangerzone version used is 0.11.0. The latest release is 0.11.1 (2026-10-22).
- Raber et al. is a workshop paper. Zhang et al. cites "ICML 2026" per arXiv comments only.
- Candidates not cited because author lists were not verified: DiffCAP (TMLR 2026), F3 (ACM MM 2025), a directional-bias test-time defense (ICLR 2026).

## LaTeX build and rendering
- `latexmk -xelatex paper-final.tex`: builds, 15 pages, no undefined citations or references, no overfull boxes after the final fix.
- Every page was rendered to PNG and viewed at low and high resolution. Figures 2, 4 and 6 and the example figure were fixed after the first render.
- No TODO or placeholder text remains.

## Final validation
- Abstract, Introduction, Results and Conclusion use the same numbers.
- `paper.tex`/`paper.pdf` are unchanged.
- [x] References verified against primary pages on 2026-12-08 (`docs/paper/literature_verification.md`); safm49 and zhang2026tokencompression corrected, 23 verified entries added; two items still rest on secondary pages (Holm issue number, Szegedy/Goodfellow venue) and the LLaVA page range differs between Crossref and CVF.
- [x] Related work states prior art plainly: BPDA and differentiable JPEG attacks on JPEG defenses already exist (Athalye, Shin and Song, Reich), targeted LLaVA hijacking exists (Bailey, Zhao); the contribution is scoped to a deployed sanitization tool used as a preprocessor.
- [x] Adapter-only and plain-resample controls completed on the same 100 images. The latter reached 97/100 through real resampling, against 98/100 for the adapter; its paired interval against the adapter is [-5, +2] points.
- [x] Randomized targets (40 images, plan 3d): Dangerzone 40/40, JPEG 50 23/40, paired +42.5 points, interval [27.5, 57.5]; rule a met. Repeated-scoring noise floor (plan 3e): 0 of 75 flips in every pairing, upper 95% bound 4.8%. Qwen2-VL calibrated (1000 steps, 19/20 plateau) but loss rule unmet; reported as exploratory, no second-VLM comparison.
- [ ] Open (independent review, not done): converged attacks, a transform-robust (EOT) baseline, a full second-VLM comparison, and a surrogate refit away from the evaluation images. All four are listed as limitations or future work in the paper.
