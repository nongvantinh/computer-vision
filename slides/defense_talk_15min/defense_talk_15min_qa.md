# Câu hỏi phản biện và trả lời

Trả lời bám theo dữ liệu. Nếu câu hỏi vượt ngoài dữ liệu, nói: "Mình chưa kiểm tra điều đó."

## 1. Đây có phải prompt injection không?
*Slide: problem*

Chỉ theo nghĩa hẹp: kẻ tấn công đổi pixel để ép một đáp án đã chọn. Mình không kiểm tra chữ ẩn trong ảnh hay các kiểu prompt injection khác.

## 2. Vì sao chọn LLaVA?
*Slide: problem*

Mã nguồn mở, tính được gradient từ đầu đến cuối, chạy vừa GPU T4 miễn phí ở chế độ 4-bit. Hạn chế: chỉ một mô hình.

## 3. Điểm mới của nghiên cứu là gì?
*Slide: objectives*

Không có tấn công hay phòng thủ mới. Đóng góp là đánh giá thực nghiệm có kiểm soát cho một công cụ CDR đã triển khai và JPEG dưới tấn công biết phòng thủ, kèm quy trình kiểm chứng và giới hạn nêu rõ.

## 4. Nghiên cứu liên quan thế nào?
*Slide: objectives*

Đánh giá thích ứng là thực hành được khuyến nghị. Mình áp dụng nó cho CDR thật và JPEG trên VLM. Mỗi bài trích dẫn đã được mở và kiểm tra bản ghi arXiv.

## 5. Input và output cụ thể là gì?
*Slide: system*

Input: một ảnh, câu hỏi cố định, từ mục tiêu, epsilon và một phòng thủ. Output: câu trả lời, thành công hay không (so khớp chính xác), cùng tỷ lệ và kiểm định trên 200 ảnh.

## 6. Vì sao chọn Dangerzone và so với JPEG?
*Slide: defenses*

Dangerzone là công cụ CDR thật mà mình chạy được. JPEG là baseline đơn giản nhất, cho biết CDR thêm giá trị gì so với nén thông thường.

## 7. Dangerzone có được thiết kế để chống ảnh đối kháng không?
*Slide: defenses*

Không. Nó chống mã độc trong tệp. Kết quả xấu ở đây không có nghĩa nó kém ở mục tiêu gốc.

## 8. PGD hoạt động thế nào?
*Slide: method*

Lặp: tính gradient của loss theo pixel, đổi mỗi pixel một bước nhỏ theo dấu gradient, rồi kẹp lại trong giới hạn epsilon.

## 9. BPDA là gì?
*Slide: method*

Backward Pass Differentiable Approximation: chạy phòng thủ thật ở chiều xuôi và dùng một xấp xỉ trơn ở chiều ngược để vẫn có gradient.

## 10. Làm sao biết surrogate đủ tốt?
*Slide: method*

48,9 dB trên ảnh giữ lại, và dọc nhiễu cuối đáp ứng của công cụ thật khớp surrogate với cosine trung vị 0,993 và 0,977. Giới hạn: đây là các hướng tấn công đã dùng, không phải gradient cục bộ.

## 11. Vì sao kẻ tấn công biết phòng thủ mạnh hơn?
*Slide: method*

Bộ tối ưu nhìn thấy phòng thủ làm gì và chỉ giữ những thay đổi sống sót qua nó. Kẻ không biết lãng phí một phần ngân sách vào những thay đổi bị xóa.

## 12. Bạn tự triển khai những phần nào?
*Slide: impl*

Pipeline và lưu trữ, bộ bọc LLaVA khả vi, adapter phòng thủ, tích hợp PGD với BPDA, surrogate, điều phối Colab, đánh giá và thống kê, kiểm tra tái lập. Thuật toán nền và mô hình là có sẵn.

## 13. Nghiên cứu có mới không?
*Slide: impl*

Không có thuật toán mới. Phần mới là đánh giá có kiểm soát: cùng 500 bước, tách bước JPEG ẩn, chấm qua phòng thủ thật.

## 14. Vì sao chỉ 200 ảnh?
*Slide: setup*

Mỗi tấn công 500 bước mất khoảng 12 đến 15 phút mỗi ảnh trên T4. 200 ảnh cho khoảng tin cậy cỡ cộng trừ 6 điểm, đủ thấy hiệu ứng lớn nhưng không đủ cho hiệu ứng nhỏ.

## 15. Vì sao chọn ImageNet?
*Slide: setup*

Nhãn rõ, lớp quen thuộc, nên kiểm tra được câu trả lời trên ảnh sạch. Đây là benchmark thuận tiện, chưa phải môi trường thực.

## 16. Làm sao xác nhận tấn công thành công?
*Slide: setup*

Đáp án sau chuẩn hóa phải bằng đúng từ mục tiêu. Luật substring ban đầu tính thừa khoảng 10 trên 271 ca nên mình chuyển sang so khớp chính xác; kết luận không đổi.

## 17. Vì sao cần khoảng tin cậy và kiểm định?
*Slide: setup*

Với 200 ảnh, một tỷ lệ như 73% có độ bất định. Khoảng tin cậy cho biết độ bất định, kiểm định cặp cho biết khác biệt có thể là ngẫu nhiên không. Không cái nào chứng minh kết quả đúng cho mô hình khác.

## 18. Vì sao cần matched-budget?
*Slide: phase1*

Để hai kẻ tấn công chỉ khác nhau một yếu tố là biết hay không biết phòng thủ. Nếu số bước khác nhau, ta không biết hiệu ứng đến từ đâu.

## 19. Sao không tiếp tục từ các mảng 200 bước?
*Slide: phase1*

Mình đã thử với quy tắc đặt trước. Tấn công tiếp tục không tương đương tấn công chạy liền trên GPU, nên mình chạy lại từ đầu.

## 20. Bạn có đính chính báo cáo trước không?
*Slide: phase1*

Có. Một erratum ghi rằng điều kiện Dangerzone đầu chứa JPEG 75 và 39 hàng baseline bị chấm trên pixel khác với mảng đã lưu. Kết luận không đổi.

## 21. Kết quả có đáng tin về thống kê không?
*Slide: main*

Mình dùng McNemar chính xác theo cặp với Holm cho sáu kiểm định, cả sáu bác bỏ. Ví dụ +72,5 điểm cho Dangerzone ở 16/255, khoảng tin cậy 65,7 đến 78,2. Ý nghĩa thống kê không có nghĩa là hiệu ứng lớn hay đúng cho mô hình khác.

## 22. 73% nghĩa là gì?
*Slide: main*

146 trong 200 ảnh cho đúng từ mục tiêu sau khi đi qua Dangerzone thật, ở epsilon 16/255 với tấn công biết phòng thủ 500 bước.

## 23. Bạn có khẳng định JPEG bền hơn Dangerzone không?
*Slide: analysis*

Chỉ cho tấn công đã thử: 500 bước, surrogate này, mô hình và tác vụ này. Tấn công vào JPEG vẫn còn tăng khi thêm bước, nên mình không khẳng định thứ tự đó đúng với kẻ tấn công mạnh hơn.

## 24. Vì sao 500 bước, và vì sao chưa hội tụ?
*Slide: analysis*

500 bước chọn trước các lần chạy xác nhận vì chi phí GPU. Nghiên cứu hội tụ cho thấy thành công qua JPEG 50 vẫn tăng ở 2000 bước, nên mình báo cáo tỷ lệ ở ngân sách này và không khẳng định gì về giới hạn.

## 25. Tập đáp án chấp nhận có công bằng không?
*Slide: analysis*

Nó hữu ích nhưng không hoàn toàn trung lập: mình viết nó sau khi xem phân bố câu trả lời nên có thể có lợi cho mô hình. Vì vậy mình cũng báo cáo độ chính xác theo đúng tên lớp.

## 26. Hạn chế lớn nhất của nghiên cứu là gì?
*Slide: analysis*

Phạm vi hẹp (một mô hình, một tác vụ, một công cụ CDR) và tấn công chưa hội tụ, nên kết luận về thứ tự giữa JPEG và Dangerzone chỉ đúng cho ngân sách và tấn công đã thử.

## 27. Đóng góp mới của nghiên cứu là gì?
*Slide: conclude*

Không có tấn công hay phòng thủ mới. Đóng góp là đánh giá thực nghiệm có kiểm soát cho CDR thật và JPEG dưới tấn công biết phòng thủ, kèm quy trình kiểm chứng và các giới hạn nêu rõ.

## 28. Nếu tiếp tục nghiên cứu, bạn làm gì trước?
*Slide: future*

Hoàn tất nhánh hội tụ Dangerzone và tách đóng góp Dangerzone khỏi bước đóng gói PDF, vì hai điều này hạn chế kết luận nhiều nhất; sau đó lặp lại trên mô hình thứ hai.

