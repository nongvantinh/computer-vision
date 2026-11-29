# Defense talk (bản thiết kế lại)

Bài bảo vệ đề tài, slide và lời thoại tiếng Việt, theme sáng, 22 slide chính và 4 slide phụ. Bản cũ (`../presentation/`, `../slides.tex`) giữ nguyên.

| File | Nội dung |
|---|---|
| `defense_talk.pptx` | 16:9, biểu đồ chỉnh sửa được, speaker notes nhúng trong từng slide (Điều cần hiểu, Lời thoại, Câu chuyển, Câu hỏi) |
| `defense_talk.pdf` | bản PDF của PPTX |
| `defense_talk_script.md` | lời thoại và câu chuyển theo thứ tự slide |
| `defense_talk_qa.md` | 28 câu hỏi phản biện kèm trả lời |
| `defense_talk_study_guide.md` | study guide tiếng Việt |
| `defense_talk_cheat_sheet.pdf` | tờ tóm tắt một trang |
| `artifact_deck_source/` | nguồn của deck Claude Slides (https://claude.ai/artifact/S7nAXpdRCpdogp2FetTL8F, riêng tư cho tới khi chia sẻ) |

Số liệu: xem `../presentation/presentation_sources.md` (cùng nguồn). Cấu trúc theo các hướng dẫn của MIT Communication Lab, Stanford Oral Communication Program và Michael Ernst (Univ. of Washington): một ý mỗi slide, tiêu đề là câu nêu kết luận, chữ lớn, tương phản cao, kết thúc bằng slide kết luận để lại trong lúc hỏi đáp. Hai tài liệu (Monash, Hohenheim) không mở được (HTTP 403 và 404) nên không được dùng.

## Build lại

```
uv pip install --python .venv-exp/bin/python python-pptx
.venv-exp/bin/python slides/defense_talk/build_defense_talk.py   # kiểm tra tương phản WCAG AA khi build, lỗi thì dừng
libreoffice --headless --convert-to pdf slides/defense_talk/defense_talk.pptx --outdir slides/defense_talk
```
