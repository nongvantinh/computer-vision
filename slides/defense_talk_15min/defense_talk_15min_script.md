# Lời thoại thuyết trình 15 phút (tiếng Việt)

Đọc theo thứ tự; mỗi mục khớp một slide của `defense_talk_15min.pptx`. Dòng *Chuyển* là câu nối sang slide kế tiếp.

## Slide 1: title (20 giây)

Xin chào thầy cô và các bạn. Mình là Nông Văn Tình. Hôm nay mình trình bày một câu hỏi: nếu ta làm sạch một bức ảnh trước khi đưa cho mô hình AI, liệu mô hình có an toàn hơn không, kể cả khi kẻ tấn công biết ta làm sạch bằng cách nào? Mình kiểm tra hai cách làm sạch: nén JPEG và công cụ Dangerzone.

*Chuyển:* Mình sẽ đi qua năm phần.

## Slide 2: agenda (20 giây)

Bài có năm phần. Đầu tiên là bối cảnh và vấn đề. Sau đó là phương pháp và phần mình đã triển khai. Rồi đến thiết lập thí nghiệm, kết quả và thảo luận, và cuối cùng là kết luận cùng hướng phát triển.

*Chuyển:* Bắt đầu với bối cảnh.

## Slide 3: problem (1 phút)

Mô hình thị giác-ngôn ngữ nhận một bức ảnh và một câu hỏi, rồi trả lời bằng chữ. Với ảnh bên trái, mô hình trả lời là fish. Ảnh bên phải đã bị đổi rất nhẹ ở từng pixel, mắt người gần như không thấy khác, nhưng mô hình giờ trả lời Shih-Tzu, đúng từ kẻ tấn công chọn trước. Vì câu trả lời phụ thuộc vào ảnh, ai kiểm soát được ảnh có thể ảnh hưởng điều mô hình nói. Các hệ thống thực tế thường xử lý ảnh trước, ví dụ nén lại hoặc dựng lại tệp, và hy vọng bước đó làm yếu những thay đổi này. Nhưng ta chưa thể mặc nhiên cho rằng nó chặn được kẻ tấn công biết chính bước đó. Câu hỏi của mình là: làm sạch nội dung có ngăn được thao túng đối kháng nhằm vào mô hình thị giác-ngôn ngữ một cách đáng tin cậy không?

*Chuyển:* Từ câu hỏi đó, mình đặt ra mục tiêu và xem nghiên cứu trước đã làm gì.

## Slide 4: objectives (1 phút)

Mục tiêu chính là đo xem JPEG và Dangerzone còn bảo vệ được bao nhiêu khi kẻ tấn công biết chúng. Mình đặt bốn câu hỏi: làm sạch có giảm tần suất tấn công thành công không; Dangerzone có tốt hơn nén JPEG thông thường không; chuyện gì xảy ra khi kẻ tấn công biết phòng thủ; và kết quả có phụ thuộc vào thời gian tối ưu không. Về nghiên cứu liên quan, tài liệu về đánh giá phòng thủ khuyến nghị thử bằng tấn công thích ứng, tức tấn công được thiết kế cho chính phòng thủ đó. JPEG đã được đề xuất làm phòng thủ, và đã có hệ thống CDR cho ảnh. Nhưng trong các bài mình đã đọc, mình chưa thấy bài nào đánh giá một công cụ CDR đã triển khai dưới tấn công biết phòng thủ trên một mô hình thị giác-ngôn ngữ. Đó là khoảng trống mình kiểm tra, trong phạm vi mô hình, tác vụ và hai trăm ảnh này.

*Chuyển:* Để làm điều đó, trước hết hệ thống phải rõ nhận vào gì và trả về gì.

## Slide 5: system (1 phút 20 giây)

Đây là hệ thống. Ở cấp mô hình, VLM nhận một ảnh và một câu hỏi và trả về một câu trả lời. Ở cấp cả hệ thống thí nghiệm, đầu vào gồm ảnh gốc, câu hỏi cố định, từ mục tiêu của kẻ tấn công, ngân sách nhiễu và cấu hình phòng thủ. Hệ thống tạo ảnh đối kháng, đưa ảnh qua phòng thủ, chạy mô hình, rồi chấm kết quả. Đầu ra gồm câu trả lời, việc tấn công thành công hay thất bại, độ chính xác trên ảnh sạch và các so sánh thống kê. Cần phân biệt: câu trả lời là đầu ra của mô hình, còn tỷ lệ thành công là đầu ra của cả hệ thống. Về kiến trúc, mỗi ảnh được tấn công một lần, mảng ảnh được lưu không mất dữ liệu, rồi dùng lại cho cả ba nhánh: không phòng thủ, JPEG và Dangerzone. Nhờ đó thêm một phòng thủ không phải tạo lại tấn công.

*Chuyển:* Hai nhánh phòng thủ này khác nhau thế nào? Mình giải thích ngay.

## Slide 6: defenses (1 phút)

Có hai cơ chế phòng thủ. JPEG là nén mất dữ liệu: nó bỏ các chi tiết tần số cao, và mình dùng chất lượng năm mươi. Dangerzone là công cụ vô hiệu hóa và tái tạo nội dung. Nó không phải mô hình học máy. Nó mở tệp trong sandbox, chuyển thành ảnh điểm thuần rồi dựng lại một tệp sạch. Nó được thiết kế để chống mã độc trong tệp, không phải để chống nhiễu pixel, nên mình chỉ kiểm tra một tác dụng phụ của nó. Một chi tiết rất quan trọng: để đưa ảnh vào Dangerzone ta cần đóng gói vào PDF, và bộ ghi PDF mặc định ngầm nén ảnh thành JPEG bảy mươi lăm. Vì vậy mình viết một adapter không nén. Mọi số liệu Dangerzone trong bài đều dùng adapter này.

*Chuyển:* Giờ ta có hai phòng thủ. Câu hỏi là kẻ tấn công nào sẽ thử chúng.

## Slide 7: method (1 phút 30 giây)

Có hai loại kẻ tấn công, và cả hai đều có trọng số mô hình. Loại thứ nhất không biết cơ chế phòng thủ. Nó tạo ảnh chỉ dựa trên mô hình, rồi ảnh mới bị làm sạch, và phần lớn thay đổi bị xóa. Hãy nghĩ đến việc sao một chiếc chìa khóa mà không biết ổ khóa đã được thay. Loại thứ hai biết phòng thủ và đưa nó vào quá trình tối ưu, giống như thử chìa khóa trên đúng ổ khóa mới. Cả hai dùng cùng một thuật toán, PGD: lặp năm trăm lần, đưa ảnh vào mô hình, đo xem câu trả lời còn cách từ mục tiêu bao xa, tính hướng đổi pixel làm khoảng cách giảm, đổi mỗi pixel một trên hai trăm năm mươi lăm, và giữ trong ngân sách. Khó khăn là JPEG và Dangerzone chặn mất gradient. Vì vậy kẻ tấn công biết phòng thủ dùng BPDA: chiều xuôi qua phòng thủ thật, chiều ngược qua một xấp xỉ trơn. Với Dangerzone, mình fit một mô hình thay thế tuyến tính để dẫn đường. Mô hình thay thế chỉ dẫn đường tối ưu. Mọi kết quả cuối đều được chấm qua Dangerzone thật.

*Chuyển:* Vậy phần nào của hệ thống này là công cụ có sẵn, và phần nào mình đã làm?

## Slide 8: impl (1 phút)

Mình muốn nói rõ phần nào có sẵn và phần nào mình làm. Có sẵn là mô hình LLaVA, tập ảnh ImageNet, công cụ Dangerzone, JPEG của Pillow, và các thuật toán PGD và BPDA. Mình không phát minh ra chúng. Phần mình làm trong dự án là: một pipeline thí nghiệm lưu kết quả theo từng công việc để chạy lại được; bộ bọc LLaVA để tính gradient ở chế độ bốn bit; các adapter phòng thủ, kể cả adapter không nén; việc tích hợp tấn công biết phòng thủ cùng mô hình thay thế đã được kiểm tra; hệ thống chạy và tiếp tục thí nghiệm trên Colab; phần chấm điểm, thống kê và biểu đồ; và việc phát hiện rồi sửa các yếu tố gây nhiễu, như bước JPEG ẩn. Mình cũng kiểm tra tái lập bằng checksum và hàng trăm bài kiểm thử tự động.

*Chuyển:* Với hệ thống đó, đây là cách mình thiết kế thí nghiệm.

## Slide 9: setup (1 phút)

Đây là thiết lập. Mô hình là LLaVA một phẩy năm chạy bốn bit. Dữ liệu là hai trăm ảnh ImageNet thuộc hai mươi lớp, mỗi ảnh có một từ mục tiêu khác lớp thật. Hai phòng thủ là JPEG năm mươi và Dangerzone. Hai ngân sách nhiễu là tám và mười sáu trên hai trăm năm mươi lăm. Quan trọng là cả hai kiểu tấn công đều có đúng năm trăm bước. Mình dùng hai trăm ảnh vì chi phí: mỗi tấn công mất mười hai đến mười lăm phút trên GPU miễn phí. Một tấn công thành công khi câu trả lời, sau khi chuẩn hóa, trùng đúng với từ mục tiêu. Ngoài tỷ lệ thành công, mình đo độ chính xác trên ảnh sạch, để biết phòng thủ có làm hỏng việc dùng bình thường không, và so sánh ghép cặp: mỗi ảnh được dùng với cả hai kẻ tấn công nên tự làm đối chứng.

*Chuyển:* Với thiết lập này, đây là những gì mình thấy đầu tiên, và vì sao nó gây hiểu lầm.

## Slide 10: phase1 (1 phút 20 giây)

Ở giai đoạn đầu kẻ tấn công không biết phòng thủ. Khi không có phòng thủ, tấn công thành công trên hai mươi mốt, năm mươi hai và một trăm linh bốn trong hai trăm ảnh. Sau JPEG hoặc Dangerzone, gần như không còn cái nào. Trông như một phòng thủ hoàn hảo, nhưng có hai vấn đề. Một, kẻ tấn công chưa biết phòng thủ. Hai, adapter đầu tiên của mình có một bước JPEG bảy mươi lăm ẩn, mà riêng nó đã loại hầu hết tấn công, nên kết quả không thể ghi cho Dangerzone. Mình ghi lại điều này trong một erratum. Vấn đề thứ ba là so sánh: bản đầu so tấn công năm trăm bước với tấn công chỉ hai trăm bước, nên trộn lẫn hai yếu tố. Mình chạy lại kẻ tấn công không biết phòng thủ với năm trăm bước. Nó mạnh: khi không có phòng thủ, nó thành công trên tám mươi ba phẩy năm phần trăm ảnh. Nhưng qua JPEG là không ảnh nào, và qua Dangerzone chỉ một ảnh. Từ đây, hai kẻ tấn công chỉ khác nhau ở một điểm: biết hay không biết phòng thủ.

*Chuyển:* Và đây là kết quả chính của thiết kế công bằng đó.

## Slide 11: main (2 phút)

Đây là kết quả chính. Cột xám là kẻ tấn công không biết phòng thủ, cột xanh là kẻ tấn công biết phòng thủ, đều năm trăm bước, hai trăm ảnh. Qua JPEG năm mươi, tỷ lệ thành công đi từ không lên tám phẩy năm phần trăm ở ngân sách nhỏ, và lên hai mươi mốt phần trăm ở ngân sách lớn. Qua Dangerzone, tỷ lệ đi từ nửa phần trăm lên hai mươi tám phần trăm, rồi lên bảy mươi ba phần trăm. Để đọc con số cuối cùng: với một trăm bốn mươi sáu trong hai trăm ảnh, đầu ra của Dangerzone thật khiến mô hình nói đúng từ của kẻ tấn công. Lý do là kẻ tấn công biết phòng thủ nhìn thấy phòng thủ làm gì và chỉ giữ những thay đổi sống sót qua nó, còn kẻ không biết lãng phí một phần ngân sách vào những thay đổi bị xóa. Cả sáu kiểm định ghép cặp đều có ý nghĩa sau hiệu chỉnh, nhưng mình cần nhắc rằng hiệu ứng tám phẩy năm điểm của JPEG là nhỏ. Trong các điều kiện mình đã thử, kẻ tấn công biết phòng thủ thành công nhiều hơn hẳn.

*Chuyển:* Vậy ta nên hiểu các con số này thế nào, và chúng giới hạn ở đâu?

## Slide 12: analysis (1 phút 30 giây)

Từ các con số đó mình rút ra bốn điều. Một, kẻ tấn công biết phòng thủ cải thiện tỷ lệ thành công ở cả hai phòng thủ. Hai, dưới tấn công này Dangerzone bị vượt qua dễ hơn JPEG năm mươi, hơn mười chín phẩy năm điểm ở ngân sách nhỏ và năm mươi hai điểm ở ngân sách lớn. Ba, mình không thể nói JPEG luôn tốt hơn CDR, vì hai phòng thủ được tấn công bằng hai xấp xỉ khác nhau, và vì thời gian tối ưu ảnh hưởng đến kết quả. Trên một tập con một trăm ảnh, tỷ lệ thành công qua JPEG năm mươi tăng từ hai mươi mốt phần trăm ở năm trăm bước lên hai mươi bảy ở một nghìn bước và ba mươi bảy ở hai nghìn bước. Mình đã đặt trước quy tắc rằng mức tăng trên mười lăm điểm nghĩa là năm trăm bước chưa đủ để kết luận xếp hạng, và nó được kích hoạt. Năm trăm bước là một ngân sách, không phải một giới hạn. Bốn, về tiện ích, độ chính xác trên ảnh sạch giữ nguyên, nhưng khoảng sáu đến tám phần trăm đáp án sạch bị đổi. Các hạn chế của mình là một mô hình, một tác vụ, một công cụ CDR, và tấn công chưa hội tụ.

*Chuyển:* Từ đó, mình tóm tắt những gì có thể kết luận.

## Slide 13: conclude (50 giây)

Mình kết luận như sau. Về đóng góp, mình so tấn công biết và không biết phòng thủ ở cùng năm trăm bước, chấm qua phòng thủ thật, phát hiện và sửa bước JPEG ẩn, và xây một pipeline có thể chạy lại. Thí nghiệm cho thấy kẻ tấn công biết phòng thủ thành công nhiều hơn hẳn, và Dangerzone bị vượt qua dễ hơn JPEG năm mươi dưới tấn công này. Kết luận quan trọng nhất: làm sạch nội dung không tự động bảo đảm độ bền trước thao túng đối kháng, nghĩa là sạch tệp và bền với tấn công là hai tính chất khác nhau. Nếu bạn xây một hệ thống lọc ảnh, đừng coi bộ lọc là phòng thủ đã được chứng minh cho đến khi thử nó trước một kẻ tấn công biết bộ lọc. Mình không kết luận CDR vô dụng, cũng không kết luận JPEG luôn tốt hơn.

*Chuyển:* Cuối cùng là hướng phát triển.

## Slide 14: future (40 giây)

Về hướng phát triển, mình chia theo trạng thái. Đã xong là so sánh năm trăm với năm trăm bước và nghiên cứu hội tụ cho JPEG. Đang chạy là nhánh hội tụ cho Dangerzone, mới có ba mươi trên một trăm ảnh, cùng các thử nghiệm khởi tạo lại. Còn dự kiến, và chưa có kết quả, là lặp lại trên mô hình khác như Qwen2-VL-2B, thử tấn công mạnh hơn, tách đóng góp của riêng Dangerzone khỏi bước đóng gói PDF, thêm công cụ CDR khác, và mở rộng sang các tấn công đa phương thức như chữ trong ảnh. Cảm ơn thầy cô và các bạn. Mình sẵn sàng trả lời câu hỏi.

*Chuyển:* Phần tài liệu tham khảo nằm ở slide cuối.

## Slide 15: refs (10 giây)

Đây là các tài liệu tham khảo. Cảm ơn thầy cô và các bạn.

*Chuyển:* Giữ slide kết luận khi trả lời câu hỏi.

---
Tổng lời thoại: 2162 từ (âm tiết). Ước tính 14 đến 15 phút ở 140 đến 160 từ mỗi phút (có ngắt nghỉ); chưa đọc thử thành tiếng.
