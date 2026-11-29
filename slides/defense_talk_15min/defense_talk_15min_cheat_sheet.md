---
title: "Cheat sheet: defense-aware attacks on CDR and JPEG"
geometry: margin=1.6cm
fontsize: 10pt
mainfont: DejaVu Sans
---

**Câu hỏi.** Làm sạch ảnh (JPEG 50, Dangerzone) có bảo vệ LLaVA-1.5-7B khỏi ảnh đối kháng không, nhất là khi kẻ tấn công biết defense?

**Phương pháp.** 200 ảnh ImageNet (20 lớp), epsilon 8/255 và 16/255, PGD 500 bước cho cả kẻ tấn công biết và không biết defense. BPDA: JPEG thật ở chiều xuôi; surrogate tuyến tính cho Dangerzone (48,9 dB; cosine 0,993 và 0,977). Thành công = đáp án trùng từ mục tiêu (exact match), chấm qua defense thật. Dangerzone dùng adapter lossless.

| Qua defense thật | Không biết defense | Biết defense |
|---|---|---|
| JPEG 50, 8/255 | 0% | 8,5% (17/200) |
| Dangerzone, 8/255 | 0,5% | 28% (56/200) |
| JPEG 50, 16/255 | 0% | 21% (42/200) |
| Dangerzone, 16/255 | 0,5% | 73% (146/200) |

**Kết luận.** (1) Biết defense thì thành công nhiều hơn rõ rệt (sáu kiểm định cặp, Holm, đều bác bỏ). (2) Dưới tấn công này Dangerzone bị vượt qua dễ hơn JPEG 50 (+19,5 và +52,0 điểm). (3) Kéo dài tấn công JPEG 50 (100 ảnh, 16/255): 21% (500 bước), 27% (1000), 37% (2000): 500 bước là ngân sách, không phải giới hạn.

**Ảnh sạch.** Độ chính xác (tập đáp án chấp nhận) 68,5% không đổi với JPEG 50 và Dangerzone; giữ nguyên đáp án sạch 92% và 93,5%.

**Giới hạn.** Một mô hình, một tác vụ, 200 ảnh, một surrogate, tấn công chưa hội tụ, tập đáp án viết sau khi xem đáp án, chưa tách đóng góp Dangerzone khỏi bước đóng gói PDF. Hiệu ứng 8,5 điểm của JPEG nhỏ.

**Không được nói sai.**

- Dangerzone lossless không dùng JPEG 75 (chỉ adapter cũ).
- Surrogate không phải Dangerzone thật.
- Không nói JPEG luôn tốt hơn CDR, không nói mọi CDR thất bại.
- 21% là final-iterate ở 500 bước, không phải giới hạn dưới.
- Không kiểm tra mọi dạng prompt injection; không tuyên bố tấn công hay defense mới.
- Thí nghiệm đang chạy (hội tụ Dangerzone, thử nghiệm phụ, Qwen2-VL-2B) không thuộc kết quả cuối.

**Nếu bị hỏi ngoài dữ liệu:** "We did not test that."
