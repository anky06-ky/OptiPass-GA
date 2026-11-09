# Ý tưởng đồ án: Tìm hiểu và cài đặt ứng dụng đoán mật khẩu bằng giải thuật di truyền

## Tổng quan

Đề tài chọn đề 5 (Đoán mật khẩu) trong BM-006 của môn Nhập môn Tối ưu hoá, không gộp với đề 4: mô phỏng bài toán đoán mật khẩu và giải bằng giải thuật di truyền (GA) làm phương pháp tối ưu.

- **Yêu cầu của đề:** cài đặt ứng dụng thực tế, chương trình phải chạy có input, output và các bước chính.
- **Trọng tâm báo cáo:** bài toán đoán mật khẩu, cách GA giải bài toán này, so sánh với vét cạn và ảnh hưởng của tham số; GA là công cụ giải chứ không phải mục tiêu riêng.
- **Hình thức:** nhóm 1-2 sinh viên, báo cáo tối đa 20 trang, làm trong 7 ngày, đề cương và bảo vệ vào tuần 10-11.
- **Thang điểm:** đặt vấn đề và cách giải 5,0đ; Run input/output 2,0đ; báo cáo 3,0đ.

## Đặt vấn đề

Không gian tìm kiếm tăng theo hàm mũ khi độ dài chuỗi tăng. Đề tài khảo sát khả năng tìm kiếm có định hướng của GA trong mô hình cung cấp fitness đếm ký tự khớp, đồng thời so sánh với các phương pháp đối chứng.

- **Bài toán:** tìm chuỗi ký tự s trùng với mật khẩu mục tiêu t đã biết trong chương trình (mô phỏng).
- **Vì sao không vét cạn:** mật khẩu 8 ký tự trên 95 ký tự in được có 95⁸ ≈ 6,6×10¹⁵ khả năng; với tập chữ và số mặc định của chương trình (62 ký tự) là 62⁸ ≈ 2,2×10¹⁴. Vét cạn cần trung bình (|A|^L + 1)/2 lần thử.
- **Vì sao chọn GA:** GA là phương pháp tối ưu không cần đạo hàm, cho phép minh họa chọn lọc, lai ghép và đột biến trên chuỗi ký tự. Tốc độ hội tụ và hiệu quả tương đối cần được đánh giá bằng thực nghiệm.

## Mô hình tính toán

Hàm thích nghi đếm số vị trí ký tự khớp với mật khẩu, và GA tìm chuỗi làm hàm này đạt giá trị tối đa L (độ dài mật khẩu).

```latex
F(s) = \sum_{j=1}^{L} \mathbf{1}(s_j = t_j), \qquad d(s) = L - F(s)
```

Trong đó F(s) cần tối đa hoá, còn d(s) là khoảng cách Hamming cần tối thiểu hoá. Bài toán kết thúc khi F(s) = L.

1. Khởi tạo quần thể gồm các chuỗi ngẫu nhiên có độ dài L.
2. Tính fitness F(s) cho từng cá thể.
3. Chọn lọc bố mẹ bằng tournament, ưu tiên fitness cao.
4. Lai ghép (một điểm hoặc đều) để tạo cá thể con.
5. Đột biến: thay ngẫu nhiên một số ký tự để giữ đa dạng.
6. Giữ lại cá thể tốt nhất (elitism), lặp từ bước 2 đến khi F(s) = L hoặc hết số thế hệ.

Bảng dưới khớp với cấu hình mặc định của chương trình; cột khảo sát là các giá trị dùng trong thực nghiệm. Giá trị mặc định chỉ là điểm bắt đầu, chưa phải cấu hình tối ưu.

| Tham số | Mặc định | Khảo sát |
| --- | --- | --- |
| Kích thước quần thể N | 100 | 50, 100, 200 |
| Tournament | k = 3 | |
| Tỉ lệ đột biến μ (mỗi ký tự) | 0,04 | 0,01; 0,05; 0,1 |
| Lai ghép | đều, tỉ lệ 0,85 | |
| Elitism | 2 cá thể | |
| Tập ký tự | chữ và số (62 ký tự) | chữ số, chữ thường, chữ và số, ASCII in được (95) |
| Độ dài chuỗi | 8 (`Opti2026`) | 4, 6, 8, 12 |
| Ngân sách đánh giá fitness | 20.000 | |
| Số thế hệ tối đa | 500 | |

Với ngân sách 20.000 và N ≥ 50, ngân sách luôn hết trước giới hạn 500 thế hệ (N = 50 chạy tối đa 416 thế hệ, N = 100 là 204, N = 200 là 100). Vì vậy lần chạy chưa tìm thấy đích sẽ dừng do hết ngân sách.

## Input, output (mục Run, 2,0đ)

Chương trình phải chạy được và cho thấy rõ dữ liệu vào, dữ liệu ra và các bước chính.

| | Nội dung |
| --- | --- |
| Input | Mật khẩu mục tiêu, tập ký tự, thuật toán, seed, ngân sách đánh giá và các tham số GA |
| Output | Chuỗi tốt nhất, fitness, khoảng cách Hamming, số lần đánh giá, số thế hệ, thời gian chạy, lý do dừng |
| Theo dõi | Chuỗi tốt nhất, fitness tốt nhất và trung bình ở mỗi thế hệ; bảng từng thế hệ trên giao diện, giống các bảng thế hệ trong slide Buổi 8 |
| Biểu đồ | Fitness theo thế hệ trên giao diện, theo số lần đánh giá trong file `convergence.png`; vẽ bằng matplotlib như cách Lab 5 vẽ loss |

## Thử nghiệm và đánh giá

Thử nghiệm nên cho thấy tham số nào ảnh hưởng nhiều nhất đến tốc độ hội tụ của GA.

- Thay đổi tỉ lệ đột biến (0,01; 0,05; 0,1) và kích thước quần thể (50, 100, 200), so sánh tỷ lệ thành công và số lần đánh giá fitness. Số thế hệ chỉ để tham khảo, vì chi phí mỗi thế hệ phụ thuộc N.
- Thay đổi độ dài mật khẩu (4, 6, 8, 12 ký tự).
- Chạy 30 lần mỗi cấu hình với seed khác nhau; báo trung bình, trung vị và min–max, vì GA có tính ngẫu nhiên và kết quả phân tán mạnh.
- So sánh với tìm kiếm ngẫu nhiên và leo đồi theo cùng ngân sách tối đa số lần đánh giá fitness; thêm vét cạn trên không gian nhỏ.
- Báo cáo tỷ lệ thành công cùng chi phí đánh giá. Không gộp các lần hết ngân sách thành thời gian tìm được lời giải; loại các lần dừng thủ công khỏi thống kê.

## Giới hạn của mô hình

Đây là mô phỏng, nên cần nêu rõ trong báo cáo rằng hệ thống thật không cung cấp tín hiệu hướng dẫn như hàm fitness ở đây.

- Hàm fitness biết trước mật khẩu và phản hồi số ký tự đúng vị trí.
- Mô hình giả định biết trước độ dài L (lấy từ chuỗi mục tiêu) và được gọi hàm fitness không giới hạn số lần.
- Nếu chỉ được kiểm tra toàn bộ chuỗi đúng hay sai, hàm fitness đếm ký tự khớp ở đây không còn áp dụng được.
- GA không bảo đảm tìm được đích trong ngân sách hữu hạn. Vì fitness tách rời theo vị trí, leo đồi có thể hiệu quả hơn; cần đo kết quả thay vì giả định GA luôn vượt trội.

## Mức độ toán và tính toán

Đề tài ít toán và gần như không phải tính tay, nặng về lập trình và thử nghiệm.

- **Cần:** hàm fitness (phép đếm) và vài công thức chi phí cho phần so sánh, với |A| là số ký tự: vét cạn trung bình (|A|^L + 1)/2 lần thử, tối đa |A|^L; tìm kiếm ngẫu nhiên trung bình |A|^L; dò từng vị trí (đổi lần lượt từng ký tự, giữ ký tự làm F tăng) tối đa 1 + L(|A| − 1), trung bình khoảng 1 + L(|A| − 1)/2. Nếu dùng roulette thì thêm xác suất chọn theo tỉ lệ fitness; dùng tournament thì không cần. Slide Buổi 8 dạy roulette; lý do đồ án giữ tournament và số liệu so sánh nằm trong `note.md`, mục 3.
- **Không cần:** đạo hàm, gradient, ma trận, giải hệ phương trình như Lab 1, 2, và không cần chứng minh hội tụ.
- **Phải làm thay:** cài đặt thuật toán, giao diện input/output, các đối chứng và công cụ thực nghiệm; chạy thử nghiệm, vẽ biểu đồ và viết nhận xét.

## Điều chỉnh so với ghi chú ban đầu

Ghi chú ban đầu đúng hướng nhưng lẫn nhiều nội dung không dùng cho GA đoán mật khẩu.

- **Bỏ:** MSE, MAE, MBE, Huber, cross-entropy, phân rã ma trận, SVM vì lạc đề và tốn trang trong giới hạn 20 trang.
- **Giữ:** khoảng cách Hamming d(s) = L − F(s) làm "sai số" của bài toán, nếu muốn liên hệ với Lab 5.
- **Thêm:** tham số GA, input/output, biểu đồ, thử nghiệm, so sánh vét cạn, phần giới hạn.

## Dàn ý báo cáo (tối đa 20 trang)

Dàn ý chia 6 phần, tổng 14-20 trang, trong đó phần 1-3 ứng với mục đặt vấn đề và cách giải (5,0đ), phần 4-5 ứng với mục Run (2,0đ).

| Phần | Nội dung | Số trang |
| --- | --- | --- |
| 1 | Đặt vấn đề, mục tiêu | 1-2 |
| 2 | Cơ sở lý thuyết GA | 3-4 |
| 3 | Mô hình hoá bài toán, hàm fitness | 2-3 |
| 4 | Cài đặt: thuật toán, tham số, mã nguồn chính | 3-4 |
| 5 | Kết quả chạy: input, output, biểu đồ, thử nghiệm | 4-5 |
| 6 | Đánh giá, giới hạn, kết luận | 1-2 |

## Việc cần làm tiếp

- [ ] Khi nộp đề cương, báo thầy: làm đề 5 (đoán mật khẩu), giải bằng giải thuật di truyền
- [ ] Hỏi thầy: mô phỏng có được tính là "ứng dụng thực tế" không; bìa, mục lục có tính vào giới hạn 20 trang không
- [x] Cài đặt Python: chạy GA, giao diện input/output, xem lại lịch sử và biểu đồ fitness theo số đánh giá
- [x] Cài đặt đối chứng ngẫu nhiên, leo đồi, vét cạn và thực nghiệm nhiều seed, xuất CSV/JSON/PNG
- [x] Kiểm thử ngân sách, tính tái lập, dừng tác vụ và dữ liệu xuất
- [ ] Chạy đầy đủ các cấu hình thực nghiệm, ghi tỷ lệ thành công và chi phí đánh giá
- [ ] Viết đề cương nộp vào tuần 10-11
- [x] Đối chiếu GA với slide Buổi 8: giữ tournament, giao diện một màn hình có bảng từng thế hệ
- [ ] Xem lại slide Buổi 7 và Lab 78 (chưa đọc được) để bám cách thầy trình bày
