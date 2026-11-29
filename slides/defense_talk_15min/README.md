# Defense talk, bản 15 phút

15 slide (có mục lục và tài liệu tham khảo), tiếng Việt, theme sáng. Hai bản trước (`../defense_talk/` 26 slide, `../presentation/`) giữ nguyên.

| File | Nội dung |
|---|---|
| `defense_talk_15min.pptx` | 15 slide, biểu đồ chỉnh sửa được, speaker notes nhúng trong từng slide (thời lượng, giải thích, lời thoại, câu chuyển, Q&A). Bản sao: `~/Downloads/DefenseTalkSlides-15min.pptx` |
| `defense_talk_15min.pdf` | PDF của PPTX (bản sao: `~/Downloads/DefenseTalkSlides-15min.pdf`) |
| `defense_talk_15min_script.md` | lời thoại và câu chuyển theo slide, kèm thời lượng đề xuất |
| `defense_talk_15min_qa.md` | 28 câu hỏi phản biện và trả lời |
| `defense_talk_15min_study_guide.md` | study guide tiếng Việt |
| `defense_talk_15min_cheat_sheet.pdf` | tờ tóm tắt một trang |
| `artifact_deck_source/` | nguồn deck Claude Slides (https://claude.ai/artifact/S7nAXpdRCpdogp2FetTL8F, riêng tư cho tới khi chia sẻ) |

## Bảng đối chiếu slide cũ (26) sang slide mới (15)

| Slide cũ | Slide mới | Giữ hoặc bỏ | Lý do |
|---|---|---|---|
| 1 Tiêu đề | 1 | giữ | |
| (chưa có) | 2 Mục lục | thêm | yêu cầu; khớp 5 phần thực tế |
| 2 Bối cảnh, 3 Vấn đề | 3 | gộp | cùng một ý: ảnh bị đổi làm mô hình sai, chưa rõ làm sạch có chặn được |
| 4 Mục tiêu, 5 Liên quan | 4 | gộp | mục tiêu và khoảng trống đi cùng nhau; Räber 2025 và Zhang 2026 chuyển vào notes |
| 6 Đầu vào/ra, 7 Kiến trúc | 5 | gộp | một sơ đồ hai tầng |
| 8 Phòng thủ | 6 | giữ, thêm trích dẫn [5][6][7] | |
| 9 Mô hình đe dọa, 10 Tấn công | 7 | gộp | cùng nói về kẻ tấn công; công thức PGD và số liệu surrogate chuyển vào notes |
| 11 Triển khai | 8 | giữ; thêm [1][2][3][7] | |
| 12 Thiết lập, 13 Thước đo | 9 | gộp | chi tiết McNemar, Holm, tập đáp án chuyển vào notes |
| 14 Giai đoạn 1, 15 Hiệu chỉnh | 10 | gộp | một câu chuyện: kết quả đẹp, hai lỗi, sửa |
| 16 Kết quả chính | 11 | giữ, dành 2 phút | slide quan trọng nhất; số liệu thống kê chi tiết chuyển vào notes |
| 17 Phân tích, 18 Hội tụ, 19 Thảo luận | 12 | gộp | biểu đồ hội tụ một khung, thêm ảnh sạch và hạn chế |
| 20 Kết luận, 22 Ba thông điệp | 13 | gộp | trùng ý; giữ câu "Content sanitization does not automatically guarantee adversarial robustness." |
| 21 Hướng phát triển | 14 | giữ | |
| A1 Thống kê | notes slide 9 và 11 | bỏ khỏi slide | chi tiết chuyên sâu |
| A2 Surrogate | notes slide 7 | bỏ khỏi slide | chi tiết chuyên sâu |
| A3 Ảnh sạch | slide 12 (một thẻ) và notes | rút gọn | còn thông điệp đánh đổi bảo mật và tiện ích |
| A4 Kiểm chứng | notes slide 8 | bỏ khỏi slide | erratum, checksum, kiểm thử, cổng G5 nằm trong notes |
| (chưa có) | 15 Tài liệu tham khảo | thêm | 7 tài liệu kiểu IEEE, bản ghi arXiv đã kiểm tra |

## Tài liệu tham khảo đã kiểm tra

Bản ghi arXiv của mục [1] đến [6] đã được mở qua API arXiv ngày 2026-11-29 (tiêu đề, tác giả, năm); mục [7] kiểm tra qua trang GitHub. Venue của từng bài không được ghi vì chưa kiểm tra. Notes slide 15 có thêm Carlini 2019, Räber 2025, Zhang 2026.

## Build lại

```
uv pip install --python .venv-exp/bin/python python-pptx
.venv-exp/bin/python slides/defense_talk_15min/build_15min.py   # kiểm tra tương phản WCAG AA khi build
libreoffice --headless --convert-to pdf slides/defense_talk_15min/defense_talk_15min.pptx --outdir slides/defense_talk_15min
```
