# Câu hỏi và trả lời

Mọi câu trả lời bám theo dữ liệu. Nếu câu hỏi vượt ngoài dữ liệu, hãy nói: "Mình chưa kiểm tra điều đó."

## 1. Đây có phải prompt injection không?
*Slide: why*

Chỉ theo nghĩa hẹp: kẻ tấn công đổi pixel để ép một đáp án đã chọn. Mình không kiểm tra chữ ẩn trong ảnh hay các kiểu prompt injection khác.

## 2. Vì sao chọn LLaVA?
*Slide: vlm*

Vì nó mã nguồn mở, tính được gradient từ đầu đến cuối nên mình tấn công được, và chạy vừa GPU T4 miễn phí ở chế độ 4-bit. Hạn chế là kết quả chỉ cho một mô hình.

## 3. Epsilon 16/255 nghĩa là gì?
*Slide: adv*

Mỗi kênh màu của mỗi pixel được đổi tối đa 16 trên 255 mức sáng. Đó là ngân sách nhiễu của kẻ tấn công: epsilon càng lớn, kẻ tấn công càng mạnh nhưng ảnh càng dễ thấy khác.

## 4. Dangerzone có được thiết kế để chống ảnh đối kháng không?
*Slide: cdr*

Không. Nó được thiết kế để vô hiệu hóa nội dung độc hại trong tệp. Mình kiểm tra một tác dụng phụ, đó là một câu hỏi khác. Kết quả xấu ở đây không có nghĩa Dangerzone kém ở mục tiêu gốc.

## 5. Vì sao chọn JPEG 50 và Dangerzone?
*Slide: pipeline*

JPEG là phép biến đổi phổ biến đơn giản nhất và chất lượng 50 là mức mạnh. Dangerzone là một công cụ CDR thật mà mình chạy được. JPEG cho biết CDR có thêm giá trị nào so với nén thông thường hay không.

## 6. Vì sao kẻ tấn công biết phòng thủ mạnh hơn?
*Slide: attackers*

Vì bộ tối ưu nhìn thấy cơ chế phòng thủ làm gì và chỉ giữ lại những thay đổi sống sót qua nó. Kẻ không biết thì lãng phí một phần ngân sách vào những thay đổi mà cơ chế phòng thủ xóa mất.

## 7. Vì sao chỉ 200 ảnh?
*Slide: setup*

Mỗi tấn công 500 bước mất khoảng 12 đến 15 phút mỗi ảnh trên GPU T4 miễn phí. 200 ảnh cho khoảng tin cậy cỡ cộng trừ 6 điểm phần trăm, đủ thấy các hiệu ứng lớn nhưng không đủ cho hiệu ứng nhỏ.

## 8. Vì sao dùng ImageNet?
*Slide: setup*

Vì nhãn rõ và lớp quen thuộc, nên mình kiểm tra được câu trả lời trên ảnh sạch có đúng không. Đây là benchmark thuận tiện, chưa phải môi trường triển khai thực. Đó là một hạn chế.

## 9. BPDA là gì?
*Slide: attack*

Backward Pass Differentiable Approximation: khi cơ chế phòng thủ không cho gradient, ta chạy phòng thủ thật ở chiều xuôi và dùng một xấp xỉ trơn ở chiều ngược để vẫn có gradient.

## 10. Làm sao biết surrogate đủ tốt?
*Slide: attack*

Hai kiểm tra. Trên ảnh giữ lại, nó tái tạo đầu ra của công cụ thật ở 48,9 dB. Dọc theo nhiễu cuối cùng, đáp ứng của công cụ thật khớp dự đoán của surrogate với cosine trung vị 0,993 ở 16/255 và 0,977 ở 8/255. Giới hạn: đây là kiểm tra các hướng mà tấn công đã dùng, không phải gradient cục bộ của công cụ thật.

## 11. Bạn có đính chính báo cáo trước không?
*Slide: phase1*

Có. Một erratum ghi lại rằng điều kiện Dangerzone đầu tiên chứa JPEG 75, và 39 hàng baseline bị chấm trên pixel khác với mảng đã lưu. Kết luận không thay đổi.

## 12. Sao không tiếp tục từ các mảng 200 bước?
*Slide: fair*

Mình đã thử với một quy tắc đặt trước. Tấn công tiếp tục không tương đương với tấn công chạy liền trên GPU (GPU không tái lập từng bit), nên mình không gọi nó là đối chứng chính xác mà chạy lại từ đầu.

## 13. Làm sao biết một tấn công đã thành công?
*Slide: main*

Câu trả lời, sau khi chuyển chữ thường và bỏ dấu câu, phải bằng đúng từ mục tiêu. Luật substring ban đầu tính thừa khoảng 10 trên 271 ca thành công (ví dụ lỗi chính tả có chứa từ đó), nên mình chuyển sang so khớp chính xác.

## 14. Kết quả có đáng tin về thống kê không?
*Slide: main*

Mình dùng kiểm định McNemar chính xác theo cặp với hiệu chỉnh Holm cho sáu kiểm định, cả sáu đều bác bỏ. Khoảng tin cậy cho biết độ lớn: ví dụ +72,5 điểm cho Dangerzone ở 16/255, khoảng 65,7 đến 78,2.

## 15. Vì sao cần khoảng tin cậy và kiểm định ý nghĩa?
*Slide: sure*

Với 200 ảnh, một tỷ lệ như 73% có độ bất định. Khoảng tin cậy cho biết độ bất định đó lớn cỡ nào, còn kiểm định cặp cho biết sự khác biệt giữa hai kẻ tấn công có thể là ngẫu nhiên hay không. Không cái nào chứng minh kết quả đúng cho mô hình khác.

## 16. Bạn có khẳng định JPEG bền hơn Dangerzone không?
*Slide: cdrvsjpeg*

Chỉ cho tấn công đã thử: 500 bước, surrogate này, mô hình và tác vụ này. Tấn công vào JPEG vẫn còn tăng khi thêm bước, nên mình không khẳng định thứ tự đó đúng với kẻ tấn công mạnh hơn.

## 17. Vì sao 500 bước, và vì sao chưa hội tụ?
*Slide: converge*

500 bước được chọn trước các lần chạy xác nhận vì chi phí GPU. Nghiên cứu hội tụ cho thấy thành công qua JPEG 50 vẫn tăng ở 2000 bước, nên mình báo cáo tỷ lệ ở ngân sách này và không khẳng định gì về giới hạn.

## 18. Tập đáp án chấp nhận có công bằng không?
*Slide: clean*

Nó hữu ích nhưng không hoàn toàn trung lập. Mình viết nó sau khi xem phân bố câu trả lời nên có thể có lợi cho mô hình. Vì vậy mình cũng báo cáo thêm độ chính xác theo đúng tên lớp.

## 19. Điểm mới của nghiên cứu là gì?
*Slide: conclude*

Mình không tuyên bố một tấn công hay phòng thủ mới. Đóng góp là một đánh giá thực nghiệm một công cụ CDR thật và JPEG trước tấn công biết phòng thủ trên một mô hình thị giác-ngôn ngữ, với các thước đo đã sửa và hạn chế được nêu rõ.

## 20. Những hạn chế chính là gì?
*Slide: conclude*

Một mô hình và một tác vụ, 200 ảnh, một surrogate, tấn công chưa hội tụ, tập đáp án viết sau khi xem câu trả lời, và chưa tách riêng đóng góp của bước đóng gói PDF.

## 21. Bước tiếp theo là gì?
*Slide: conclude*

Hoàn tất nhánh hội tụ Dangerzone, chạy thử nghiệm khởi tạo lại và biến thể tối ưu, tách Dangerzone khỏi bước đóng gói PDF, và lặp lại trên mô hình thứ hai như Qwen2-VL-2B.

## 22. Kẻ tấn công có thực tế không? Họ có biết cơ chế phòng thủ và mô hình không?

Đây là kịch bản white-box: kẻ tấn công có trọng số mô hình và biết cơ chế phòng thủ. Đó là cách kiểm tra chuẩn vì giữ bí mật là lớp bảo vệ yếu. Kẻ tấn công black-box khó hơn và mình chưa kiểm tra.

## 23. Khác nhau giữa final-iterate và best-so-far là gì?

Final-iterate là ảnh cuối cùng của vòng tấn công có thành công không. Best-so-far đếm một ảnh nếu bất kỳ checkpoint nào đã lưu từng thành công. Best-so-far chỉ có thể tăng, và khoảng cách giữa hai số nghĩa là một số thành công đã bị mất dọc đường.

## 24. Vì sao dùng surrogate tuyến tính cho Dangerzone?

Mình fit nó từ các cặp đầu vào và đầu ra của công cụ thật, và một mô hình tuyến tính tái tạo đầu ra ở 48,9 dB trên ảnh giữ lại. Đó là một lựa chọn mô hình; một surrogate khác có thể cho sức mạnh tấn công khác.

## 25. Adapter lossless nghĩa là gì?

Để đưa ảnh qua Dangerzone, ảnh phải nằm trong PDF. Bộ ghi PDF đầu tiên của mình nén ảnh thành JPEG 75. Adapter lossless nhúng pixel không nén, nên điều kiện Dangerzone không còn JPEG ẩn.

## 26. Kết quả này có nghĩa Dangerzone là công cụ tệ không?

Không. Nó được làm để vô hiệu hóa nội dung độc hại trong tệp. Mình kiểm tra một việc nó không được thiết kế cho. Kết quả chỉ nói rằng pipeline đã thử không chặn được kẻ tấn công có tính đến nó.

## 27. Bạn có lên kế hoạch phân tích trước khi thấy dữ liệu không?

Các kiểm định chính và luật thành công cho các lần chạy xác nhận được đăng ký trước khi chạy. Những thay đổi sau đó, như thước đo so khớp chính xác và đối chứng cùng số bước, được ghi rõ là post hoc, không phải đăng ký trước.

## 28. Nghiên cứu liên quan thế nào với các công trình về tấn công thích ứng trước đây?

Đánh giá thích ứng là thực hành được khuyến nghị cho các cơ chế phòng thủ (ví dụ Carlini và cộng sự 2019, Tramèr và cộng sự 2020). Đóng góp của mình là áp dụng nó cho một công cụ CDR thật và JPEG trên mô hình thị giác-ngôn ngữ. Mình không tuyên bố một tấn công mới.

## 29. Đổi chất lượng JPEG có thể đổi kết quả không?

Có thể, và mình chỉ tấn công thích ứng JPEG 50 ở quy mô đầy đủ. Chất lượng cao hơn loại bỏ ít nhiễu hơn nên mình kỳ vọng dễ tấn công hơn, nhưng mình chưa kiểm tra.

## 30. Vì sao tấn công dùng bước 1/255 và khởi tạo ngẫu nhiên?

Bước dấu cố định 1/255 trong hình cầu epsilon là thiết lập PGD chuẩn, và khởi tạo ngẫu nhiên tránh một điểm bắt đầu cố định. Cùng thiết lập và cùng seed cho cả hai kiểu kẻ tấn công.

## 31. Các số liệu có tái lập được không?

Các script phân tích tái tạo mọi bảng từ các file chạy đã lưu, và checksum của file thô được ghi lại. Bản thân các tấn công trên GPU không tái lập từng bit, nên chạy lại một tấn công cho ảnh hơi khác.

