# Review checklist for paper-final (2026-11-30)

Done by the author of the revision. No independent human reviewer has read it.

## Scientific review
- [x] Matched-budget numbers match `results/confirmatory_matched`.
- [x] Statistical significance and practical significance separated (8/255 JPEG effect below the 15-point MEI).
- [x] No ranking claim; H2 tied to unequal attack strength and the convergence result.
- [x] Novelty stated as "we found no", search non-exhaustive.
- [x] Dangerzone's malware function stated as untested.
- [x] Dangerzone convergence not claimed beyond 500 steps.
- [ ] Not independently re-derived: loss statistics, G5 numbers, PSNR, compute hours (taken from the repository documents, see EVIDENCE_TRACEABILITY.md).
- [ ] Not run: new experiments. The paper reports the existing results only.

## Language review
- Written in plain academic English; dash and "not X but Y" patterns avoided. A full reader pass by a second person is still advisable.

## References (checked online this session)
- Verified on an official or registry page: Athalye (PMLR), Tramèr (NeurIPS), Carlini 2019 (arXiv), Radford (PMLR), Deng, Qi, Newcombe, Clopper, McNemar (Crossref), Das (arXiv, ACM pages and DOI from search results), Dziugaite, Räber, Zhang (arXiv).
- Partly verified: Madry, Guo, Szegedy, Goodfellow (ICLR venue taken from arXiv comments or task description; OpenReview was not reachable); Holm 1979 (volume and pages from search snippets, no primary page); Dettmers (NeurIPS page seen, NF4 claim not checked on it); Belkind (arXiv only, first names from a summary).
- LLaVA-1.5 pages: the CVF page gives 26296 to 26306, Crossref for the IEEE DOI gives 26286 to 26296. The paper uses the CVF range; check the CVF "Cite" box before submission.
- The Dangerzone version used is 0.11.0. The latest release is 0.11.1 (2026-10-22).
- Raber et al. is a workshop paper. Zhang et al. cites "ICML 2026" per arXiv comments only.
- Candidates not cited because author lists were not verified: DiffCAP (TMLR 2026), F3 (ACM MM 2025), a directional-bias test-time defense (ICLR 2026).

## LaTeX build and rendering
- `latexmk -xelatex paper-final.tex`: builds, 15 pages, no undefined citations or references, one 2 pt overfull box.
- Every page was rendered to PNG and viewed at low and high resolution. Figures 2, 4 and 6 and the example figure were fixed after the first render.
- No TODO or placeholder text remains.

## Final validation
- Abstract, Introduction, Results and Conclusion use the same numbers.
- `paper.tex`/`paper.pdf` are unchanged.
