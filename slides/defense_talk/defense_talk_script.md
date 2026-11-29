# Lời thoại thuyết trình (tiếng Việt)

Đọc theo thứ tự; mỗi mục khớp một slide của `defense_talk.pptx`. Câu cuối mỗi mục là câu chuyển.

## Slide 1: title

Xin chào thầy cô và các bạn. Mình là Nông Văn Tình. Hôm nay mình trình bày đề tài của môn Thị giác máy tính nâng cao: liệu việc làm sạch một bức ảnh có đủ để bảo vệ một mô hình AI hiểu ảnh trước thao túng đối kháng hay không, đặc biệt khi kẻ tấn công biết ta làm sạch bằng cách nào. Mình kiểm tra hai cách làm sạch: nén JPEG và một công cụ vệ sinh tài liệu tên là Dangerzone.

*Chuyển:* Trước hết, mình giải thích vì sao câu hỏi này quan trọng.

## Slide 2: background

Mô hình thị giác-ngôn ngữ, viết tắt là VLM, nhận hai thứ: một bức ảnh và một câu hỏi bằng chữ, rồi trả lời bằng chữ. Mình dùng LLaVA 1.5. Với ảnh con cá bên trái, mô hình trả lời là fish. Bây giờ nhìn ảnh bên phải. Với mắt người nó gần như giống hệt, nhưng đã bị thay đổi rất nhỏ ở từng pixel, và mô hình trả lời Shih-Tzu, một giống chó. Đó là từ mà kẻ tấn công chọn trước. Vì mô hình đọc câu trả lời từ ảnh, nên nếu ai đó kiểm soát được ảnh, họ có thể ảnh hưởng đến điều mô hình nói. Ví dụ này được chọn theo một quy tắc cố định, để minh họa cách tấn công, không phải để cho biết tần suất.

*Chuyển:* Vậy người ta thường làm gì để giảm rủi ro này? Đó là vấn đề mình muốn đặt ra.

## Slide 3: problem

Vấn đề của đề tài như sau. Các hệ thống thực tế thường xử lý ảnh trước khi đưa vào mô hình, ví dụ nén lại hoặc dùng công cụ dựng lại tệp để loại nội dung nguy hiểm. Người ta hy vọng những bước đó cũng làm yếu các thay đổi pixel đối kháng. Nhưng một thay đổi nhỏ có thể tác động đến câu trả lời, và ta chưa thể mặc nhiên kết luận rằng bước làm sạch chặn được kẻ tấn công biết chính bước đó. Vì vậy câu hỏi của mình là: làm sạch nội dung có ngăn được thao túng đối kháng nhằm vào mô hình thị giác-ngôn ngữ một cách đáng tin cậy không?

*Chuyển:* Từ câu hỏi chung này, mình đặt ra mục tiêu và các câu hỏi nghiên cứu cụ thể.

## Slide 4: objectives

Mục tiêu chính là đo xem JPEG và Dangerzone còn bảo vệ được bao nhiêu khi kẻ tấn công biết chúng. Để làm việc đó mình đặt bốn câu hỏi. Một: làm sạch có giảm tần suất tấn công thành công không. Hai: Dangerzone có tốt hơn nén JPEG thông thường không. Ba: chuyện gì xảy ra khi kẻ tấn công biết cơ chế phòng thủ. Bốn: kết quả có phụ thuộc vào việc kẻ tấn công tối ưu lâu đến đâu không. Về phạm vi, mình dùng một mô hình, hai trăm ảnh, và chỉ xét việc ép mô hình nói một từ vô hại đã chọn trước. Mình không kiểm tra nội dung có hại hay mọi kiểu prompt injection.

*Chuyển:* Trước khi vào phương pháp, mình điểm nhanh các nghiên cứu liên quan để thấy khoảng trống.

## Slide 5: related

Các nghiên cứu liên quan chia thành bốn hướng. Về đánh giá thích ứng, Carlini và cộng sự năm hai nghìn không trăm mười chín, và Tramèr và cộng sự năm hai nghìn không trăm hai mươi, khuyến nghị rằng một phòng thủ phải được thử bằng tấn công được thiết kế cho chính nó. Về biến đổi đầu vào, nén JPEG đã được đề xuất làm phòng thủ, và Räber và cộng sự thử tấn công thích ứng vào phòng thủ dựa trên nén trên ảnh. Về mô hình thị giác-ngôn ngữ, Zhang và cộng sự tấn công VLM qua nén token. Còn Dangerzone là một công cụ CDR dùng trong thực tế. Trong các bài mình đã đọc, mình chưa thấy bài nào đánh giá một công cụ CDR đã triển khai dưới tấn công biết cơ chế phòng thủ trên VLM. Đó là khoảng trống mà nghiên cứu này kiểm tra, và mình nói rõ là phạm vi tìm kiếm của mình chưa đầy đủ.

*Chuyển:* Với khoảng trống đó, bây giờ mình cho thấy hệ thống thí nghiệm nhận vào gì và trả về gì.

## Slide 6: io

Đây là slide quan trọng để hiểu hệ thống, và có hai cấp độ. Ở cấp mô hình, VLM nhận một ảnh và một câu hỏi, và trả về một câu trả lời. Ở cấp hệ thống thí nghiệm, đầu vào gồm năm thứ: ảnh gốc, câu hỏi, từ mục tiêu của kẻ tấn công, giới hạn thay đổi pixel và cấu hình phòng thủ. Hệ thống xử lý bốn bước: tạo ảnh đối kháng, đưa ảnh qua phòng thủ, chạy mô hình, rồi chấm kết quả. Đầu ra gồm câu trả lời của mô hình, việc tấn công thành công hay thất bại, độ chính xác trên ảnh sạch, và các so sánh thống kê. Cần phân biệt: câu trả lời là đầu ra của mô hình, còn tỷ lệ thành công là đầu ra của cả hệ thống thí nghiệm.

*Chuyển:* Tiếp theo là sơ đồ kiến trúc: các khối này nối với nhau như thế nào trong code.

## Slide 7: arch

Đây là kiến trúc thực tế của hệ thống. Ta bắt đầu từ tập hai trăm ảnh. Bộ tạo tấn công tạo ảnh đối kháng cho từng ảnh và từng ngân sách nhiễu. Ảnh đó đi qua một trong ba nhánh: không phòng thủ, JPEG 50, hoặc Dangerzone. Sau đó mô hình LLaVA trả lời, hệ thống chấm kết quả, và cuối cùng ta phân tích thống kê. Một chi tiết kỹ thuật: ảnh tấn công được lưu ra đĩa không mất dữ liệu, rồi được đọc lại cho mọi phòng thủ, nên thêm một phòng thủ không phải tạo lại tấn công. Mỗi công việc ghi kết quả riêng, nên khi phiên Colab bị ngắt, ta chỉ mất tối đa một công việc.

*Chuyển:* Hai nhánh phòng thủ này khác nhau thế nào? Mình giải thích ở slide sau.

## Slide 8: defenses

Có hai cơ chế phòng thủ. JPEG là nén mất dữ liệu: nó loại bỏ chi tiết tần số cao, và mình dùng chất lượng năm mươi. Dangerzone là một công cụ vô hiệu hóa và tái tạo nội dung, viết tắt là CDR. Nó không phải mô hình học máy. Nó mở tệp trong một sandbox, chuyển thành ảnh điểm thuần, rồi dựng lại tệp mới. Để đưa ảnh vào Dangerzone ta cần đóng gói ảnh vào PDF. Bộ ghi PDF mặc định ngầm nén ảnh thành JPEG bảy mươi lăm, nên mình viết một adapter không nén, gọi là lossless adapter. Nhờ vậy điều kiện Dangerzone không còn chứa một bước JPEG ẩn.

*Chuyển:* Giờ ta đã có hai phòng thủ. Câu hỏi là kẻ tấn công nào sẽ thử chúng.

## Slide 9: threat

Đây là slide giúp hiểu toàn bộ nghiên cứu. Có hai loại kẻ tấn công. Loại thứ nhất không biết cơ chế phòng thủ. Nó tạo ảnh tấn công chỉ dựa trên mô hình, rồi ảnh mới bị làm sạch, và phần lớn thay đổi bị xóa. Hãy nghĩ đến việc sao một chiếc chìa khóa mà không biết ổ khóa đã được thay. Loại thứ hai biết cơ chế phòng thủ. Nó đưa bước làm sạch vào quá trình tối ưu, nên tìm được ảnh vẫn có tác dụng sau khi bị làm sạch. Giống như thử chìa khóa trên đúng ổ khóa mới. Cả hai đều có trọng số mô hình, tức là kịch bản white-box. Một phòng thủ chỉ chặn được loại thứ nhất thì chưa được chứng minh là an toàn.

*Chuyển:* Vậy kẻ tấn công biết phòng thủ cụ thể làm thế nào? Mình giải thích phương pháp tấn công.

## Slide 10: attack

Cuộc tấn công là một vòng lặp năm trăm lần. Đưa ảnh vào mô hình. Đo xem câu trả lời còn cách từ mục tiêu bao xa, đó là loss. Tính gradient, tức hướng đổi pixel làm khoảng cách giảm nhanh nhất. Đổi mỗi pixel một phần nhỏ, một trên hai trăm năm mươi lăm. Giữ trong ngân sách và lặp lại. Phương pháp này gọi là PGD. Khó khăn là JPEG và Dangerzone chặn mất gradient. Vì vậy kẻ tấn công dùng một xấp xỉ ở bước ngược, gọi là BPDA. Với JPEG, chiều xuôi dùng bộ nén thật. Với Dangerzone, mình fit một mô hình thay thế tuyến tính từ cặp ảnh vào và ra của công cụ thật. Mô hình thay thế này chỉ dẫn đường cho tối ưu. Mọi kết quả cuối cùng đều chấm qua Dangerzone thật.

*Chuyển:* Bây giờ mình nói rõ phần nào là công cụ có sẵn và phần nào mình đã tự xây dựng.

## Slide 11: impl

Mình muốn nói rõ phần nào có sẵn và phần nào mình làm. Những thứ có sẵn gồm mô hình LLaVA, tập ảnh ImageNet, công cụ Dangerzone, JPEG của Pillow, và các thuật toán PGD và BPDA. Mình không phát minh ra chúng. Phần mình làm trong dự án gồm: một pipeline thí nghiệm có thể chạy lại, với kết quả lưu theo từng công việc; bộ bọc LLaVA để tính gradient ở chế độ 4-bit; các adapter phòng thủ, kể cả adapter không nén cho Dangerzone; việc tích hợp tấn công biết phòng thủ; fit và kiểm tra surrogate; hệ thống chạy và tiếp tục thí nghiệm trên Colab; đánh giá qua phòng thủ thật; phần thống kê; và việc phát hiện rồi sửa các yếu tố gây nhiễu như bước JPEG ẩn và so sánh hai trăm với năm trăm bước. Mình cũng kiểm tra tái lập bằng checksum và một trăm tám mươi sáu bài kiểm thử tự động.

*Chuyển:* Với hệ thống đó, đây là cách mình thiết kế thí nghiệm.

## Slide 12: setup

Đây là thiết lập thí nghiệm. Mô hình là LLaVA một phẩy năm, bảy tỷ tham số, chạy bốn bit. Dữ liệu là hai trăm ảnh ImageNet thuộc hai mươi lớp, mỗi lớp mười ảnh, và mỗi ảnh có một từ mục tiêu khác lớp thật. Hai cơ chế phòng thủ là JPEG năm mươi và Dangerzone với adapter không nén. Hai ngân sách nhiễu là tám và mười sáu trên hai trăm năm mươi lăm. Cả hai kiểu kẻ tấn công đều có đúng năm trăm bước. Một cuộc tấn công thành công khi câu trả lời, sau khi chuyển chữ thường và bỏ dấu câu, trùng đúng với từ mục tiêu. Mình dùng hai trăm ảnh vì chi phí: mỗi tấn công năm trăm bước mất mười hai đến mười lăm phút trên GPU T4.

*Chuyển:* Để đọc kết quả đúng, mình giải thích các thước đo trước.

## Slide 13: metrics

Mình dùng năm thước đo. Thứ nhất, tỷ lệ tấn công thành công, tính bằng so khớp chính xác: câu trả lời phải bằng đúng từ mục tiêu. Thứ hai, độ chính xác trên ảnh sạch, để biết phòng thủ có làm hỏng việc dùng bình thường không. Thứ ba, độ giữ nguyên đáp án sạch, tức đáp án có đổi so với khi không phòng thủ không. Thứ tư, so sánh ghép cặp: mỗi ảnh được dùng với cả hai kẻ tấn công nên tự làm đối chứng. Thứ năm, khoảng tin cậy chín mươi lăm phần trăm cho độ bất định. Mình đặt thước đo so khớp chính xác làm chính sau khi thấy luật substring ban đầu tính thừa vài ca, và đánh dấu đó là thay đổi sau khi thấy dữ liệu.

*Chuyển:* Với các thước đo này, đây là những gì mình thấy ở giai đoạn đầu.

## Slide 14: phase1

Ở giai đoạn đầu kẻ tấn công không biết phòng thủ. Khi không có phòng thủ, tấn công thành công trên hai mươi mốt, năm mươi hai và một trăm linh bốn trong hai trăm ảnh ở ba mức nhiễu. Sau JPEG hoặc Dangerzone, gần như không còn cái nào. Trông như một phòng thủ hoàn hảo. Nhưng có hai vấn đề. Thứ nhất, kẻ tấn công chưa biết phòng thủ. Thứ hai, adapter Dangerzone đầu tiên của mình có một bước JPEG bảy mươi lăm ẩn, mà riêng bước đó đã loại hầu hết tấn công. Vậy kết quả này không thể ghi cho Dangerzone. Mình đã ghi lại điều này trong một erratum. Bài học là một kết quả đẹp vẫn có thể dẫn đến kết luận sai.

*Chuyển:* Để sửa, mình cần một thiết kế thí nghiệm công bằng hơn.

## Slide 15: fixed

Phiên bản đầu của mình so một tấn công biết phòng thủ năm trăm bước với một tấn công không biết phòng thủ chỉ hai trăm bước. Như vậy trộn lẫn hai thứ: việc biết phòng thủ và việc có nhiều bước hơn. Vì thế mình chạy lại tấn công không biết phòng thủ với năm trăm bước, từ đầu. Mình đã thử tiếp tục từ mảng hai trăm bước, nhưng kiểm tra tương đương với quy tắc đặt trước không đạt, vì GPU không tái lập từng bit, nên mình không dùng cách đó. Kẻ tấn công năm trăm bước này mạnh: khi không có phòng thủ nó thành công trên tám mươi ba phẩy năm phần trăm ảnh ở mười sáu trên hai trăm năm mươi lăm. Nhưng qua JPEG năm mươi là không ảnh nào, và qua Dangerzone chỉ một ảnh trong hai trăm.

*Chuyển:* Với thiết kế công bằng này, đây là kết quả chính.

## Slide 16: main

Đây là kết quả chính. Cột xám đậm là kẻ tấn công không biết phòng thủ, cột xanh là kẻ tấn công biết phòng thủ. Qua JPEG năm mươi, tỷ lệ thành công đi từ không lên tám phẩy năm phần trăm ở ngân sách nhỏ, và lên hai mươi mốt phần trăm ở ngân sách lớn. Qua Dangerzone, tỷ lệ đi từ nửa phần trăm lên hai mươi tám phần trăm, rồi lên bảy mươi ba phần trăm. Để đọc con số cuối: với một trăm bốn mươi sáu trong hai trăm ảnh, đầu ra của Dangerzone thật khiến mô hình nói đúng từ của kẻ tấn công. Cả sáu kiểm định cặp đều có ý nghĩa sau hiệu chỉnh. Một lưu ý: hiệu ứng tám phẩy năm điểm của JPEG là nhỏ. Trong các điều kiện mình đã thử, kẻ tấn công biết phòng thủ thành công nhiều hơn hẳn.

*Chuyển:* Vậy hai phòng thủ so với nhau thế nào, và ta nên hiểu kết quả ra sao?

## Slide 17: analysis

Kết quả nói gì? Thứ nhất, kẻ tấn công biết phòng thủ có cải thiện tỷ lệ thành công không? Có, ở cả hai phòng thủ và cả hai ngân sách. Thứ hai, với JPEG, mức tăng là tám phẩy năm và hai mươi mốt điểm. Thứ ba, với Dangerzone, mức tăng là hai mươi bảy phẩy năm và bảy mươi hai phẩy năm điểm. Thứ tư, có thể kết luận phòng thủ nào mạnh hơn không? Trước kẻ tấn công này, tỷ lệ thành công qua Dangerzone cao hơn qua JPEG năm mươi là mười chín phẩy năm và năm mươi hai điểm. Nhưng mình không thể nói JPEG luôn tốt hơn CDR, vì hai phòng thủ được tấn công bằng hai xấp xỉ khác nhau, và tấn công vào JPEG chưa hội tụ, như slide sau cho thấy.

*Chuyển:* Nói về hội tụ: điều gì xảy ra nếu kẻ tấn công tiếp tục tối ưu lâu hơn?

## Slide 18: converge

Trên một tập con một trăm ảnh, qua JPEG năm mươi ở mười sáu trên hai trăm năm mươi lăm, tỷ lệ thành công là hai mươi mốt phần trăm sau năm trăm bước, hai mươi bảy sau một nghìn bước, và ba mươi bảy sau hai nghìn bước. Đường đậm đếm một ảnh nếu nó từng thành công ở bất kỳ checkpoint nào, nên nó cao hơn, và khoảng cách cho thấy có ảnh thành công rồi mất. Mình đã đặt trước một quy tắc: nếu hai nghìn bước vượt năm trăm bước hơn mười lăm điểm thì ngân sách năm trăm bước không đủ để kết luận về xếp hạng. Mức tăng là mười sáu điểm nên quy tắc được kích hoạt. Vì vậy hai mươi mốt phần trăm là tỷ lệ ở ngân sách này, không phải một giới hạn. Nhánh Dangerzone của thí nghiệm hội tụ vẫn đang chạy.

*Chuyển:* Từ những kết quả này, ta thảo luận xem chúng chứng minh được gì và chưa chứng minh được gì.

## Slide 19: discuss

Mình tách điều đã quan sát với điều chưa chứng minh. Điều quan sát được: trong các điều kiện đã thử, kẻ tấn công biết phòng thủ thành công nhiều hơn hẳn, và Dangerzone bị vượt qua dễ hơn JPEG năm mươi. Điều chưa chứng minh: mọi công cụ CDR đều thất bại, JPEG luôn tốt hơn, hay kết quả này đúng với mô hình và tác vụ khác. Các hạn chế của mình là: chỉ một mô hình, một tác vụ nhận diện ảnh có mục tiêu, một công cụ CDR; các tấn công chưa hội tụ; hai phòng thủ được tấn công bằng hai xấp xỉ khác nhau; mình chưa kiểm tra mọi kiểu prompt injection; và tập đáp án chấp nhận cho ảnh sạch được viết sau khi mình xem câu trả lời của mô hình. Mình nói rõ những điều này vì chúng giới hạn những gì ta được phép kết luận.

*Chuyển:* Với những giới hạn đó, mình tóm tắt đóng góp và kết luận.

## Slide 20: conclude

Đóng góp của mình gồm ba loại. Về thực nghiệm, mình so tấn công biết và không biết phòng thủ ở cùng năm trăm bước, được chấm qua phòng thủ thật, và mình phát hiện rồi sửa bước JPEG ẩn trong adapter đầu tiên. Về kỹ thuật, mình xây một pipeline có thể chạy lại, một adapter không nén cho Dangerzone, và một surrogate đã được kiểm tra. Về kết luận khoa học: làm sạch nội dung không tự động bảo đảm độ bền trước thao túng đối kháng. Điều này có nghĩa thực tế: một bộ lọc đầu vào không nên được coi là phòng thủ nếu chưa thử trước kẻ tấn công biết nó. Nhưng mình không kết luận CDR vô dụng, cũng không kết luận JPEG luôn tốt hơn. Dangerzone được thiết kế cho một mục đích khác.

*Chuyển:* Cuối cùng, những hướng phát triển cụ thể gắn với kết quả này.

## Slide 21: future

Mình chia hướng phát triển theo trạng thái. Đã hoàn thành: so sánh năm trăm với năm trăm bước, kiểm tra surrogate, và nghiên cứu hội tụ cho JPEG năm mươi. Đang chạy: nhánh hội tụ cho Dangerzone, mới có ba mươi trên một trăm ảnh, cùng các thử nghiệm khởi tạo lại và biến thể tối ưu. Dự kiến, và chưa có kết quả: lặp lại trên mô hình khác như Qwen2-VL-2B; thử tấn công mạnh hơn với nhiều bước hơn; tách đóng góp của riêng Dangerzone khỏi bước đóng gói PDF và rasterization; đánh giá thêm các công cụ CDR khác; mở rộng sang các tấn công đa phương thức khác như chữ trong ảnh; và thêm tập dữ liệu, tác vụ để tăng tính tổng quát. Những mục dự kiến là kế hoạch, không phải kết quả đã đạt.

*Chuyển:* Để kết thúc, mình tóm tắt ba thông điệp cần nhớ.

## Slide 22: takeaway

Mình kết thúc bằng ba thông điệp. Một: làm sạch đầu vào và độ bền trước tấn công đối kháng là hai tính chất bảo mật khác nhau. Hai: ta cần đánh giá một phòng thủ bằng kẻ tấn công biết nó. Ba: mọi tuyên bố về độ bền phải dựa trên các thí nghiệm có kiểm soát. Cảm ơn thầy cô và các bạn đã lắng nghe. Mình sẵn sàng trả lời câu hỏi, và mình có các slide phụ về thống kê, kiểm tra surrogate, độ chính xác trên ảnh sạch, và cách kiểm chứng kết quả.

*Chuyển:* Giữ slide này trên màn hình trong lúc hỏi đáp.

## Slide phụ: a1

Đây là slide phụ về thống kê. Mình dùng McNemar chính xác cho kết quả ghép cặp, khoảng tin cậy Newcombe cho hiệu ghép cặp, và hiệu chỉnh Holm trên cả sáu kiểm định. Bảng cho thấy từng hiệu số, khoảng tin cậy và giá trị p đã hiệu chỉnh.

## Slide phụ: a2

Đây là slide phụ về surrogate. Trên các ảnh giữ lại, surrogate khớp đầu ra của Dangerzone thật ở khoảng bốn mươi tám đê-xi-ben. Dọc nhiễu cuối cùng, đáp ứng của công cụ thật khớp với surrogate với cosine trung vị không phẩy chín chín ba ở ngân sách lớn, trong khi baseline đồng nhất cho khoảng không phẩy bảy tám. Điều này không chứng minh gradient cục bộ giống nhau.

## Slide phụ: a3

Đây là slide phụ về ảnh sạch. Độ chính xác theo tập đáp án chấp nhận là sáu mươi tám phẩy năm phần trăm với cả ba điều kiện. Theo đúng tên lớp thì thấp hơn vì mô hình trả lời dog cho hầu hết các giống chó. JPEG năm mươi giữ nguyên chín mươi hai phần trăm đáp án sạch, Dangerzone chín mươi ba phẩy năm. Mình nhắc lại hạn chế: tập đáp án chấp nhận được viết sau khi xem câu trả lời.

## Slide phụ: a4

Đây là slide phụ về cách kiểm chứng. Mình ghi một erratum cho giai đoạn đầu, truy nguồn gốc của ba mươi chín hàng bị chấm trên pixel khác, và kiểm tra rằng tiếp tục một tấn công không tương đương chạy liền, nên mình không dùng cách đó. Dữ liệu thô của hai mươi mốt lần chạy có checksum, các script phân tích chỉ đọc dữ liệu thô, và có một trăm tám mươi sáu bài kiểm thử tự động. Cổng chất lượng G5 ban đầu không đạt, chín mươi sáu phẩy tám phần trăm so với ngưỡng chín mươi chín, và mình vẫn báo cáo điều đó.

---
Bài chính: 2983 từ (âm tiết). Ước tính 16 đến 19 phút ở 160 đến 190 từ mỗi phút; chưa đọc thử thành tiếng.
