# Lời thoại thuyết trình (tiếng Việt)

Đọc theo thứ tự. Mỗi mục khớp một slide trong `research_presentation.pptx`. [Bấm] là chỗ bấm để hiện nội dung tiếp theo.

## Slide 1: title

Xin chào các bạn. Mình là Nông Văn Tình, đây là bài làm của mình cho môn Thị giác máy tính nâng cao. Mình muốn bắt đầu bằng một câu hỏi. Nếu một hệ thống AI nhìn ảnh, liệu ta có thể bảo vệ nó bằng cách làm sạch ảnh trước không? Và chuyện gì xảy ra nếu kẻ tấn công biết chính xác ta làm sạch bằng cách nào? Mình đã thử với một mô hình thị giác-ngôn ngữ và hai cách làm sạch. Một là nén JPEG. Hai là một công cụ vệ sinh tài liệu tên là Dangerzone.

## Slide 2: why

Các mô hình thị giác-ngôn ngữ hiện được dùng để mô tả ảnh, đọc tài liệu và hỗ trợ khách hàng. Nếu kẻ tấn công sửa ảnh một chút mà ép được mô hình trả lời theo ý nó, thì ta không thể tin câu trả lời của mô hình nữa. Trong nghiên cứu này, mục tiêu của kẻ tấn công cố ý rất vô hại. Ta chỉ cố ép mô hình nói một từ đã chọn, ví dụ tên một giống chó, trong khi ảnh chụp thứ khác. Vậy đây là phép thử về thao túng đầu ra có mục tiêu. Nó không kiểm tra mọi kiểu prompt injection, và không liên quan đến nội dung có hại.

## Slide 3: vlm

Mô hình thị giác-ngôn ngữ nhận hai đầu vào: một bức ảnh và một câu hỏi bằng chữ. Nó trả về một câu trả lời bằng chữ. Mình dùng LLaVA 1.5 với bảy tỷ tham số, nén xuống bốn bit để chạy được trên GPU miễn phí. Câu hỏi luôn giống nhau: vật thể chính trong ảnh là gì, trả lời bằng một từ. Bên trong mô hình, một bộ mã hóa ảnh biến bức ảnh thành các token để mô hình ngôn ngữ đọc. Điều cần nhớ với ta rất đơn giản. Mỗi pixel đều có thể ảnh hưởng đến câu trả lời.

## Slide 4: adv

Đây là một ví dụ thật từ thí nghiệm. Bên trái là ảnh gốc con cá tench. Mô hình trả lời là fish. [Bấm] Ở giữa là phần thay đổi mà ta thêm vào, được phóng đại tám lần để các bạn nhìn thấy. [Bấm] Bên phải là ảnh bị tấn công. Với mắt người nó gần như giống hệt, nhưng mô hình giờ trả lời Shih-Tzu, đúng từ mà kẻ tấn công chọn. Thay đổi này nhỏ. Mỗi kênh màu chỉ đổi tối đa mười sáu trên hai trăm năm mươi lăm mức. Ví dụ này được chọn theo một quy tắc cố định, nên nó cho thấy cách tấn công hoạt động, không cho thấy tần suất thành công.

## Slide 5: cdr

Vô hiệu hóa và tái tạo nội dung, viết tắt là CDR, là một ý tưởng bảo mật cho các tệp không đáng tin. Thay vì cố phát hiện cái gì nguy hiểm, công cụ bỏ toàn bộ cấu trúc gốc của tệp và dựng một tệp mới, sạch, từ những gì ta nhìn thấy. Dangerzone làm việc này bằng cách mở tệp trong sandbox, chuyển thành ảnh điểm thuần, rồi dựng lại. [Bấm] Hãy chú ý nó được thiết kế để làm gì. Nó loại bỏ nội dung nguy hiểm trong tệp. [Bấm] Nó không được thiết kế để loại bỏ những thay đổi pixel nhỏ đánh lừa mô hình AI. Vì vậy câu hỏi của ta là liệu tác dụng phụ của nó có tình cờ giúp được hay không.

## Slide 6: question

Vậy câu hỏi trung tâm là: làm sạch tài liệu có bảo vệ được mô hình thị giác-ngôn ngữ trước ảnh đối kháng không? Mình chia thành bốn phần. Công cụ này có làm giảm tần suất tấn công thành công không? Nó có tốt hơn nén JPEG thông thường không? Chuyện gì xảy ra khi kẻ tấn công biết cơ chế phòng thủ? Và câu trả lời có phụ thuộc vào việc kẻ tấn công tối ưu lâu đến đâu không? Câu hỏi thứ ba hóa ra là quan trọng nhất.

## Slide 7: pipeline

Đây là ba đường mà một bức ảnh có thể đi qua trước khi mô hình nhìn thấy. Không phòng thủ thì ảnh đi thẳng vào. Với JPEG 50, ta nén ảnh ở chất lượng năm mươi. Với Dangerzone, đầu tiên ta đóng gói ảnh vào một tệp PDF mà không nén gì cả, sau đó Dangerzone chuyển nó thành ảnh điểm thuần, rồi mô hình mới nhìn thấy. Mình cần nói rõ một chi tiết. Adapter đầu tiên của mình đã ngầm nén ảnh thành JPEG khi tạo PDF. Mình đã sửa lỗi đó, và mọi số liệu Dangerzone trong bài này đều dùng adapter không nén.

## Slide 8: attackers

Đây là ý quan trọng nhất của bài. Có hai loại kẻ tấn công. Loại thứ nhất không biết cơ chế phòng thủ. Kẻ này tạo ảnh tấn công mà không biết có bước làm sạch nào, rồi ảnh mới bị làm sạch. Hãy nghĩ đến việc sao một chiếc chìa khóa mà không biết ổ khóa đã bị thay. [Bấm] Phần lớn thay đổi bị xóa. Loại thứ hai biết cơ chế phòng thủ. Kẻ này biết bước làm sạch và tạo ảnh sao cho nó vẫn có tác dụng sau khi bị làm sạch. Giống như thử chìa khóa trên đúng ổ khóa mới. [Bấm] Thay đổi được thiết kế để sống sót. Một cơ chế phòng thủ chỉ chặn được kẻ tấn công thứ nhất thì chưa được chứng minh là an toàn.

## Slide 9: setup

Đây là phần thiết lập. Mô hình là LLaVA 1.5. Mình dùng hai trăm ảnh ImageNet thuộc hai mươi lớp, mỗi lớp mười ảnh. Mỗi ảnh có một từ mục tiêu khác với lớp thật của nó. Hai cơ chế phòng thủ là JPEG 50 và Dangerzone với adapter không nén. Mình thử hai ngân sách nhiễu, tám và mười sáu trên hai trăm năm mươi lăm. Cả hai kiểu kẻ tấn công đều có đúng năm trăm bước tối ưu. Một cuộc tấn công chỉ được tính là thành công nếu câu trả lời của mô hình trùng khớp đúng với từ mục tiêu, sau khi chuyển chữ thường và bỏ dấu câu. Mọi thứ đều được chấm qua cơ chế phòng thủ thật.

## Slide 10: attack

Bây giờ, cuộc tấn công hoạt động thế nào? Ta lặp một vòng năm trăm lần. [Bấm] Đưa ảnh cho mô hình. Đo xem câu trả lời còn cách từ mục tiêu bao xa. [Bấm] Tính xem đổi pixel theo hướng nào thì khoảng cách giảm. [Bấm] Đổi mỗi pixel một chút xíu theo hướng đó. [Bấm] Và luôn ở trong ngân sách. Phương pháp này gọi là PGD. Khó khăn là JPEG và Dangerzone chặn mất gradient. Vì vậy kẻ tấn công dùng một xấp xỉ cho bước ngược, gọi là BPDA. Với JPEG, chiều xuôi dùng bộ nén thật. Với Dangerzone, mình fit một mô hình thay thế tuyến tính đơn giản. Mô hình thay thế này chỉ dẫn đường cho việc tối ưu. Mọi kết quả cuối cùng đều được chấm qua Dangerzone thật.

## Slide 11: phase1

Mình giải thích vì sao các kết quả đầu tiên gây hiểu lầm. Ở giai đoạn đầu, kẻ tấn công không biết cơ chế phòng thủ. Khi không có phòng thủ, tấn công thành công trên 21, 52 và 104 trong 200 ảnh ở ba mức ngân sách. Sau JPEG hoặc Dangerzone, gần như không còn cái nào. Trông như một cơ chế phòng thủ hoàn hảo. [Bấm] Nhưng kẻ tấn công không biết cơ chế phòng thủ. [Bấm] Và adapter Dangerzone đầu tiên của mình có một bước JPEG ẩn, mà riêng bước đó đã loại gần hết các tấn công. Vậy kết quả tốt này không thể ghi cho Dangerzone. Một kết quả trông đẹp vẫn có thể dẫn đến kết luận sai.

## Slide 12: fair

Bây giờ là một phép so sánh công bằng. Phiên bản đầu của mình so một tấn công biết phòng thủ năm trăm bước với một tấn công không biết phòng thủ chỉ hai trăm bước. Như vậy trộn lẫn hai thứ: việc biết phòng thủ và việc có nhiều bước hơn. Vì thế mình chạy lại tấn công không biết phòng thủ với năm trăm bước, từ đầu. [Bấm] Đây là một kẻ tấn công mạnh. Khi không có phòng thủ, nó thành công trên tám mươi ba phần trăm số ảnh ở mười sáu trên hai trăm năm mươi lăm. Nhưng qua JPEG 50, nó không thành công trên ảnh nào trong hai trăm ảnh, và qua Dangerzone chỉ một ảnh. Kết quả chính của bài so năm trăm bước với năm trăm bước.

## Slide 13: main

Đây là kết quả chính. Các cột xám, gần như không thấy, là kẻ tấn công bỏ qua cơ chế phòng thủ. [Bấm] Các cột cam là kẻ tấn công biết cơ chế phòng thủ. Qua JPEG 50, tỷ lệ thành công đi từ không lên tám phẩy năm phần trăm ở ngân sách nhỏ, và từ không lên hai mươi mốt phần trăm ở ngân sách lớn. Qua Dangerzone, tỷ lệ đi từ nửa phần trăm lên hai mươi tám phần trăm, rồi lên bảy mươi ba phần trăm. [Bấm] Để đọc con số cuối: với một trăm bốn mươi sáu trong hai trăm ảnh, đầu ra của Dangerzone thật khiến mô hình nói đúng từ của kẻ tấn công. Cả sáu kiểm định cặp đều có ý nghĩa sau hiệu chỉnh. Một lưu ý: hiệu ứng tám phẩy năm điểm của JPEG là nhỏ. Một cuộc tấn công tính đến cơ chế phòng thủ thành công nhiều hơn hẳn, trong các điều kiện mình đã thử.

## Slide 14: sure

Một lời nhanh về mức độ chắc chắn. Các kiểm định đều ghép cặp. Mỗi ảnh được dùng hai lần, một lần với mỗi kẻ tấn công, nên mỗi ảnh tự làm đối chứng của chính nó. Kiểm định McNemar chính xác chỉ nhìn vào các ảnh mà hai kẻ tấn công cho kết quả khác nhau. Tiếp theo là khoảng tin cậy. Với Dangerzone ở ngân sách lớn, tỷ lệ thành công là bảy mươi ba phần trăm, và khoảng tin cậy chín mươi lăm phần trăm chạy từ khoảng sáu mươi sáu đến bảy mươi chín. Vì mình chạy sáu kiểm định, mình dùng hiệu chỉnh Holm để một kết quả may mắn khó bị tính hơn. [Bấm] Nhưng có ý nghĩa thống kê cũng có giới hạn. Nó nói rằng hiệu ứng khó là do ngẫu nhiên trên hai trăm ảnh này. Nó không nói hiệu ứng lớn, và không nói nó đúng cho các mô hình khác.

## Slide 15: cdrvsjpeg

Dangerzone có thắng JPEG không? Trong thí nghiệm này, câu trả lời là không. Trước kẻ tấn công biết cơ chế phòng thủ, tỷ lệ thành công qua Dangerzone cao hơn qua JPEG 50 là mười chín phẩy năm điểm ở ngân sách nhỏ, [Bấm] và năm mươi hai điểm ở ngân sách lớn. [Bấm] Cả hai chênh lệch đều có ý nghĩa. Nhưng mình không thể nói JPEG luôn tốt hơn CDR. Hai cơ chế được tấn công bằng hai xấp xỉ khác nhau, và tấn công vào JPEG chưa hội tụ, như các bạn sẽ thấy ngay sau đây. Phát biểu trung thực hẹp hơn. Với kẻ tấn công này, và ngân sách này, Dangerzone dễ bị vượt qua hơn JPEG 50.

## Slide 16: converge

Nếu kẻ tấn công cứ tiếp tục thì sao? Trên một tập con một trăm ảnh, qua JPEG 50 ở mười sáu trên hai trăm năm mươi lăm, tỷ lệ thành công là hai mươi mốt phần trăm sau năm trăm bước, [Bấm] hai mươi bảy sau một nghìn bước, [Bấm] và ba mươi bảy sau hai nghìn bước. Các cột đậm đếm một ảnh nếu nó từng thành công ở bất kỳ checkpoint nào. Khoảng cách giữa các cột nghĩa là có ảnh thành công rồi sau đó mất. Mình đã đặt trước một quy tắc. Nếu thành công ở hai nghìn bước vượt năm trăm bước hơn mười lăm điểm, thì ngân sách năm trăm bước không đủ để kết luận về xếp hạng. Mức tăng là mười sáu điểm, nên quy tắc được kích hoạt. Năm trăm bước là một ngân sách, không phải một giới hạn. Nhánh Dangerzone của nghiên cứu này vẫn đang chạy.

## Slide 17: clean

Còn các ảnh bình thường, không bị tấn công thì sao? Một cơ chế phòng thủ không được làm hỏng việc dùng bình thường. Mình đo ba thứ. Thứ nhất, độ chính xác theo một tập đáp án chấp nhận: sáu mươi tám phẩy năm phần trăm khi không phòng thủ, và giữ nguyên với JPEG 50 hay Dangerzone. Thứ hai, độ chính xác theo đúng tên lớp, chỉ khoảng mười ba phần trăm vì mô hình nói dog cho hầu hết các giống chó. Thứ ba, độ giữ nguyên: bao nhiêu lần đáp án sạch không đổi. JPEG 50 giữ chín mươi hai phần trăm, Dangerzone chín mươi ba phẩy năm. Một hạn chế: mình viết tập đáp án chấp nhận sau khi đã thấy câu trả lời của mô hình, và mình công bố điều đó.

## Slide 18: conclude

Mình tách riêng điều thí nghiệm cho thấy và điều nó không cho thấy. Nó cho thấy ba điều. Kẻ tấn công biết cơ chế phòng thủ thành công nhiều hơn hẳn, qua cả JPEG 50 và Dangerzone không nén. [Bấm] Dưới tấn công này, Dangerzone dễ bị vượt qua hơn JPEG 50. [Bấm] Và tỷ lệ thành công phụ thuộc vào việc kẻ tấn công tối ưu lâu đến đâu. Nó không cho thấy mọi công cụ CDR đều thất bại. Nó không cho thấy JPEG luôn tốt hơn. Nó không bao phủ mọi kiểu prompt injection, và chỉ giới hạn trong một mô hình, một tác vụ và các thiết lập tấn công này. Một số kiểm tra khác vẫn đang chạy hoặc còn dự kiến.

## Slide 19: takeaway

Thông điệp cần mang về là thế này. Làm sạch một bức ảnh không đồng nghĩa với làm cho mô hình AI bền vững trước thao túng đối kháng. Nếu bạn xây một hệ thống lọc ảnh trước khi mô hình nhìn thấy, đừng coi bộ lọc đó là một cơ chế phòng thủ đã được chứng minh, cho đến khi bạn thử nó trước một kẻ tấn công biết bộ lọc. Và đây không phải lời chê Dangerzone. Nó được làm cho một công việc khác. Đây là lời khuyên về cách đánh giá các cơ chế phòng thủ.

## Slide 20: questions

Cảm ơn các bạn đã lắng nghe. Mình sẵn sàng trả lời câu hỏi. Mình cũng có các slide phụ về thống kê, về cách kiểm tra surrogate, và về các thí nghiệm nào vẫn đang chạy.

## Slide phụ: a1

Đây là slide phụ về thống kê. Mình dùng kiểm định McNemar chính xác cho các kết quả ghép cặp, khoảng tin cậy Newcombe cho hiệu ghép cặp, và hiệu chỉnh Holm trên cả sáu kiểm định. Bảng cho thấy từng hiệu số, khoảng tin cậy và giá trị p đã hiệu chỉnh.

## Slide phụ: a2

Đây là slide phụ về surrogate. Trên các ảnh giữ lại, surrogate khớp đầu ra của Dangerzone thật ở khoảng bốn mươi tám đê-xi-ben. Dọc theo nhiễu cuối cùng, đáp ứng của công cụ thật khớp với surrogate với cosine trung vị không phẩy chín chín ba ở ngân sách lớn. Baseline đồng nhất cho khoảng không phẩy bảy tám. Điều này không chứng minh gradient cục bộ giống nhau.

## Slide phụ: a3

Đây là slide phụ về trạng thái. Đã xong: kiểm soát không biết phòng thủ năm trăm bước, việc chấm qua Dangerzone thật, phân tích so sánh năm trăm với năm trăm, và nghiên cứu hội tụ JPEG 50. Đang chạy hoặc dự kiến: chấm checkpoint qua JPEG 50 thật, nhánh hội tụ Dangerzone, các thử nghiệm khởi tạo lại và biến thể tối ưu, tách đóng góp Dangerzone, và một mô hình thứ hai. Không mục nào trong số này nằm trong các bảng kết quả.

---
Số từ phần bài chính: 2451. Với 160 đến 190 từ (âm tiết) mỗi phút, khoảng 13 đến 15 phút.
