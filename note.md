# Tìm hiểu và cài đặt ứng dụng đoán mật khẩu bằng giải thuật di truyền

## 1. Mục tiêu và phạm vi

Xây dựng ứng dụng mô phỏng tìm chuỗi mật khẩu mục tiêu bằng giải thuật di truyền (GA), trực quan hóa quá trình tìm kiếm và đánh giá kết quả bằng thực nghiệm có đối chứng.

Chương trình biết trước chuỗi mục tiêu để tính fitness. Đây là mô hình học tập về tối ưu hóa chuỗi ký tự; kết quả không chứng minh khả năng dò mật khẩu của hệ thống thực tế.

## 2. Mô hình toán học

Gọi tập ký tự là $A$, chuỗi mục tiêu là $t$, độ dài chuỗi là $L$ và chuỗi ứng viên là $s \in A^L$.

Không gian tìm kiếm có $|A|^L$ chuỗi. Hàm thích nghi cần tối đa hóa:

$$
F(s) = \sum_{j=1}^{L} \mathbf{1}(s_j = t_j)
$$

Trong đó, hàm chỉ báo bằng $1$ khi hai ký tự ở cùng vị trí trùng nhau và bằng $0$ trong trường hợp còn lại. Điều kiện tìm thấy đích là $F(s)=L$.

Khoảng cách Hamming tương ứng:

$$
d(s,t) = L - F(s)
$$

Chi phí của các phương pháp, tính bằng số lần đánh giá fitness:

- Vét cạn: trung bình $(|A|^L + 1)/2$, tối đa $|A|^L$.
- Tìm kiếm ngẫu nhiên: trung bình $|A|^L$, không có cận trên.
- Dò từng vị trí (đổi lần lượt từng ký tự, giữ ký tự làm F tăng): tối đa $1 + L(|A| - 1)$, trung bình khoảng $1 + L(|A| - 1)/2$.

Ví dụ với $|A| = 62$ và $L = 8$: vét cạn cần trung bình khoảng $1{,}1 \times 10^{14}$ lần, dò từng vị trí cần tối đa 489 lần.

Đề tài không cần dùng MSE, MAE, Huber, entropy chéo, SVM hay phân rã ma trận.

## 3. Quy trình GA đã cài đặt

1. Khởi tạo ngẫu nhiên tối đa N cá thể có cùng độ dài với mục tiêu.
2. Đánh giá fitness; quần thể ban đầu được ghi nhận ở thế hệ 0.
3. Giữ lại E cá thể có fitness cao nhất và tái sử dụng điểm của chúng.
4. Chọn từng bố mẹ bằng tournament k cá thể.
5. Lai ghép đều hoặc một điểm, với xác suất lai ghép cho mỗi lần tạo con.
6. Đột biến độc lập trên từng ký tự với xác suất μ; ký tự mới lấy từ A và có thể trùng ký tự cũ.
7. Đánh giá cá thể con, cập nhật cá thể tốt nhất đã gặp và lặp lại.

Chương trình dừng khi tìm thấy đích, hết ngân sách đánh giá, đạt giới hạn thế hệ hoặc người dùng yêu cầu dừng. Nếu ngân sách hết giữa một thế hệ, chương trình giữ lại phần đã đánh giá.

**So với slide Buổi 8:** slide chọn lọc bằng bánh xe roulette (Pᵢ = fᵢ/Σfᵢ) và lai một điểm; slide 12 (đoán "Hello World") không lai ghép. Chương trình giữ tournament vì fitness ở đây chỉ từ 0 đến L và lúc đầu đa số cá thể có F = 0–1, nên roulette chọn gần như ngẫu nhiên. Thử trên `Opti2026`, N = 100, μ = 0,04, 30 seed (42–71):

| Chọn lọc | Lai ghép | Thành công | Đánh giá TB |
| --- | --- | --- | --- |
| Tournament k = 3 (chương trình) | Đều | 30/30 | 2.595 |
| Roulette | Một điểm, 2 con | 30/30 | 5.425 |
| Roulette | Không lai (như slide 12) | 24/30 | 13.715 |

Dòng tournament là đúng code của chương trình. Các dòng roulette đo bằng script thử nghiệm riêng, không nằm trong chương trình. Bảng đầy đủ ở mục 3.3 của `OptiPass-GA-thuat-toan-va-code.pdf`.

Cấu hình mặc định:

- Chuỗi mục tiêu: `Opti2026`.
- Tập ký tự: chữ hoa, chữ thường và chữ số, gồm 62 ký tự.
- Quần thể: 100; tournament k = 3; elitism = 2.
- Xác suất đột biến mỗi ký tự: 0,04; xác suất lai ghép: 0,85.
- Lai ghép đều; seed = 42.
- Ngân sách: 20.000 lần đánh giá; tối đa 500 thế hệ sau khởi tạo.

Các giá trị này là điểm bắt đầu để thực nghiệm, chưa phải cấu hình tối ưu.

Với ngân sách 20.000 và N ≥ 50, ngân sách luôn hết trước giới hạn 500 thế hệ (N = 50 chạy tối đa 416 thế hệ, N = 100 là 204, N = 200 là 100). Vì vậy lần chạy chưa tìm thấy đích sẽ dừng do hết ngân sách.

## 4. Các phương pháp đối chứng

- **Tìm kiếm ngẫu nhiên:** mỗi lần sinh độc lập một chuỗi mới.
- **Leo đồi:** thay một ký tự bằng ký tự khác và nhận chuỗi mới nếu fitness không giảm.
- **Vét cạn:** duyệt theo thứ tự tập ký tự; dùng không gian nhỏ để minh họa việc tìm đến đích.

Mỗi phương pháp dùng cùng ngân sách tối đa số lần đánh giá fitness. Khởi tạo và các chuỗi con trùng nhau đều được tính. Cá thể tinh hoa không đổi được tái sử dụng điểm. GA còn có giới hạn số thế hệ; cần ghi rõ lý do dừng.

Với các đối chứng, một lô theo dõi có tối đa N lần đánh giá. Số lô không có ý nghĩa tương đương với số thế hệ GA.

## 5. Input, output và giao diện

**Input:** chuỗi mục tiêu, tập ký tự, thuật toán, seed, ngân sách đánh giá và các tham số GA.

**Output:** chuỗi tốt nhất đã gặp, fitness, khoảng cách Hamming, số đánh giá, số thế hệ hoặc lô, thời gian và lý do dừng.

**Giao diện:** một màn hình, chỉ chạy GA, theo các bước của slide Buổi 8. Nhập mật khẩu, tập ký tự, N, tỷ lệ lai ghép, μ và số thế hệ tối đa. Xem chuỗi tốt nhất, biểu đồ fitness tốt nhất và trung bình theo thế hệ, và bảng từng thế hệ. Có nút dừng và lưu kết quả. So sánh thuật toán chạy bằng `experiments.py`.

**Xuất dữ liệu:** CSV, JSON và PNG. Cấu hình, mục tiêu, alphabet và seed được lưu để tái lập thí nghiệm.

## 6. Thiết kế thực nghiệm

Câu hỏi cần trả lời:

1. GA có ưu thế gì so với ngẫu nhiên và leo đồi trong mô hình này?
2. Độ dài chuỗi và kích thước tập ký tự ảnh hưởng kết quả ra sao?
3. Kích thước quần thể và tỷ lệ đột biến ảnh hưởng tỷ lệ thành công, chi phí như thế nào?

Kế hoạch:

- Khảo sát độ dài 4, 6, 8 và 12 trên cùng tập ký tự.
- Khảo sát tập chữ số, chữ thường, chữ và số, ASCII in được. Dùng chuỗi mục tiêu hợp lệ cho mỗi tập và ghi rõ mục tiêu được sử dụng.
- Khảo sát quần thể 50, 100, 200 và tỷ lệ đột biến 0,01; 0,05; 0,1.
- Chạy 30 lần cho mỗi cấu hình (mặc định của `experiments.py`); sử dụng dãy seed cố định cho các phương pháp đối chứng.
- Giữ nguyên ngân sách tối đa và các tham số không thuộc biến khảo sát.

Chỉ số báo cáo:

- Tỷ lệ thành công trong giới hạn ngân sách.
- Số đánh giá đã dùng: trung bình và độ lệch chuẩn mẫu trên mọi lần chạy hoàn tất.
- Trung vị và min–max số đánh giá của các lần thành công; đọc cùng tỷ lệ thành công.
- Thời gian trung bình, đường hội tụ và lý do dừng.

Các lần bị dừng thủ công giữ lại ở dữ liệu gốc và loại khỏi thống kê. Không diễn giải số đánh giá trung bình trên mọi lần chạy thành chi phí trung bình để tìm ra đích, vì có các lần chưa tìm được lời giải.

## 7. Nhận định và giới hạn cần trình bày

Fitness cung cấp thông tin từng phần về độ gần mục tiêu. Mô hình này có cấu trúc tách rời theo vị trí, nên leo đồi có thể rất hiệu quả, còn dò từng vị trí cần ít lần đánh giá hơn nữa (công thức ở mục 2). Nên nêu điều này khi so sánh. Cần đo kết quả trước khi kết luận phương pháp nào tốt hơn.

GA không bảo đảm tìm được đích trong một ngân sách hữu hạn. Số thế hệ đơn thuần không phản ánh đầy đủ chi phí khi kích thước quần thể khác nhau. Thời gian đo được còn phụ thuộc môi trường chạy và chi phí theo dõi giao diện.

## 8. Trạng thái thực hiện

- [x] Hàm fitness và mô hình cấu hình có kiểm tra input.
- [x] GA, ngẫu nhiên, leo đồi và vét cạn.
- [x] Giao diện tiếng Việt, xem lại lịch sử và dừng tác vụ.
- [x] Thực nghiệm nhiều seed, khảo sát tham số và xuất dữ liệu.
- [x] Kiểm thử ngân sách, tính tái lập, dừng và dữ liệu xuất.
- [ ] Chạy đầy đủ ma trận thực nghiệm theo yêu cầu giảng viên.
- [ ] Đối chiếu tài liệu môn học và chốt đề cương.
- [ ] Viết báo cáo, phân tích kết quả và chuẩn bị bảo vệ.

Xem `README.md` để chạy chương trình và các lệnh thực nghiệm.
