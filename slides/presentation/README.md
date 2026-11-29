# Research presentation

Talk on "Defense-aware attacks on Content Disarm and Reconstruction and JPEG as defenses for a vision-language model". Slides and script are in Vietnamese. Main talk about 13 to 15 minutes by estimate (2,451 syllable-words at 160 to 190 per minute; not timed aloud), 20 slides plus 3 backup slides. The earlier English version is in git history (commit 96c8818). The Beamer deck in `../slides.tex` is unchanged.

| File | What it is |
|---|---|
| `research_presentation.pptx` | 16:9 deck, editable native charts, speaker notes embedded in every slide (what to understand, Vietnamese script, delivery guidance, likely questions) |
| `research_presentation.pdf` | static export of the PPTX (LibreOffice) |
| `presentation_script.md` | Vietnamese script in slide order |
| `presentation_qa.md` | 31 questions with answers |
| `presentation_study_guide.md` | Vietnamese study guide, glossary, numbers to remember |
| `presentation_cheat_sheet.pdf` | one-page sheet (source `presentation_cheat_sheet.md`) |
| `presentation_sources.md` | where every number comes from |
| `artifact_deck_source/` | source of the deck published as a Claude Slides artifact (https://claude.ai/artifact/K8T9NkfU4prbsfu6fyY3qp, private to the owner until shared) |

## Rebuild

```
uv pip install --python .venv-exp/bin/python python-pptx   # build-only dependency, not in pyproject.toml
.venv-exp/bin/python scripts/select_example_image.py       # prints the example chosen by the fixed rule
.venv-exp/bin/python scripts/make_presentation_assets.py   # example images from results/runs
.venv-exp/bin/python slides/presentation/build_presentation.py
libreoffice --headless --convert-to pdf slides/presentation/research_presentation.pptx --outdir slides/presentation
pandoc slides/presentation/presentation_cheat_sheet.md -o slides/presentation/presentation_cheat_sheet.pdf --pdf-engine=xelatex
```

`build_presentation.py` reads `results/confirmatory_matched`, `results/convergence` and `results/corrected` read-only. Notes live in `content.py` and `extra_qa.json`.

## Status

Unfinished experiments are marked as such on backup slide A3 and are not in any results table: Dangerzone convergence (30 of 100 attacked), checkpoint scoring, restart and optimizer probes, Dangerzone ablation, Qwen2-VL-2B.
