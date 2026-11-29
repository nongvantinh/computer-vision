# Defense talk, English slides with Vietnamese notes (15 slides)

Slide text is academic English. Speaker notes are Vietnamese (explanation, script, transition, Q&A). Earlier versions (`../defense_talk_15min/`, `../defense_talk/`, `../presentation/`) are unchanged.

| File | Content |
|---|---|
| `defense_talk_en.pptx` | 15 slides, editable native charts, Vietnamese notes embedded in every slide. Copy: `~/Downloads/DefenseTalkSlides-English-Final.pptx` |
| `defense_talk_en.pdf` | PDF export. Copy: `~/Downloads/DefenseTalkSlides-English-Final.pdf` |
| `defense_talk_en_notes_script_vi.md` | Vietnamese script and transitions, same text as the notes |
| `defense_talk_en_qa_vi.md` | 28 Q&A in Vietnamese |
| `build_en.py`, `content.py` | builder (slides in English) and Vietnamese notes |

## Checks run by the build

- 213 text/background pairs against WCAG AA (4.5:1, or 3:1 for large text); the build fails otherwise.
- A text-fit estimator for every card and text box; the build fails if estimated text height exceeds its box.
- The estimator is a guard, not proof. The real check is the rendered PDF, which was inspected slide by slide.

## Rebuild

```
uv pip install --python .venv-exp/bin/python python-pptx
.venv-exp/bin/python slides/defense_talk_en/build_en.py
libreoffice --headless --convert-to pdf slides/defense_talk_en/defense_talk_en.pptx --outdir slides/defense_talk_en
```

## Claude artifact

Source of the English artifact deck (same 15 slides, Vietnamese notes) is in `artifact_deck_source/`: https://claude.ai/artifact/S7nAXpdRCpdogp2FetTL8F. Its layouts use content-sized cards (no fixed heights) but were not render-checked, because no local browser is available.
