# Câu hỏi phản biện và trả lời

Trả lời bám theo dữ liệu. Nếu câu hỏi vượt ngoài dữ liệu, nói: "Mình chưa kiểm tra điều đó."

## 1. Đây có phải prompt injection không?
*Slide: background*

Chỉ theo nghĩa hẹp: kẻ tấn công đổi pixel để ép một đáp án đã chọn. Mình không kiểm tra chữ ẩn trong ảnh hay các kiểu prompt injection khác.

## 2. Epsilon 16/255 nghĩa là gì?
*Slide: background*

Mỗi kênh màu của mỗi pixel được đổi tối đa 16 trên 255 mức sáng. Đó là ngân sách nhiễu của kẻ tấn công.

## 3. Điểm mới của nghiên cứu là gì?
*Slide: objectives*

Mình không tuyên bố tấn công hay phòng thủ mới. Đóng góp là một đánh giá thực nghiệm có kiểm soát cho một công cụ CDR đã triển khai và JPEG, dưới tấn công biết cơ chế phòng thủ, trên một VLM.

## 4. Nghiên cứu liên quan thế nào với các công trình về tấn công thích ứng?
*Slide: related*

Đánh giá thích ứng là thực hành được khuyến nghị. Mình áp dụng nó cho một công cụ CDR thật và JPEG trên VLM. Mình đã mở và kiểm tra từng bài trích dẫn; danh sách nằm trong tài liệu literature_notes.

## 5. Input và output cụ thể là gì?
*Slide: io*

Input: một ảnh, câu hỏi cố định, từ mục tiêu, epsilon (8/255 hoặc 16/255), và một phòng thủ (không, JPEG 50, Dangerzone). Output: câu trả lời của mô hình, thành công hay không (so khớp chính xác), cùng tỷ lệ và kiểm định trên 200 ảnh.

## 6. Vì sao chọn Dangerzone và so với JPEG?
*Slide: defenses*

Dangerzone là một công cụ CDR thật mà mình chạy được. JPEG là phép biến đổi phổ biến đơn giản nhất, nên là baseline: nó cho biết CDR có thêm giá trị gì so với nén thông thường.

## 7. Dangerzone có được thiết kế để chống ảnh đối kháng không?
*Slide: defenses*

Không. Nó được thiết kế để vô hiệu hóa nội dung độc hại trong tệp. Mình kiểm tra một tác dụng phụ của nó.

## 8. Vì sao kẻ tấn công biết phòng thủ mạnh hơn?
*Slide: threat*

Bộ tối ưu nhìn thấy phòng thủ làm gì và chỉ giữ những thay đổi sống sót qua nó. Kẻ không biết lãng phí một phần ngân sách vào những thay đổi bị xóa.

## 9. Kẻ tấn công có thực tế không?
*Slide: threat*

Đây là kịch bản white-box, cách kiểm tra chuẩn vì giữ bí mật là lớp bảo vệ yếu. Kẻ tấn công black-box khó hơn và mình chưa kiểm tra.

## 10. PGD hoạt động thế nào?
*Slide: attack*

Lặp: tính gradient của loss theo pixel, đổi mỗi pixel một bước nhỏ theo dấu gradient, rồi kẹp lại trong giới hạn epsilon.

## 11. BPDA là gì?
*Slide: attack*

Khi phòng thủ không cho gradient, ta chạy phòng thủ thật ở chiều xuôi và dùng một xấp xỉ trơn ở chiều ngược để vẫn có gradient.

## 12. Làm sao biết surrogate đủ tốt?
*Slide: attack*

Trên ảnh giữ lại nó tái tạo đầu ra của công cụ thật ở 48,9 dB, và dọc nhiễu cuối đáp ứng của công cụ thật khớp surrogate với cosine trung vị 0,993 (16/255) và 0,977 (8/255). Giới hạn: đây là các hướng tấn công đã dùng, không phải gradient cục bộ của công cụ thật.

## 13. Bạn tự triển khai những phần nào?
*Slide: impl*

Pipeline thí nghiệm và lưu trữ, bộ bọc LLaVA khả vi, các adapter phòng thủ, tích hợp PGD với BPDA, fit và kiểm tra surrogate, điều phối Colab, đánh giá và thống kê, và kiểm tra tái lập. Các thuật toán nền và mô hình là có sẵn.

## 14. Nghiên cứu có mới không?
*Slide: impl*

Không có thuật toán mới. Phần mới nằm ở việc đánh giá có kiểm soát: so cùng 500 bước, tách bước JPEG ẩn, và kiểm tra bằng phòng thủ thật.

## 15. Vì sao chỉ 200 ảnh?
*Slide: setup*

Mỗi tấn công 500 bước mất khoảng 12 đến 15 phút mỗi ảnh trên T4 miễn phí. 200 ảnh cho khoảng tin cậy cỡ cộng trừ 6 điểm, đủ thấy hiệu ứng lớn nhưng không đủ cho hiệu ứng nhỏ.

## 16. Vì sao chọn ImageNet?
*Slide: setup*

Nhãn rõ, lớp quen thuộc, nên kiểm tra được câu trả lời trên ảnh sạch. Đây là benchmark thuận tiện, chưa phải môi trường triển khai thực.

## 17. Vì sao chọn LLaVA?
*Slide: setup*

Mã nguồn mở, tính được gradient từ đầu đến cuối, và chạy vừa GPU T4 miễn phí ở chế độ 4-bit. Hạn chế: chỉ một mô hình.

## 18. Làm sao xác nhận tấn công thành công?
*Slide: metrics*

Đáp án sau chuẩn hóa phải bằng đúng từ mục tiêu. Luật substring ban đầu tính thừa khoảng 10 trên 271 ca nên mình chuyển sang so khớp chính xác; kết luận không đổi.

## 19. Vì sao cần khoảng tin cậy và kiểm định?
*Slide: metrics*

Với 200 ảnh, một tỷ lệ như 73% có độ bất định. Khoảng tin cậy cho biết độ bất định đó, kiểm định cặp cho biết khác biệt có thể là ngẫu nhiên không. Không cái nào chứng minh kết quả đúng cho mô hình khác.

## 20. Bạn có đính chính báo cáo trước không?
*Slide: phase1*

Có. Một erratum ghi lại rằng điều kiện Dangerzone đầu tiên chứa JPEG 75, và 39 hàng baseline bị chấm trên pixel khác với mảng đã lưu. Kết luận không thay đổi.

## 21. Vì sao cần matched-budget?
*Slide: fixed*

Để chỉ khác nhau một yếu tố: biết hay không biết phòng thủ. Nếu số bước khác nhau, ta không biết hiệu ứng đến từ đâu.

## 22. Sao không tiếp tục từ các mảng 200 bước?
*Slide: fixed*

Mình đã thử với quy tắc đặt trước. Tấn công tiếp tục không tương đương tấn công chạy liền trên GPU, nên mình chạy lại từ đầu.

## 23. Kết quả có đáng tin về thống kê không?
*Slide: main*

Mình dùng McNemar chính xác theo cặp với Holm cho sáu kiểm định, cả sáu bác bỏ. Ví dụ +72,5 điểm cho Dangerzone ở 16/255, khoảng tin cậy 65,7 đến 78,2.

## 24. Bạn có khẳng định JPEG bền hơn Dangerzone không?
*Slide: analysis*

Chỉ cho tấn công đã thử: 500 bước, surrogate này, mô hình và tác vụ này. Tấn công vào JPEG vẫn còn tăng khi thêm bước, nên mình không khẳng định thứ tự đó đúng với kẻ tấn công mạnh hơn.

## 25. Vì sao 500 bước, và vì sao chưa hội tụ?
*Slide: converge*

500 bước chọn trước các lần chạy xác nhận vì chi phí GPU. Nghiên cứu hội tụ cho thấy thành công qua JPEG 50 vẫn tăng ở 2000 bước, nên mình báo cáo tỷ lệ ở ngân sách này và không khẳng định gì về giới hạn.

## 26. Hạn chế lớn nhất của nghiên cứu là gì?
*Slide: discuss*

Phạm vi hẹp (một mô hình, một tác vụ, một công cụ CDR) và tấn công chưa hội tụ, nên các kết luận về thứ tự giữa JPEG và Dangerzone chỉ đúng cho ngân sách và tấn công đã thử.

## 27. Đóng góp mới của nghiên cứu là gì?
*Slide: conclude*

Không có tấn công hay phòng thủ mới. Đóng góp là đánh giá thực nghiệm có kiểm soát cho CDR thật và JPEG dưới tấn công biết phòng thủ, kèm quy trình kiểm chứng và các giới hạn được nêu rõ.

## 28. Nếu tiếp tục nghiên cứu, bạn sẽ làm gì trước?
*Slide: future*

Hoàn tất nhánh hội tụ Dangerzone và tách đóng góp của Dangerzone khỏi bước đóng gói PDF, vì đó là hai điều làm hạn chế kết luận hiện tại nhiều nhất; sau đó lặp lại trên mô hình thứ hai.

