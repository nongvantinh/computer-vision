# Paper vs slides: reconciliation (2026-11-29)

`docs/paper/paper.tex` was not changed. Slides use the matched-budget, exact-match results; the paper still reports the earlier comparison.

| Item | paper.tex (abstract, H1, H2, limitations) | Slides | Source of the difference |
|---|---|---|---|
| Unaware attack budget | 200 steps (stored attack, `controls_v1`) | 500 steps, rerun from scratch (`obl500s_e08`, `obl500s_e16`) | Matched-budget control done after the paper draft; paper limitation 2 says it was not run |
| Success metric | Historical substring match | Exact normalized match (primary) | Substring counted answers like "tenchu" as hits; 53 historical successes are lost under exact match |
| JPEG 50 aware, 8/255 | 9% (18/200) | 8.5% (17/200) | Metric |
| JPEG 50 aware, 16/255 | 21% (42/200) | 21% (42/200) | Same |
| Dangerzone aware, 8/255 | 29% (58/200) | 28% (56/200) | Metric |
| Dangerzone aware, 16/255 | 76.5% (153/200) | 73% (146/200) | Metric |
| Unaware, JPEG 50 | 0%, 0% | 0%, 0% | Same |
| Unaware, Dangerzone | 0.5%, 1.5% | 0.5%, 0.5% | Budget (200 vs 500 steps) and metric |
| Dangerzone minus JPEG 50 | +20 and +55.5 points | +19.5 and +52.0 points | Metric |
| Aware minus unaware | JPEG +9, +21; Dangerzone +28.5, +75 | JPEG +8.5, +21; Dangerzone +27.5, +72.5 | Budget and metric |
| JPEG 8/255 effect | 9 points, CI 5 to 14, below the 15-point MEI | 8.5 points, CI 4.9 to 13.2, below the MEI | Same caveat |
| Six registered tests | All reject (Holm) | All reject (Holm) | Same conclusion |
| Convergence | Pilot only | JPEG 50: 21/27/37% at 500/1000/2000 steps; Dangerzone only the 500-step point (75/100) | Later work |

Sources: `results/confirmatory`, `results/confirmatory_exact`, `results/confirmatory_matched`, `docs/phase3_plan.md` (corrected numbers), `results/convergence`.

Before defending, either update the paper to the matched exact-match numbers or be ready to say the paper reports the earlier, unmatched comparison. `docs/PROGRESS.md` still lists Dangerzone convergence as 30/100 images.
