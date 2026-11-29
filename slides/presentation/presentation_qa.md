# Questions and answers

Answers in English for speaking, explanations in Vietnamese for studying. Every answer stays within what the data shows. If a question goes beyond it, say: "We did not test that."

## 1. Is this study about prompt injection?
*Slide: why*

**Answer (English).** Only in a narrow sense. The attacker changes pixels to force one chosen answer. I did not test text hidden in images or other prompt injection styles.

**Giải thích (tiếng Việt).** Nghiên cứu chỉ làm thay đổi pixel để ép một đáp án. Không kiểm tra chữ ẩn trong ảnh hay các kiểu prompt injection khác. Trả lời thẳng như vậy là đúng phạm vi.

## 2. Why did you choose LLaVA?
*Slide: vlm*

**Answer (English).** It is open, widely used, and differentiable end to end, so I can compute gradients for the attack. It also fits a free T4 GPU in four-bit mode. The limit is that results are for one model.

**Giải thích (tiếng Việt).** Chọn LLaVA vì mã nguồn mở, tính được gradient và chạy được trên GPU miễn phí. Hạn chế: chỉ một mô hình. Qwen2-VL-2B là bản sao kiểm chứng dự kiến nhưng chưa chạy.

## 3. What does epsilon 16/255 mean?
*Slide: adv*

**Answer (English).** Each pixel channel can change by at most sixteen of the two hundred fifty-five brightness levels. It is the attacker's budget.

**Giải thích (tiếng Việt).** Epsilon là ngân sách nhiễu: mỗi kênh màu đổi tối đa 16/255. Epsilon lớn hơn thì kẻ tấn công mạnh hơn nhưng ảnh dễ thấy khác hơn.

## 4. Is Dangerzone designed to defend against adversarial images?
*Slide: cdr*

**Answer (English).** No. It is designed to neutralize malicious file content. I test whether its rasterization also weakens pixel attacks, which is a different question.

**Giải thích (tiếng Việt).** Không. Nó được thiết kế chống mã độc trong tệp. Nghiên cứu chỉ kiểm tra hiệu ứng phụ. Kết quả xấu không có nghĩa Dangerzone kém ở mục tiêu gốc.

## 5. Why JPEG 50 and why Dangerzone?
*Slide: pipeline*

**Answer (English).** JPEG is the simplest common transform, and quality 50 is a strong setting. Dangerzone is a real CDR tool I could run. JPEG gives a baseline to see whether CDR adds anything beyond ordinary compression.

**Giải thích (tiếng Việt).** JPEG là baseline đơn giản; Dangerzone là công cụ CDR thật. So sánh cho biết CDR có thêm giá trị so với nén thông thường hay không.

## 6. Why is a defense-aware attack stronger?
*Slide: attackers*

**Answer (English).** Because the optimizer sees what the defense does and searches for images that survive it. The oblivious attacker wastes part of its budget on changes the defense removes.

**Giải thích (tiếng Việt).** Kẻ tấn công biết defense đưa defense vào vòng tối ưu nên chỉ giữ những thay đổi sống sót sau làm sạch. Kẻ không biết thì lãng phí ngân sách vào những thay đổi bị xóa.

## 7. Why only 200 images?
*Slide: setup*

**Answer (English).** Each 500-step attack takes about twelve to fifteen minutes per image on a free T4 GPU. Two hundred images give confidence intervals of roughly plus or minus six points, enough to see the large effects, but not small ones.

**Giải thích (tiếng Việt).** Giới hạn do chi phí GPU. 200 ảnh cho khoảng tin cậy khoảng ±6 điểm phần trăm, đủ thấy hiệu ứng lớn nhưng không đủ cho hiệu ứng nhỏ.

## 8. Why ImageNet?
*Slide: setup*

**Answer (English).** It has clean labels and common object classes, so I can check whether the model's clean answers are correct. It is a convenient benchmark, not a realistic deployment. That is a limitation.

**Giải thích (tiếng Việt).** ImageNet có nhãn rõ và quen thuộc. Đây là benchmark thuận tiện, chưa phải môi trường triển khai thực. Hãy nhận đó là hạn chế.

## 9. What is BPDA?
*Slide: attack*

**Answer (English).** Backward Pass Differentiable Approximation. When a defense cannot give gradients, you run the real defense forward and use a smooth stand-in for the backward step.

**Giải thích (tiếng Việt).** BPDA: đi xuôi qua defense thật, đi ngược qua xấp xỉ khả vi để vẫn có gradient.

## 10. How do you know the surrogate is a good stand-in?
*Slide: attack*

**Answer (English).** On held-out images it reproduces the real tool's output at 48.9 dB. Along the final perturbation, the real tool's response matches the surrogate's prediction with median cosine 0.993 at 16/255 and 0.977 at 8/255. This checks directions the attack used, not the real tool's local gradient.

**Giải thích (tiếng Việt).** Hai kiểm tra: độ giống đầu ra (48,9 dB) và hướng đáp ứng (cosine 0,993 và 0,977). Giới hạn: không chứng minh gradient cục bộ của công cụ thật giống surrogate.

## 11. Did you correct the earlier report?
*Slide: phase1*

**Answer (English).** Yes. An erratum documents that the first Dangerzone condition included a JPEG 75, and that 39 baseline rows were scored on different pixels than the stored arrays. The conclusions did not change.

**Giải thích (tiếng Việt).** Có. Có erratum cho báo cáo giai đoạn 1: adapter cũ chứa JPEG 75, và 39 hàng baseline bị chấm trên pixel khác. Kết luận không đổi.

## 12. Why not just continue the 200-step attacks?
*Slide: fair*

**Answer (English).** I tested that first with a rule fixed in advance. Resumed attacks were not equivalent to uninterrupted ones on the GPU, so I did not call them an exact control and reran from scratch.

**Giải thích (tiếng Việt).** Đã thử tiếp tục từ mảng 200 bước với quy tắc đặt trước; không đạt (GPU không tái lập từng bit), nên chạy lại từ đầu.

## 13. How do you know the attack succeeded?
*Slide: main*

**Answer (English).** The model's answer, lowercased and stripped of punctuation, must equal the target word exactly. An earlier substring rule counted a few extra cases, such as typos that contain the word, so I switched to exact match.

**Giải thích (tiếng Việt).** Thành công = đáp án trùng từ mục tiêu sau chuẩn hóa. Ban đầu dùng substring, tính thừa khoảng 10 trên 271 ca nên đã chuyển sang exact match.

## 14. Is this statistically reliable?
*Slide: main*

**Answer (English).** I used paired exact McNemar tests with Holm correction across six tests. All reject. The confidence intervals show the size: for example plus 72.5 points for Dangerzone at sixteen, with interval 65.7 to 78.2.

**Giải thích (tiếng Việt).** Dùng McNemar chính xác theo cặp, hiệu chỉnh Holm cho sáu kiểm định. Khoảng tin cậy cho biết độ lớn hiệu ứng. Ý nghĩa thống kê không có nghĩa là hiệu ứng lớn hay kết luận tổng quát.

## 15. Why do you need confidence intervals and significance tests?
*Slide: sure*

**Answer (English).** With two hundred images, a rate like seventy-three percent has uncertainty. The interval shows how large it is, and the paired test shows whether the difference between two attackers could be chance. Neither proves the result holds for other models.

**Giải thích (tiếng Việt).** Khoảng tin cậy cho biết độ bất định của tỷ lệ; kiểm định cho biết sự khác biệt có thể là ngẫu nhiên không. Không cái nào chứng minh kết quả đúng cho mô hình khác.

## 16. Can you claim JPEG is more robust than Dangerzone?
*Slide: cdrvsjpeg*

**Answer (English).** Only for the tested attack: 500 steps, this surrogate, this model and task. The JPEG attack is still improving with more steps, so I cannot claim an ordering that holds for stronger attackers.

**Giải thích (tiếng Việt).** Chỉ khẳng định trong phạm vi đã thử. Tấn công JPEG còn tăng khi thêm bước, nên không thể kết luận thứ tự cho kẻ tấn công mạnh hơn.

## 17. Why 500 steps, and why is the attack not converged?
*Slide: converge*

**Answer (English).** Five hundred steps was fixed before the confirmatory runs because of GPU cost. The convergence study shows JPEG 50 success still rising at two thousand steps, so I report rates at this budget and make no claim about limits.

**Giải thích (tiếng Việt).** 500 bước chọn trước vì chi phí. Nghiên cứu hội tụ cho thấy tấn công JPEG còn tăng. Vì vậy báo cáo là tỷ lệ ở ngân sách này, không phải giới hạn.

## 18. Is the accepted-answer set a fair measure?
*Slide: clean*

**Answer (English).** It is useful but not perfectly neutral. I wrote it after seeing the answer distribution, so it can favor the model. That is why I also report exact class-name accuracy.

**Giải thích (tiếng Việt).** Tập này viết sau khi xem đáp án nên có thể có lợi cho mô hình. Vì vậy cũng báo cáo thêm độ chính xác theo tên lớp chính xác.

## 19. What is the novelty of your research?
*Slide: conclude*

**Answer (English).** I do not claim a new attack or a new defense. The contribution is an empirical evaluation of a real CDR tool and JPEG under defense-aware attacks on a vision-language model, with corrected metrics and open limitations.

**Giải thích (tiếng Việt).** Không tuyên bố mới về tấn công hay defense. Đóng góp là đánh giá thực nghiệm CDR thật và JPEG dưới tấn công biết defense, với số liệu đã sửa và hạn chế được nêu rõ. Đừng dùng từ 'first'.

## 20. What are the main limitations?
*Slide: conclude*

**Answer (English).** One model and task, 200 images, one surrogate for Dangerzone, attacks not converged, an accepted-answer set written after seeing answers, and no ablation yet of the PDF wrapping step.

**Giải thích (tiếng Việt).** Một mô hình, 200 ảnh, một surrogate, tấn công chưa hội tụ, tập đáp án viết sau, và chưa tách riêng bước đóng gói PDF.

## 21. What would you do next?
*Slide: conclude*

**Answer (English).** Finish the Dangerzone convergence arm, run restart and optimizer probes, separate Dangerzone from the PDF wrap, and repeat on a second model such as Qwen2-VL-2B.

**Giải thích (tiếng Việt).** Hoàn tất hội tụ Dangerzone, thử khởi tạo lại, tách đóng góp Dangerzone, và lặp lại trên Qwen2-VL-2B.

## 22. Is the attacker realistic? Would they know the defense and the model?

**Answer (English).** This is a white-box setting: the attacker has the model weights and knows the defense. It is the standard way to test a defense, because secrecy is a weak protection. A black-box attacker is harder, and I did not test one.

**Giải thích (tiếng Việt).** Đây là kịch bản white-box: kẻ tấn công có trọng số mô hình và biết defense. Đó là cách kiểm tra chuẩn vì bí mật là lớp bảo vệ yếu. Kịch bản black-box khó hơn và chưa được kiểm tra.

## 23. What is the difference between final-iterate and best-so-far success?

**Answer (English).** Final iterate is whether the last image of the attack works. Best-so-far counts an image if any saved checkpoint worked. Best-so-far can only go up, and a gap between them means some successes were lost along the way.

**Giải thích (tiếng Việt).** Final-iterate: ảnh cuối của vòng lặp có thành công không. Best-so-far: ảnh có từng thành công ở checkpoint nào không. Khoảng cách nghĩa là có ảnh thành công rồi mất.

## 24. Why a linear surrogate for Dangerzone?

**Answer (English).** I fitted it from input and output pairs of the real tool, and a linear model reproduced the output at 48.9 dB on held-out images. It is a modeling choice, and a different surrogate could give a different attack strength.

**Giải thích (tiếng Việt).** Surrogate được fit từ cặp đầu vào và đầu ra của công cụ thật; mô hình tuyến tính tái tạo đầu ra ở 48,9 dB trên ảnh giữ lại. Đây là lựa chọn mô hình, surrogate khác có thể cho kết quả khác.

## 25. What does the lossless adapter mean?

**Answer (English).** To send an image through Dangerzone it must be in a PDF. My first PDF writer compressed the image as a JPEG 75. The lossless adapter embeds the pixels without compression, so JPEG is not hidden in the Dangerzone condition.

**Giải thích (tiếng Việt).** Dangerzone cần PDF. Adapter đầu nén ảnh thành JPEG 75. Adapter lossless nhúng pixel không nén, nên không còn JPEG ẩn.

## 26. Does the result mean Dangerzone is a bad tool?

**Answer (English).** No. It is built to neutralize malicious file content. I tested something it was not designed for. The result says the tested pipeline does not stop an attacker who accounts for it.

**Giải thích (tiếng Việt).** Không. Dangerzone sinh ra để chống mã độc trong tệp. Nghiên cứu kiểm tra thứ nó không được thiết kế cho.

## 27. Did you plan the analysis before seeing the data?

**Answer (English).** The main tests and the success rule for the confirmatory runs were registered before the runs. Changes made later, such as the exact-match metric and the equal-budget control, are marked as post hoc and not registered.

**Giải thích (tiếng Việt).** Các kiểm định chính được đăng ký trước. Thay đổi sau đó (exact match, kiểm soát cùng số bước) được đánh dấu là post hoc.

## 28. How does this relate to earlier work on adaptive attacks?

**Answer (English).** Adaptive evaluation is the recommended practice for defenses (for example Carlini and coauthors 2019, and Tramèr and coauthors 2020). My contribution is applying it to a real CDR tool and JPEG on a vision-language model. I do not claim a new attack.

**Giải thích (tiếng Việt).** Đánh giá adaptive là thực hành được khuyến nghị (Carlini 2019, Tramèr 2020). Đóng góp là áp dụng cho CDR thật và JPEG trên VLM. Không tuyên bố tấn công mới.

## 29. Could a different JPEG quality change the result?

**Answer (English).** Probably, and I only attacked JPEG 50 adaptively at full scale. A higher quality removes less of the perturbation, so I would expect it to be easier to attack. I did not test that.

**Giải thích (tiếng Việt).** Chỉ tấn công adaptive JPEG 50 ở quy mô đầy đủ. Chất lượng cao hơn loại bỏ ít nhiễu hơn nên có thể dễ bị tấn công hơn, nhưng chưa kiểm tra.

## 30. Why does the attack use 1/255 steps with random start?

**Answer (English).** Constant sign steps of 1/255 inside the epsilon ball are a standard PGD setup, and the random start avoids one fixed starting point. The same settings and seed are used for aware and unaware attackers.

**Giải thích (tiếng Việt).** Bước dấu cố định 1/255 và khởi tạo ngẫu nhiên là thiết lập PGD chuẩn. Cùng thiết lập và seed cho cả hai loại kẻ tấn công.

## 31. Are the numbers reproducible?

**Answer (English).** The analysis scripts regenerate every table from the stored run files, and checksums of the raw files are recorded. The GPU attacks themselves are not bit-reproducible, so rerunning an attack gives slightly different images.

**Giải thích (tiếng Việt).** Script phân tích tái tạo mọi bảng từ file chạy đã lưu, và có checksum. Bản thân tấn công trên GPU không tái lập từng bit.

