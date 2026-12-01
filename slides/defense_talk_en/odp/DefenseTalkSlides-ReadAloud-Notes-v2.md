# Lời thoại bài bảo vệ (13 slide, bản v2)

Xưng hô: em–thầy. Slide 6 và 7 được cập nhật; các slide khác giữ nguyên từ bản ReadAloud.

## Slide 1

Em chào thầy.

Tiếp theo, em xin trình bày về đề tài tên gọi là “Defense-Aware Attacks on Content Disarm and Reconstruction and JPEG as Defenses for a Vision-Language Model.”

Tổng quan thì đề tài này tập trung nghiên cứu khả năng bảo vệ các mô hình Vision-Language Model, gọi tắt là VLM, trước những hình ảnh được cố tình chỉnh sửa nhằm khiến mô hình đưa ra câu trả lời sai lệch.

## Slide 2

Bài trình bày hôm nay của em gồm năm phần.

Đầu tiên, em sẽ giới thiệu về bối cảnh, vấn đề và mục tiêu nghiên cứu.

Tiếp theo, em sẽ trình bày cách hệ thống hoạt động, các cơ chế xử lý hình ảnh, cũng như phương pháp tấn công được sử dụng trong nghiên cứu.

Ở phần ba, em sẽ giới thiệu về cách thiết lập và tiến hành các thí nghiệm.

Sau đó, em sẽ trình bày những kết quả chính, các vấn đề em đã phát hiện trong quá trình thực nghiệm.

Cuối cùng là phần kết luận và những hướng phát triển.

## Slide 3

Trước hết, em xin giới thiệu sơ qua về mô hình VLM. Đây là loại mô hình có khả năng kết hợp xử lý hình ảnh và ngôn ngữ. Cụ thể, mô hình có thể nhận một bức ảnh cùng với câu hỏi liên quan đến bức ảnh đó, sau đó đưa ra câu trả lời bằng văn bản.

Ví dụ, khi ta đưa một bức ảnh vào mô hình và hỏi vật thể chính trong ảnh là gì, mô hình có thể trả lời là “fish”, nghĩa là con cá.

Tuy nhiên, vấn đề ở đây là chỉ cần thay đổi một lượng rất nhỏ giá trị của các điểm ảnh, đôi khi gần như không thể nhận ra bằng mắt thường, cũng có thể khiến mô hình đưa ra một câu trả lời hoàn toàn khác.

Như trong hình minh họa trên slide, sau khi bức ảnh được chỉnh sửa có chủ đích, mô hình không còn trả lời là “fish” nữa mà chuyển sang “Shih-Tzu”, tức là một giống chó. Đây chính là câu trả lời mà kẻ tấn công muốn mô hình đưa ra.

Nghiên cứu này của em đặt ra câu hỏi là: Nếu kẻ tấn công biết trước hình ảnh sẽ được xử lý như thế nào, liệu các phương pháp xử lý đó có còn đủ khả năng ngăn chặn cuộc tấn công hay không?

## Slide 4

Từ vấn đề vừa trình bày, em đặt ra mục tiêu nghiên cứu là đánh giá khả năng bảo vệ của hai phương pháp xử lý hình ảnh, là nén JPEG và công cụ Dangerzone cho mô hình VLM.

Để thực hiện nghiên cứu này, em tiến hành đánh giá hai trường hợp. Trường hợp thứ nhất là khi kẻ tấn công không biết, hoặc không lường trước cơ chế phòng thủ trong quá trình tạo ảnh. Trường hợp thứ hai là khi kẻ tấn công biết rõ cơ chế phòng thủ và chủ động điều chỉnh hình ảnh để có thể đánh lừa được mô hình sau khi ảnh đã được xử lý.

Từ hai trường hợp này, em tập trung trả lời bốn câu hỏi chính.

Thứ nhất, việc xử lý hình ảnh trước khi đưa vào mô hình có thực sự giúp giảm tỷ lệ tấn công thành công hay không?

Thứ hai, khi áp dụng cùng một thiết lập thí nghiệm, khả năng hạn chế tấn công của JPEG và Dangerzone có gì khác nhau?

Thứ ba, kết quả sẽ thay đổi như thế nào khi kẻ tấn công biết trước cơ chế phòng thủ và điều chỉnh cách tấn công cho phù hợp?

Và cuối cùng, việc tăng số bước tối ưu hóa hình ảnh có ảnh hưởng đến tỷ lệ tấn công thành công và những kết luận rút ra từ thí nghiệm hay không?

## Slide 5

Như thầy có thể thấy trên slide, hệ thống được chia thành ba phần chính, bao gồm đầu vào, quá trình xử lý và đầu ra.

Trước hết, về đầu vào, hệ thống sẽ nhận một hình ảnh gốc, một câu hỏi liên quan đến hình ảnh đó, cùng với câu trả lời mục tiêu mà kẻ tấn công muốn mô hình đưa ra.

Bên cạnh đó, em cũng cần thiết lập giới hạn cho phép thay đổi hình ảnh, cũng như lựa chọn phương pháp xử lý ảnh sẽ được sử dụng, chẳng hạn như JPEG hoặc Dangerzone.

Sau khi nhận đầy đủ các thông tin này, hệ thống sẽ bắt đầu tạo ra một phiên bản hình ảnh đã được chỉnh sửa có chủ đích, nhằm khiến mô hình đưa ra câu trả lời theo đúng ý định của kẻ tấn công.

Hình ảnh này sau đó sẽ được đưa qua phương pháp xử lý đã lựa chọn, trước khi chuyển vào mô hình LLaVA để phân tích và trả lời câu hỏi.

Ở bước cuối cùng, hệ thống sẽ kiểm tra xem câu trả lời của mô hình có trùng với từ mục tiêu mà kẻ tấn công đã đặt ra ban đầu hay không. Nếu trùng khớp, lần tấn công đó được xem là thành công.

## Slide 6

Đó là quy trình tổng quan của hệ thống. Bây giờ em xin so sánh hai cách xử lý ảnh mà em đánh giá: JPEG năm mươi và Dangerzone.

Với JPEG, ảnh gốc được nén ở chất lượng năm mươi, rồi giải nén thành ảnh mới và đưa vào mô hình LLaVA. JPEG được tạo ra để giảm dung lượng tệp bằng cách bỏ bớt những chi tiết nhỏ.

Với Dangerzone, em nhúng ảnh vào một tệp PDF không mất dữ liệu. Dangerzone mở tệp trong môi trường cách ly, chuyển nội dung thành điểm ảnh, dựng lại tài liệu, rồi em lấy ảnh ra để đưa vào LLaVA. Dangerzone dùng kỹ thuật CDR, tức vô hiệu hóa và tái tạo nội dung, nhằm giảm rủi ro từ nội dung độc hại trong tài liệu.

Thầy lưu ý rằng cả hai đều không được thiết kế riêng để bảo đảm độ bền trước tấn công đối kháng cho mô hình thị giác-ngôn ngữ. Em chỉ kiểm tra xem chúng có tác dụng đó hay không.

Có một chi tiết quan trọng trong thí nghiệm. Bộ chuyển ảnh sang PDF ban đầu của em ngầm nén ảnh bằng JPEG bảy mươi lăm, nên em đã thay bằng cách nhúng không mất dữ liệu. Nhưng không mất dữ liệu ở đây chỉ nói về bước nhúng vào PDF. Bản thân Dangerzone vẫn chuyển ảnh thành điểm ảnh và dựng lại, nên toàn bộ quy trình của nó không phải là không mất dữ liệu.

Vậy kẻ tấn công tạo ra ảnh như thế nào để vượt qua các bước xử lý này? Đó là nội dung của slide tiếp theo.

## Slide 7

Bây giờ em xin giải thích cách tạo ra một ảnh đối kháng có mục tiêu. Em lấy ví dụ ảnh con cá, và kẻ tấn công muốn mô hình trả lời là Shih-Tzu, một giống chó.

Từ mục tiêu này được chọn trước khi tối ưu. Sau đó thuật toán PGD lặp lại bốn bước. Một, đưa ảnh và câu hỏi vào LLaVA rồi tính loss, tức đo xem mô hình còn cách từ Shih-Tzu bao xa. Hai, tính gradient của loss theo từng điểm ảnh. Ba, thay đổi mỗi điểm ảnh một chút, khoảng một trên hai trăm năm mươi lăm, theo hướng làm loss giảm. Bốn, cắt lại để mỗi điểm ảnh không lệch khỏi ảnh gốc quá ngân sách epsilon. Trong thí nghiệm chính, em lặp lại năm trăm lần.

Thầy lưu ý rằng PGD không biến con cá thành con chó. Nó chỉ tìm những thay đổi rất nhỏ ở điểm ảnh để tác động đến câu trả lời của mô hình. Và tạo được ảnh đối kháng cũng chưa chắc đã thành công, vì em còn phải kiểm tra câu trả lời của mô hình sau phòng thủ.

Có hai loại kẻ tấn công. Loại không biết phòng thủ chỉ tối ưu trên LLaVA, còn JPEG hay Dangerzone chỉ được áp dụng sau đó. Loại biết phòng thủ đưa phòng thủ vào vòng tối ưu bằng BPDA. Với JPEG, em dùng bước JPEG thật ở chiều xuôi và một gradient xấp xỉ ở chiều ngược. Với Dangerzone, em dùng một mô hình thay thế đã được khớp để dẫn đường cho quá trình tối ưu. Nhưng kết quả thành công cuối cùng luôn được đo qua Dangerzone thật.

Sau khi đã hiểu cách tạo ảnh, ta cần xem thí nghiệm được thiết lập như thế nào.

## Slide 8

Để hiểu rõ hơn về cách em thiết lập và tiến hành các thí nghiệm trong nghiên cứu này.

Trước hết, về mô hình được sử dụng, em lựa chọn LLaVA phiên bản 1.5, với khoảng 7 tỷ tham số trong thành phần mô hình ngôn ngữ.

Để giảm tài nguyên bộ nhớ cần sử dụng, em triển khai mô hình ở chế độ lượng tử hóa 4-bit, đồng thời vẫn đảm bảo khả năng tính toán gradient để phục vụ quá trình tạo hình ảnh tấn công.

Về dữ liệu thí nghiệm, em sử dụng tổng cộng 200 hình ảnh được lựa chọn từ bộ dữ liệu ImageNet, thuộc 20 lớp đối tượng khác nhau, với mỗi lớp gồm 10 hình ảnh.

Tiếp theo, về các phương pháp xử lý hình ảnh, em thực hiện đánh giá với JPEG ở mức chất lượng 50 và công cụ Dangerzone.

Về điều kiện tấn công, em sử dụng hai mức giới hạn thay đổi hình ảnh, được ký hiệu là epsilon, lần lượt là 8 trên 255 và 16 trên 255.

Bên cạnh đó, để đảm bảo điều kiện so sánh được nhất quán, em sử dụng cùng 500 bước tối ưu hóa cho cả hai phương pháp tấn công, bao gồm Defense-Unaware và Defense-Aware.

Trong nghiên cứu này, một cuộc tấn công chỉ được xem là thành công khi câu trả lời của mô hình, sau khi được chuẩn hóa về cách viết, trùng khớp chính xác với từ mục tiêu đã lựa chọn ban đầu.

Ngoài tỷ lệ tấn công thành công, em cũng đánh giá khả năng trả lời của mô hình trên hình ảnh gốc và sử dụng các phép kiểm định thống kê để phân tích mức độ tin cậy của những khác biệt quan sát được.

## Slide 9

Tiếp theo, em xin trình bày kết quả quan trọng nhất của nghiên cứu, đó là sự khác biệt về tỷ lệ tấn công thành công giữa hai phương pháp Defense-Unaware và Defense-Aware.

Như thầy có thể thấy trên biểu đồ, em thực hiện so sánh kết quả theo hai phương pháp xử lý hình ảnh là JPEG và Dangerzone, tương ứng với hai mức giới hạn thay đổi hình ảnh, epsilon bằng 8 trên 255 và 16 trên 255.

Ở mỗi trường hợp, em đánh giá trên cùng một tập gồm 200 hình ảnh, với cả hai phương pháp tấn công đều sử dụng 500 bước tối ưu hóa.

Trước hết, đối với kết quả ở mức epsilon bằng 8 trên 255, tức là khi kẻ tấn công chỉ được phép thực hiện những thay đổi tương đối nhỏ trên hình ảnh.

Đối với JPEG chất lượng 50, phương pháp Defense-Unaware không có trường hợp nào tấn công thành công. Tuy nhiên, khi chuyển sang Defense-Aware, tỷ lệ thành công tăng lên 8,5%, tương đương 17 trên tổng số 200 hình ảnh.

Đối với Dangerzone, sự khác biệt trở nên rõ rệt hơn. Tỷ lệ tấn công thành công tăng từ 0,5% với Defense-Unaware lên 28% với Defense-Aware, tương đương 56 trên 200 hình ảnh.

Tiếp theo, khi tăng giới hạn thay đổi hình ảnh lên epsilon bằng 16 trên 255, em nhận thấy tỷ lệ tấn công thành công tiếp tục tăng đối với phương pháp Defense-Aware.

Cụ thể, với JPEG chất lượng 50, tỷ lệ thành công tăng từ 0% lên 21%.

Trong khi đó, với Dangerzone, tỷ lệ thành công tăng từ 0,5% lên 73%, tương đương 146 trên tổng số 200 hình ảnh.

Từ những kết quả trên, em rút ra nhận xét chính là: **một phương pháp xử lý hình ảnh có thể làm giảm đáng kể hiệu quả của các cuộc tấn công không tính đến cơ chế phòng thủ, nhưng vẫn có thể bị vượt qua khi kẻ tấn công biết trước phương pháp xử lý và chủ động điều chỉnh cách tấn công cho phù hợp.**

Tuy nhiên, những kết quả này chưa đủ để khẳng định JPEG luôn có khả năng bảo vệ tốt hơn Dangerzone, bởi hiệu quả của cuộc tấn công còn phụ thuộc vào phương pháp tối ưu hóa và điều kiện thực nghiệm.

## Slide 10

Để làm rõ hơn vấn đề này, em xin phân tích những yếu tố có thể ảnh hưởng đến kết quả, cũng như các giới hạn của nghiên cứu này.

Trước hết, từ các thí nghiệm vừa trình bày, em nhận thấy rằng khi kẻ tấn công biết trước cơ chế xử lý hình ảnh và điều chỉnh cách tấn công cho phù hợp, tỷ lệ tấn công thành công có xu hướng cao hơn so với trường hợp không tính đến cơ chế phòng thủ.

Điều này cho thấy việc một phương pháp xử lý ảnh có thể ngăn chặn những cuộc tấn công thông thường chưa đủ để khẳng định rằng phương pháp đó có khả năng bảo vệ mô hình trước những cuộc tấn công được thiết kế riêng để vượt qua nó.

Một điểm đáng chú ý khác là sự khác biệt giữa JPEG và Dangerzone.

Như thầy có thể thấy trên slide, ở cùng mức 500 bước tối ưu hóa, tỷ lệ tấn công thành công đối với Dangerzone cao hơn JPEG chất lượng 50.

Cụ thể, ở mức epsilon bằng 8 trên 255, tỷ lệ thành công của phương pháp Defense-Aware đối với Dangerzone cao hơn JPEG 19,5 điểm phần trăm. Khi tăng epsilon lên 16 trên 255, mức chênh lệch này tăng lên 52 điểm phần trăm.

Bên cạnh đó, em cũng thực hiện thêm một thí nghiệm để kiểm tra xem số bước tối ưu hóa có ảnh hưởng đến kết quả hay không.

Trong thí nghiệm này, em lựa chọn 100 hình ảnh, sử dụng JPEG chất lượng 50 và mức epsilon bằng 16 trên 255. Sau đó, em đánh giá tỷ lệ tấn công thành công ở các mốc 500, 1.000 và 2.000 bước tối ưu hóa.

Kết quả cho thấy tỷ lệ thành công tại bước cuối cùng tăng từ 21% ở mốc 500 bước lên 27% ở mốc 1.000 bước và đạt 37% ở mốc 2.000 bước.

Như vậy, khi tăng số bước tối ưu hóa, kẻ tấn công vẫn tiếp tục tìm được những hình ảnh có khả năng đánh lừa mô hình.

Điều này cho thấy kết quả tại mốc 500 bước chưa phản ánh đầy đủ mức độ hiệu quả mà phương pháp tấn công có thể đạt được nếu mà được tiếp tục tối ưu hóa.

Cuối cùng, nghiên cứu của em vẫn còn một số giới hạn.

Thứ nhất, em mới thực hiện đánh giá trên một mô hình VLM chính là LLaVA, nên chưa thể khẳng định kết quả sẽ tương tự đối với những mô hình khác.

Thứ hai, em chỉ sử dụng một công cụ CDR là Dangerzone, vì vậy kết quả không đại diện cho tất cả các công cụ có cùng mục đích.

Thứ ba, quá trình tối ưu hóa của các cuộc tấn công chưa được chứng minh là đã hội tụ hoàn toàn. Đặc biệt, em chưa thực hiện đầy đủ thí nghiệm tăng số bước đối với Dangerzone như đã làm với JPEG.

Vì vậy, em xem những kết quả đã đạt được là bằng chứng thực nghiệm cho các điều kiện cụ thể trong nghiên cứu, chứ chưa phải là một kết luận có thể áp dụng cho tất cả các mô hình, phương pháp xử lý ảnh hay hình thức tấn công khác nhau.

## Slide 11

Từ những kết quả và giới hạn vừa phân tích, tiếp theo em xin tổng kết lại những phát hiện chính và kết luận mà em rút ra từ đề tài này.

Trước hết, quay lại câu hỏi nghiên cứu ban đầu: liệu việc xử lý và làm sạch hình ảnh trước khi đưa vào mô hình có thực sự giúp bảo vệ mô hình trước những cuộc tấn công được thiết kế để đánh lừa nó hay không?

Từ những thí nghiệm đã thực hiện, em nhận thấy rằng cả JPEG và Dangerzone đều có thể làm giảm đáng kể tỷ lệ tấn công thành công khi kẻ tấn công không tính đến cơ chế phòng thủ trong quá trình tạo hình ảnh.

Tuy nhiên, khi kẻ tấn công biết trước hình ảnh sẽ được xử lý bằng phương pháp nào và chủ động điều chỉnh cách tấn công cho phù hợp, tỷ lệ thành công lại tăng lên rõ rệt trong các điều kiện mà em đã kiểm tra.

Điều này cho thấy **việc một phương pháp xử lý ảnh có thể ngăn chặn những cuộc tấn công thông thường không đồng nghĩa với việc phương pháp đó có thể bảo vệ mô hình trước những cuộc tấn công được thiết kế riêng để vượt qua nó.**

Đây cũng là kết luận quan trọng nhất mà em rút ra từ nghiên cứu.

Bên cạnh những kết quả thực nghiệm, đề tài cũng có một số đóng góp về mặt triển khai và phương pháp đánh giá.

Cụ thể, em đã xây dựng một hệ thống thí nghiệm kết hợp mô hình LLaVA, các phương pháp tạo hình ảnh tấn công và hai cơ chế xử lý ảnh là JPEG và Dangerzone.

Tuy nhiên, em cũng muốn nhấn mạnh là cái kết quả từ nghiên cứu này nó không có nghĩa tất cả các công cụ CDR đều không hiệu quả, hay JPEG luôn có khả năng bảo vệ mô hình tốt hơn Dangerzone.

Bởi vì, như em đã phân tích ở phần trước, nghiên cứu mới được thực hiện trên một số điều kiện cụ thể, và hiệu quả của các cuộc tấn công vẫn có thể thay đổi khi sử dụng những phương pháp tối ưu hóa mạnh hơn hoặc các mô hình khác.

Vì vậy, điều em muốn truyền đạt là qua nghiên cứu này: **khi đánh giá một phương pháp xử lý hình ảnh với mục đích bảo vệ mô hình AI, chúng ta không nên chỉ kiểm tra xem phương pháp đó có ngăn được những cuộc tấn công ban đầu hay không, mà còn cần đánh giá trong trường hợp kẻ tấn công biết rõ cơ chế xử lý và chủ động tìm cách vượt qua nó.**

Nói cách khác, việc làm sạch và tái tạo nội dung hình ảnh có thể phục vụ những mục tiêu bảo mật nhất định, nhưng không tự động đảm bảo rằng mô hình sẽ không bị đánh lừa bởi những hình ảnh được chỉnh sửa có chủ đích.

## Slide 12

Từ những kết quả và giới hạn vừa nêu, em xin đề xuất một số hướng phát triển để tiếp tục mở rộng và hoàn thiện nghiên cứu này.

Cụ thể, em xác định bốn hướng phát triển chính.

Hướng thứ nhất là tiếp tục cải thiện hiệu quả của các phương pháp tấn công.

Như em đã trình bày ở phần phân tích kết quả, khi tăng số bước tối ưu hóa, tỷ lệ tấn công thành công đối với JPEG vẫn tiếp tục tăng. Điều này cho thấy quá trình tấn công có thể chưa đạt đến mức hiệu quả tối ưu trong phạm vi phương pháp đang sử dụng.

Vì vậy, cái hướng đi tiếp theo của em sẽ là thử nghiệm với số bước tối ưu hóa lớn hơn, sử dụng nhiều điểm khởi tạo khác nhau và đánh giá thêm các thuật toán tối ưu hóa khác.

Đặc biệt, em muốn hoàn thiện việc kiểm tra mức độ hội tụ của phương pháp tấn công đối với Dangerzone, tương tự như những gì em đã làm với JPEG.

Hướng thứ hai là mở rộng thí nghiệm sang các mô hình VLM khác.

Trong nghiên cứu hiện tại, em mới tập trung đánh giá trên mô hình LLaVA. Vì vậy, em muốn thực hiện lại các thí nghiệm trên những mô hình khác, chẳng hạn như Qwen2-VL, để kiểm tra xem những kết quả đã quan sát được có tiếp tục xuất hiện hay không.

Việc này sẽ giúp đánh giá liệu các kết quả hiện tại chỉ liên quan đến đặc điểm của LLaVA, hay có thể xuất hiện trên nhiều mô hình xử lý hình ảnh và ngôn ngữ khác nhau.

Hướng thứ ba là phân tích chi tiết hơn quá trình xử lý hình ảnh của Dangerzone.

Cụ thể, em muốn tách riêng từng bước trong quá trình xử lý, chẳng hạn như việc chuyển hình ảnh sang PDF, chuyển nội dung thành các điểm ảnh và tái tạo lại tài liệu.

Sau đó, em sẽ đánh giá mức độ ảnh hưởng của từng bước đối với hình ảnh tấn công.

Mục tiêu là xác định rõ hơn những thay đổi nào xuất phát từ từng thành phần của quá trình xử lý, thay vì chỉ quan sát kết quả cuối cùng sau khi hình ảnh đi qua toàn bộ hệ thống.

Cuối cùng, hướng thứ tư là mở rộng phạm vi đánh giá.

Bên cạnh việc tăng số lượng và sự đa dạng của hình ảnh, em muốn thử nghiệm thêm những công cụ CDR khác, cũng như các phương pháp tấn công hình ảnh khác nhau.

Điều này sẽ giúp kiểm tra khả năng áp dụng của những kết quả đã đạt được trong nhiều điều kiện thực tế hơn, thay vì chỉ giới hạn ở JPEG, Dangerzone và một mô hình VLM cụ thể.

Nhìn chung, bốn hướng phát triển này đều xuất phát từ những giới hạn mà em đã xác định trong bài nghiên cứu này.

## Slide 13

Cuối cùng, đây là những tài liệu tham khảo mà em đã sử dụng trong quá trình thực hiện nghiên cứu.

Các tài liệu này bao gồm những công trình liên quan đến mô hình LLaVA, các phương pháp tạo hình ảnh tấn công và cách đánh giá khả năng bảo vệ của mô hình khi kẻ tấn công biết trước cơ chế phòng thủ.

Bên cạnh đó, em cũng tham khảo những nghiên cứu về kỹ thuật nén ảnh JPEG, phương pháp xử lý và tái tạo nội dung CDR, cùng với tài liệu chính thức của công cụ Dangerzone.

