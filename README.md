# OptiPass GA

Ứng dụng Python mô phỏng tìm chuỗi mật khẩu mục tiêu bằng giải thuật di truyền, có giao diện tiếng Việt, các phương pháp đối chứng và công cụ thực nghiệm.

## Chạy ứng dụng

Trong PowerShell, tại thư mục dự án:

```powershell
.\.venv\Scripts\python.exe main.py
```

Nếu cài trên máy khác, dùng Python 3.11 trở lên có Tkinter:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Môi trường hiện tại đã được kiểm tra với Python 3.14.8, Tk 9.0 và Matplotlib 3.11.2. Tkinter đi kèm bộ cài Python chính thức trên Windows. Với Linux, có thể cần cài gói Tkinter của hệ điều hành.

## Demo nhanh

Giao diện có một màn hình, chỉ chạy GA, theo các bước trong slide Buổi 8.

1. Giữ cấu hình mặc định: mật khẩu `Opti2026`, tập chữ và số, quần thể N = 100, lai ghép 0,85, đột biến 0,04, tối đa 500 thế hệ.
2. Bấm **Bắt đầu**. Kết quả đúng: tìm thấy ở thế hệ 12 sau 1.270 lần đánh giá. Quan sát dòng tóm tắt, chuỗi tốt nhất (ký tự đúng vị trí tô xanh), biểu đồ fitness tốt nhất và trung bình theo thế hệ, và bảng chuỗi tốt nhất của từng thế hệ (thế hệ 0 là quần thể khởi tạo).
3. Thử ví dụ của slide: nhập `Hello World` và chọn tập **ASCII in được (95)** vì có dấu cách. Đặt **Lai ghép** = 0 để chạy không lai ghép như slide 12.
4. Bấm **Lưu kết quả** để chọn thư mục lưu. Mỗi lần lưu tạo một thư mục con riêng có dấu thời gian.

Các tham số không hiện trên giao diện được cố định: tournament k = 3, giữ lại 2 cá thể tốt nhất, lai ghép đều, seed 42. Ngân sách đánh giá được đặt bằng N × (số thế hệ + 1), nên GA chỉ dừng khi tìm thấy, hết số thế hệ hoặc khi bấm **Dừng**. So sánh với ngẫu nhiên, leo đồi, vét cạn và khảo sát tham số chạy bằng `experiments.py`.

GA chạy ở luồng nền, không thao tác trực tiếp với widget Tkinter. Nút **Dừng** giữ lại phần kết quả đã chạy.

## Mô hình và thuật toán

Mỗi cá thể là một chuỗi có cùng độ dài với chuỗi đích. Fitness là số vị trí có ký tự trùng khớp; mục tiêu là tối đa hóa fitness đến độ dài L. Khoảng cách Hamming bằng L trừ fitness.

- **GA:** khởi tạo ngẫu nhiên, chọn bố mẹ bằng tournament, lai ghép đều hoặc một điểm, đột biến trên từng ký tự và giữ cá thể tốt nhất. Tỷ lệ lai ghép áp dụng cho mỗi lần tạo con; tỷ lệ đột biến áp dụng độc lập cho từng ký tự. Đột biến có thể chọn lại ký tự cũ.
- **Ngẫu nhiên:** mỗi lần đánh giá sinh độc lập một chuỗi mới.
- **Leo đồi:** đổi ngẫu nhiên một vị trí sang ký tự khác, chấp nhận nếu fitness không giảm. Khởi tạo cũng tốn một lần đánh giá.
- **Vét cạn:** duyệt tích Descartes theo thứ tự ký tự trong alphabet. Chỉ phù hợp chạy đến hết khi không gian nhỏ; thứ tự duyệt ảnh hưởng trực tiếp số lần đánh giá.

GA và đối chứng dùng cùng **ngân sách tối đa số lần đánh giá fitness**. Mọi phép chấm điểm, gồm khởi tạo và chuỗi con trùng lặp, đều được đếm. Điểm của cá thể tinh hoa giữ nguyên được tái sử dụng. GA còn có giới hạn số thế hệ; mọi thuật toán đều dừng sớm khi tìm thấy đích.

Seed sử dụng bộ sinh ngẫu nhiên riêng. Cùng thuật toán, cấu hình, seed và môi trường sẽ tái lập được đường đi tìm kiếm; thời gian chạy có thể khác. Cùng seed giữa các thuật toán là cách ghép các lần lặp, không có nghĩa chúng sử dụng cùng một dãy ứng viên.

## Thực nghiệm dòng lệnh

So sánh ba phương pháp, mỗi phương pháp 30 lần (mặc định):

```powershell
.\.venv\Scripts\python.exe experiments.py --repeats 30
```

So sánh cả vét cạn trên không gian nhỏ gồm 3 chữ số:

```powershell
.\.venv\Scripts\python.exe experiments.py --target 789 --charset digits --repeats 30 --budget 2000 --algorithms ga random hill bruteforce
```

Khảo sát độ dài chuỗi trên cùng tập chữ và số:

```powershell
.\.venv\Scripts\python.exe experiments.py --lengths 4 6 8 12 --repeats 30 --budget 20000
```

Chuỗi đích cho mỗi độ dài được sinh từ nguồn ngẫu nhiên riêng, nên không trùng với chuỗi khởi tạo của bất kỳ lần chạy nào.

Khảo sát GA với 9 tổ hợp N = 50/100/200 và μ = 0,01/0,05/0,1; các phương pháp đối chứng chỉ chạy một nhóm cấu hình cho mỗi mục tiêu:

```powershell
.\.venv\Scripts\python.exe experiments.py --sweep --repeats 30 --budget 20000
```

Thêm `--output outputs\ten_thuc_nghiem` để chọn thư mục xuất. Dùng thư mục mới cho mỗi bộ thí nghiệm để giữ kết quả cũ. Xem toàn bộ tham số với `experiments.py --help`.

## Dữ liệu xuất và cách đọc

Nút **Lưu kết quả** trên giao diện xuất `history.csv`, `result.json` và `convergence.png`.

Thực nghiệm xuất:

- `runs.csv`: từng lần chạy, gồm toàn bộ cấu hình, seed, chuỗi đích, alphabet, kết quả và lý do dừng.
- `summary.csv`: thống kê theo thuật toán và từng cấu hình riêng; không trộn các độ dài hay tỷ lệ đột biến khác nhau. File này chỉ được tạo nếu có ít nhất một lượt chạy không bị dừng thủ công.
- `results.json`: dữ liệu gốc, thống kê, phiên bản Python, thời gian xuất và quy ước tính toán.
- `comparison.png`: tỷ lệ thành công và số lần đánh giá trung bình ± độ lệch chuẩn mẫu.

`success_rate` nằm trong khoảng 0–1. `mean_evaluations_all` và `mean_seconds_all` tính trên mọi lần chạy hoàn tất, gồm các lần không tìm thấy đích. Đây là chi phí đã sử dụng, **không phải chi phí trung bình để tìm được lời giải**. `median_evaluations_success` chỉ tính các lần thành công; để trống nếu không có lần thành công. `min_evaluations_success` và `max_evaluations_success` cho biết khoảng dao động của các lần thành công. Luôn đọc chỉ số này cùng tỷ lệ thành công.

Lần bị dừng thủ công có `stop_reason=cancelled`, được giữ trong dữ liệu gốc nhưng loại khỏi thống kê. GA đạt giới hạn thế hệ có thể chưa dùng hết ngân sách. Không so sánh chỉ bằng số thế hệ vì kích thước quần thể và elitism ảnh hưởng chi phí mỗi thế hệ. Thời gian chạy là chỉ số phụ, phụ thuộc máy và phần theo dõi giao diện.

CSV dùng UTF-8 có BOM để hỗ trợ tiếng Việt trong Excel. Mục tiêu và alphabet được lưu để tái lập thí nghiệm; dùng chuỗi giả lập cho đồ án.

## Cấu trúc dự án

- `genetic_algorithm.py`: mô hình cấu hình, hàm fitness, bốn thuật toán và lịch sử tìm kiếm; chỉ dùng thư viện chuẩn.
- `main.py`: giao diện Tkinter một màn hình chạy GA: nhập tham số, chuỗi tốt nhất, biểu đồ và bảng từng thế hệ; GA chạy ở luồng nền.
- `experiments.py`: lặp nhiều seed, thống kê, khảo sát tham số và xuất dữ liệu.
- `tests/test_search.py`: kiểm thử giới hạn ngân sách, tái lập, dừng, tính điểm và dữ liệu xuất.
- `note.md`: mô hình kỹ thuật và kế hoạch đánh giá.
- `y-tuong-do-an-GA-doan-mat-khau.md`: đề cương và các ghi chú yêu cầu môn học do người dùng cung cấp.

## Kiểm tra

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Phạm vi và giới hạn

Chương trình biết trước chuỗi mục tiêu và dùng nó để tính fitness. Đây là mô phỏng tối ưu hóa, chạy cục bộ, không kết nối hệ thống đăng nhập. Các kết quả không chứng minh khả năng dò mật khẩu thực tế.

Hàm fitness tách rời theo từng vị trí nên leo đồi có thể hiệu quả hơn GA. Mục tiêu thực nghiệm là giải thích kết quả và ảnh hưởng tham số, không giả định GA luôn vượt trội. GA không bảo đảm tìm được đích trong một ngân sách hữu hạn.

## Tài liệu tham khảo

- [DEAP: ví dụ OneMax](https://deap.readthedocs.io/en/master/examples/ga_onemax.html).
- [Python: Tkinter](https://docs.python.org/3/library/tkinter.html).
- [Matplotlib: nhúng biểu đồ vào Tk](https://matplotlib.org/stable/gallery/user_interfaces/embedding_in_tk_sgskip.html).
