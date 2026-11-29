# Study guide: hiểu bài nghiên cứu trước khi thuyết trình

Trạng thái số liệu: 29/11/2026. Mọi con số lấy từ `results/` (xem `presentation_sources.md`). Các thí nghiệm đang chạy (hội tụ Dangerzone, thử nghiệm phụ, Qwen2-VL-2B) chưa nằm trong kết quả cuối.

## Phần 1. Hiểu toàn bộ nghiên cứu trong 5 phút

Hãy tưởng tượng một hệ thống AI nhìn ảnh và trả lời câu hỏi, ví dụ "vật chính trong ảnh là gì?". Đưa ảnh con cá, nó trả lời "fish". Một kẻ tấn công có thể sửa các pixel rất ít, người nhìn không thấy khác, nhưng mô hình giờ trả lời "Shih-Tzu" (một giống chó), đúng từ kẻ đó chọn. Đó là **tấn công đối kháng có mục tiêu**.

Ta nghĩ đến một cách phòng thủ đơn giản: làm sạch ảnh trước khi đưa vào mô hình. Có hai cách làm sạch trong nghiên cứu. Cách một là **nén JPEG** (chất lượng 50). Cách hai là **Dangerzone**, một công cụ **CDR (Content Disarm and Reconstruction)**: nó mở tệp trong sandbox, biến thành ảnh điểm, rồi dựng lại tệp mới. Dangerzone được làm để loại mã độc trong tệp, không phải để chống nhiễu pixel. Ta chỉ hỏi: hiệu ứng phụ của nó có tình cờ giúp được không?

Giai đoạn 1 cho thấy một kết quả có vẻ đẹp: khi kẻ tấn công **không biết** có bước làm sạch, cả JPEG lẫn Dangerzone loại gần hết tấn công (về gần 0 trên 200 ảnh). Nhưng kết quả đó gây hiểu lầm vì hai lý do. Một, kẻ tấn công chưa biết defense. Hai, adapter đầu tiên của Dangerzone ngầm nén ảnh thành JPEG 75 khi đóng gói PDF, nên cái "Dangerzone" ta đo thực ra là JPEG 75. Sau khi sửa (adapter lossless), ta hỏi câu quan trọng hơn: nếu kẻ tấn công **biết** defense và đưa nó vào vòng tối ưu thì sao?

Kẻ tấn công biết defense dùng PGD (lặp 500 lần: đo ảnh còn cách đáp án mục tiêu bao xa, đổi pixel theo hướng giảm khoảng cách, giữ trong ngân sách epsilon). Vì JPEG và Dangerzone không cho gradient, ta dùng BPDA: đi xuôi qua defense, đi ngược qua một xấp xỉ khả vi (surrogate cho Dangerzone). Kết quả cuối luôn chấm qua Dangerzone thật.

Kết quả (200 ảnh, 500 bước cho cả hai kiểu tấn công, exact match): kẻ tấn công biết defense thành công nhiều hơn rõ rệt. Qua JPEG 50: 0% lên 8,5% (8/255) và 21% (16/255). Qua Dangerzone: 0,5% lên 28% và 73%. So sánh hai defense dưới tấn công biết defense, Dangerzone bị vượt qua dễ hơn JPEG 50 (chênh 19,5 và 52 điểm phần trăm). Nhưng ta không được nói "JPEG luôn tốt hơn CDR": hai defense dùng hai kiểu xấp xỉ khác nhau, và khi kéo dài tấn công JPEG lên 2000 bước thì tỷ lệ thành công qua JPEG 50 tăng từ 21% lên 37%, nên 500 bước chỉ là một ngân sách, không phải giới hạn.

Thông điệp: làm sạch ảnh không đồng nghĩa với làm mô hình bền vững. Hãy thử defense bằng kẻ tấn công biết defense trước khi gọi nó là defense.

## Phần 2. Giải thích thuật ngữ

| Thuật ngữ | Định nghĩa dễ hiểu | Ví dụ | Vai trò trong nghiên cứu |
|---|---|---|---|
| Computer Vision | Ngành dạy máy hiểu ảnh và video | Nhận diện vật trong ảnh | Bối cảnh của môn học |
| Vision-Language Model (VLM) | Mô hình nhận ảnh và câu hỏi, trả lời bằng chữ | Hỏi "vật chính là gì?" rồi nhận "fish" | Đối tượng bị tấn công |
| LLaVA-1.5-7B | Một VLM mã nguồn mở, 7 tỷ tham số | Chạy 4-bit trên GPU T4 | Mô hình duy nhất trong thí nghiệm |
| CDR | Bỏ cấu trúc tệp gốc, dựng lại tệp mới từ nội dung hiển thị | Mở PDF lạ trong sandbox, xuất ảnh, đóng gói lại | Loại defense đang được kiểm tra |
| Dangerzone | Công cụ CDR cho PDF và ảnh | Chuyển trang thành ảnh điểm rồi dựng lại | Defense chính |
| Adversarial example | Ảnh bị sửa rất ít để mô hình đoán sai | Cá tench thành "Shih-Tzu" | Thứ ta cố chống |
| Targeted attack | Tấn công ép ra một đáp án cụ thể | Ép từ "Shih-Tzu" | Mục tiêu của kẻ tấn công |
| PGD | Lặp: tính gradient, đổi pixel một chút, kẹp trong ngân sách | 500 lần, bước 1/255 | Thuật toán tấn công |
| Gradient | Hướng đổi đầu vào làm một đại lượng giảm nhanh nhất | Đổi pixel nào để loss giảm | Dẫn đường cho PGD |
| Backpropagation | Cách tính gradient qua các lớp của mô hình | Truyền ngược từ loss về pixel | Cần để tính gradient |
| BPDA | Đi xuôi qua defense, đi ngược qua xấp xỉ khả vi | JPEG thật ở chiều xuôi, đồng nhất ở chiều ngược | Cho phép tấn công biết defense |
| Surrogate model | Mô hình xấp xỉ thay cho thứ không tính gradient được | Hàm tuyến tính fit từ cặp ảnh vào/ra của Dangerzone | Chỉ để tối ưu, không phải Dangerzone thật |
| Epsilon | Ngân sách nhiễu tối đa mỗi kênh màu | 16/255 | Hai mức: 8/255 và 16/255 |
| L-vô-cùng | Đo thay đổi lớn nhất của một pixel | Không pixel nào đổi quá epsilon | Cách giới hạn nhiễu |
| Attack Success Rate (ASR) | Tỷ lệ ảnh cho đúng đáp án mục tiêu | 146/200 = 73% | Số đo chính |
| Confidence interval | Khoảng chứa tỷ lệ thật với độ tin cậy cho trước | 73%, khoảng 66% đến 79% | Cho biết độ bất định |
| Statistical significance | Hiệu ứng khó là do ngẫu nhiên | p nhỏ | Chưa chứng minh hiệu ứng lớn hay đúng ở nơi khác |
| McNemar test | Kiểm định cho kết quả cặp đúng/sai trên cùng ảnh | So hai kẻ tấn công trên cùng 200 ảnh | Kiểm định chính |
| Holm correction | Siết ngưỡng khi chạy nhiều kiểm định | Sáu kiểm định | Tránh kết quả có ý nghĩa do tình cờ |
| Convergence | Tấn công đã tới mức tốt nhất chưa | 21% ở 500 bước, 37% ở 2000 | Cho thấy 500 bước chưa phải giới hạn |
| Ablation study | Bỏ hoặc tách từng thành phần để xem nó đóng góp gì | Tách Dangerzone khỏi bước đóng gói PDF | Chưa chạy |

Thêm: **exact match** là đáp án (sau chuẩn hóa) bằng đúng từ mục tiêu. **Final-iterate** là ảnh ở bước cuối. **Best-so-far** là ảnh từng thành công ở bất kỳ checkpoint nào. **Matched budget** là cả hai kiểu tấn công dùng cùng 500 bước. **Oblivious/unaware** là kẻ tấn công không biết defense. **Adaptive/aware** là kẻ tấn công biết defense.

## Phần 3. Những con số phải nhớ

| Con số | Ý nghĩa |
|---|---|
| 200 ảnh, 20 lớp, 500 bước | Quy mô và ngân sách chung |
| Qua JPEG 50: 0% → 8,5% (8/255), 0% → 21% (16/255) | Biết defense làm tỷ lệ thành công tăng, JPEG |
| Qua Dangerzone: 0,5% → 28% (8/255), 0,5% → 73% (16/255) | Cùng ý nghĩa, tăng mạnh hơn |
| 146/200 | Số ảnh thành công qua Dangerzone thật ở 16/255 |
| +19,5 và +52,0 điểm | Dangerzone so với JPEG 50 dưới tấn công biết defense |
| 83,5% và 34% | Kẻ tấn công không biết defense, không có defense (16/255 và 8/255): đủ mạnh |
| 21% → 27% → 37% (46% best-so-far) | Tấn công JPEG 50 còn tăng khi kéo dài (100 ảnh, 16/255) |
| 68,5% | Độ chính xác trên ảnh sạch (tập đáp án chấp nhận), không đổi với JPEG 50 và Dangerzone |
| 48,9 dB; cosine 0,993 và 0,977 | Kiểm tra surrogate |

Không cần nhớ p-value. Chỉ cần biết cả sáu kiểm định đều bác bỏ giả thuyết không sau hiệu chỉnh Holm, và hiệu ứng 8,5 điểm của JPEG ở 8/255 nhỏ (khoảng tin cậy 4,9 đến 13,2, dưới ngưỡng 15 điểm đặt trước).

## Phần 4. Câu hỏi phản biện

Xem `presentation_qa.md`: 31 câu, mỗi câu có câu trả lời tiếng Anh dễ nói và giải thích tiếng Việt.

## Phần 5. Tờ tóm tắt một trang

Xem `presentation_cheat_sheet.pdf`.

## Lỗi dễ mắc phải khi nói

- Nói Dangerzone lossless dùng JPEG 75. Sai: chỉ adapter cũ có JPEG 75.
- Nói surrogate là Dangerzone. Sai: nó chỉ dẫn đường cho tối ưu; kết quả chấm qua Dangerzone thật.
- Dùng số cũ: 76,5% (thay vì 73%), 29% (thay vì 28%), 9% (thay vì 8,5%). Các số cũ dùng metric substring hoặc so sánh 200 bước.
- Gọi 21% là giới hạn dưới. Sai: đó là tỷ lệ final-iterate ở ngân sách 500 bước.
- Nói nghiên cứu kiểm tra mọi dạng prompt injection.
- Đưa thí nghiệm đang chạy (hội tụ Dangerzone, thử nghiệm phụ) vào kết quả cuối.
- Dùng từ "first" hay "novel". Nghiên cứu không tuyên bố tấn công hay defense mới.

## Phần 6. Đầu vào và đầu ra: hai cấp độ (slide 6)

- **Cấp mô hình.** VLM nhận một ảnh và một câu hỏi, trả về một câu trả lời bằng chữ. Câu hỏi luôn là "What is the main object in this image?" (trả lời một từ).
- **Cấp hệ thống thí nghiệm.** Đầu vào: ảnh gốc, câu hỏi, từ mục tiêu của kẻ tấn công, ngân sách nhiễu (epsilon), cấu hình phòng thủ. Xử lý: tạo ảnh đối kháng, đưa qua phòng thủ, chạy VLM, chấm kết quả. Đầu ra: câu trả lời, thành công hay thất bại (so khớp chính xác), độ chính xác trên ảnh sạch, tỷ lệ và kiểm định thống kê trên 200 ảnh.
- Đừng nhầm: "câu trả lời" là đầu ra của mô hình; "tỷ lệ thành công" là đầu ra của cả hệ thống thí nghiệm.

## Phần 7. Cái gì có sẵn, cái gì do mình làm (slide 11)

| Có sẵn | Do mình thực hiện (đã đối chiếu với code) |
|---|---|
| LLaVA-1.5-7B, ImageNet, Dangerzone, JPEG (Pillow), thuật toán PGD và BPDA | Pipeline thí nghiệm chạy lại được (`src/experiment/`); bộ bọc LLaVA khả vi (`src/models/llava.py`); adapter phòng thủ gồm adapter không nén (`src/defenses/pdfwrap.py`, `dangerzone.py`); PGD có tiếp tục và checkpoint (`src/attacks/targeted_pgd.py`); BPDA và surrogate (`src/defenses/differentiable.py`, `scripts/fit_dangerzone_surrogate.py`); điều phối Colab (`scripts/colab_phase2.py`, `src/colab/sync.py`); đánh giá, thống kê (`src/evaluation/`); checksum và 186 kiểm thử |

Không nói mình phát minh PGD, BPDA, JPEG hay Dangerzone. Không tuyên bố tính mới của phương pháp.

## Phần 8. Nghiên cứu liên quan (slide 5), chỉ nêu bài đã mở đọc

Carlini và cs. 2019 (On Evaluating Adversarial Robustness) và Tramèr và cs. 2020 (On Adaptive Attacks to Adversarial Example Defenses): đánh giá phòng thủ bằng tấn công thích ứng. Das và cs. 2018 (Shield): JPEG làm phòng thủ. Räber và cs. 2025: tấn công thích ứng vào phòng thủ nén học được. Zhang và cs. 2026: tấn công VLM qua nén token. Khoảng trống chỉ khẳng định trong phạm vi các bài đã đọc; tìm kiếm chưa đầy đủ (`docs/literature_notes.md`).
