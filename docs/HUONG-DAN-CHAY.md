# Kiểm tra đồ án và hướng dẫn chạy OptiPass GA

Cập nhật theo slide Buổi 8 ngày 10/11/2026; môi trường đã kiểm tra trên Windows, PowerShell, Python 3.14.8 và môi trường `.venv` hiện có của dự án.

Sau khi sắp xếp thư mục, mã nguồn nằm trong `optipass/`, tài liệu PDF/Word nằm cùng hướng dẫn này trong `docs/`. Chạy mọi lệnh bên dưới từ thư mục gốc `D:\OptiPass-GA`; dùng `-m optipass.<tên module>` thay cho đường dẫn file Python cũ.

**Định hướng chính:** áp dụng Genetic Algorithm để đoán mật khẩu. Demo và báo cáo tập trung vào cách GA tạo chuỗi, chấm fitness, chọn cha mẹ, lai ghép, đột biến và tiến hóa qua các thế hệ. Thực nghiệm nhiều seed và khảo sát tham số phục vụ đánh giá GA; các phương pháp đối chứng là phần mở rộng tùy chọn.

## 1. Đồ án đã phù hợp để báo cáo chưa?

**Phần chương trình phù hợp hướng đề 5 “Tìm hiểu và cài đặt ứng dụng bài toán Đoán mật khẩu”. Báo cáo Word hoàn chỉnh đã có ở `BAO-CAO-OptiPass-GA.docx`; file `TRANG BÌA - ĐAMH -TỐI ƯU HÓA HK261.docx` chỉ là bản mẫu gốc được giữ lại để tham khảo.**

Theo trang 2 của đề `BM-006- Đồ án MH - NM Tối ưu hoá- HK 261.docx.pdf`, nhóm gồm 1–2 sinh viên, chương trình phải chạy được và thể hiện input, output, các bước chính của mô hình tính toán; báo cáo tối đa 20 trang. Rubric chia thành đặt vấn đề/cách giải quyết 50%, run/input/output 20%, báo cáo 30%.

Những phần chương trình đã có:

- Mô hình tối ưu rõ ràng: chuỗi ứng viên cùng độ dài với mục tiêu; tối đa hóa số ký tự đúng vị trí.
- GA có khởi tạo, đánh giá fitness, chọn lọc roulette, lai một điểm ở bản nâng cấp, đột biến và elitism; có điều kiện dừng.
- Input qua cửa sổ demo, tham số dòng lệnh hoặc menu ví dụ; output có biểu đồ fitness, lịch sử thế hệ, chuỗi tốt nhất, số lần đánh giá và lý do dừng.
- Có đối chứng ngẫu nhiên, leo đồi, vét cạn và khảo sát 9 tổ hợp kích thước quần thể/tỷ lệ đột biến.
- Có xuất CSV và biểu đồ PNG phục vụ phần kết quả thực nghiệm.

Những việc cần hoàn thiện trước khi nộp:

1. **Nộp đúng file báo cáo.** Báo cáo chính thức là `BAO-CAO-OptiPass-GA.docx` (nội dung GA/đoán mật khẩu; bìa đã điền thông tin nhóm, lớp và giảng viên Trần Ngọc Việt). Trước khi nộp, đối chiếu mã lớp trên bìa với “Mã nhóm lớp học phần” trong đề và đặt tên file theo quy cách `Mã SV_Ho va ten SV_...` của đề. File `TRANG BÌA - ĐAMH -TỐI ƯU HÓA HK261.docx` vẫn còn nội dung Naive Bayes của bản mẫu gốc nên chỉ dùng để tham khảo bố cục, không nộp file này.
2. **Ghi đúng phạm vi ứng dụng.** Đề yêu cầu ứng dụng thực tế; chương trình hiện là mô phỏng biết trước mục tiêu để chấm số vị trí đúng. Cần giải thích mô hình này và giới hạn áp dụng. Đề không nói rõ mô phỏng như vậy có được chấp nhận cho yêu cầu “thực tế”, nên chưa thể khẳng định đáp ứng hoàn toàn chỉ từ code. Không cần bổ sung kết nối tài khoản thật để minh họa thuật toán.
3. **Dùng đúng giao diện đang có.** Cửa sổ `gui.py` là demo chính. Không có `OptiPass-GA.ipynb` trong thư mục hiện tại; không hướng dẫn người xem mở notebook chưa tồn tại.
4. **Giữ kết luận sát trọng tâm và dữ liệu.** Nội dung chính đánh giá GA tìm được mật khẩu hay chưa, fitness tiến triển thế nào và tham số ảnh hưởng ra sao. Cấu hình GA tốt nhất trong khảo sát chỉ là tốt nhất trong 9 cấu hình trên cùng mục tiêu và ngân sách. Nếu đưa đối chứng vào phần mở rộng, cần trình bày đúng kết quả đo được.
5. **Chỉ đưa số liệu tái lập được vào báo cáo.** Các bảng so sánh và khảo sát cũ thuộc preset `legacy`; bản mặc định mới là roulette/lai một điểm. Không gán số liệu của cấu hình cũ cho hai chế độ bài học hiện tại.

Đề không nêu bắt buộc phải có giao diện web/desktop. Theo lựa chọn của người dùng, đồ án đã có cửa sổ desktop để minh họa phần run/input/output và quá trình GA tiến hóa; có thể dùng ảnh cửa sổ cùng dữ liệu lịch sử trong báo cáo.

## 2. Demo theo slide Buổi 8

Mở [OptiPass-GA.py](../OptiPass-GA.py), hoặc chạy từ thư mục gốc:

```powershell
cd D:\OptiPass-GA
.\.venv\Scripts\pythonw.exe -m optipass.gui
```

1. Chọn **Theo slide 12**: mục tiêu `Hello World`, `ascii`, roulette, xác suất lai 0, E=0. Đây là tham chiếu bài mật khẩu ở trang 12, không có lai ghép.
2. Chọn **Nâng cấp nhẹ**: vẫn `Hello World` và roulette, thêm lai một điểm với xác suất 0,85, giữ E=2 cá thể tốt. Các ví dụ ở trang 18/23 minh họa lai một điểm; trang 31 có giữ cá thể tốt. Bản cài đặt chỉ tạo một con mỗi lượt ghép.
3. N=100, μ=0,04, tối đa 500 thế hệ, seed=42 là tham số của bản cài đặt; slide 12 không ấn định chúng. Có thể sửa mục tiêu, tập ký tự và tham số để khảo sát. Đổi chế độ đặt lại mục tiêu, tập ký tự, xác suất lai và E; các ô khác giữ giá trị đang nhập.
4. Bấm **Chạy GA**. Tab **Hội tụ & lịch sử** hiển thị fitness tốt nhất đã gặp, fitness trung bình và số lần đánh giá.
5. Mở **Quần thể & toán tử GA**. Bảng là quần thể cha mẹ ở thế hệ g−1 để sinh thế hệ g: nhiễm sắc thể, fitness, pᵢ và n·pᵢ. Bên phải là một con thật của lần chạy, gồm cha/mẹ, điểm cắt, trước/sau đột biến, vị trí đổi và fitness con.
6. Chọn thế hệ trong hộp **Xem thế hệ** hoặc chọn dòng lịch sử để phân tích lại; tắt **Theo dõi thế hệ mới** để giữ bản đang xem. Các dấu nháy trong bảng chỉ giúp thấy dấu cách, không phải gene bổ sung.
7. **Dừng** ngắt tại ranh giới thế hệ; **Chạy GA** tạo lần chạy mới. Sau khi hoàn tất, **Lưu kết quả** tạo `outputs/gui_<thời gian>` gồm report, CSV lịch sử và JSON có toàn bộ quần thể/ví dụ sinh con đã ghi.

Roulette dùng pᵢ=fᵢ/Σf; nếu Σf=0 thì chọn đều. n·pᵢ là kỳ vọng của n lượt chọn, không phải số con thực tế. Cha mẹ có thể trùng nhau. Kỷ lục fitness tốt nhất được ghi nhận riêng; khi E=0, cá thể giữ kỷ lục có thể không còn trong quần thể hiện tại. Fitness trung bình có thể giảm.

Kiểm tra seed 42 của bản nâng cấp: tìm `Hello World`, **11/11**, **103 thế hệ**, **10.189 đánh giá**. Đây là một lần kiểm tra, chưa chứng minh bản nâng cấp tốt hơn trên mọi cấu hình. GUI dùng Tkinter, không cần thư viện giao diện mới.

### Chạy bằng terminal

```powershell
# Tham chiếu slide 12: không lai, không giữ cá thể
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --preset slide --details --output outputs\slide
# Nâng cấp nhẹ: roulette + lai một điểm + E=2
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --preset enhanced --details --output outputs\enhanced
# Nhập mục tiêu tùy ý
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --interactive
# Tái lập cấu hình cũ (tournament/lai đều)
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --preset legacy
```

Mặc định `enhanced`, mục tiêu `Hello World`, `ascii`. `--demo` vẫn có menu Opti2026/789/Hello World/giới hạn 3 thế hệ. `--selection`, `--crossover-method`, `--crossover`, `--elitism` ghi đè giá trị preset nếu cần. `--details` thêm quần thể và ví dụ sinh con vào JSON; CSV lịch sử vẫn chỉ chứa 5 cột tóm tắt. Dùng thư mục output mới để giữ kết quả cũ.

Nguồn: [slide Buổi 8](<NM Tối ưu hoá (LT) - HK261 - Buổi 8.pdf>), trang 10–12, 17–19, 22–24 và 31.

## 3. Cài môi trường trên máy mới

Máy hiện tại đã có `.venv` và các thư viện cần thiết; có thể bỏ qua bước này. Trên máy chưa có môi trường, dùng Python 3.14 là dòng phiên bản đã được kiểm chứng trong lượt kiểm tra này:

```powershell
cd D:\OptiPass-GA
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Thay đường dẫn `D:\OptiPass-GA` nếu đặt dự án ở nơi khác. Nếu không có lệnh `py`, dùng `python -m venv .venv` sau khi kiểm tra `python --version`. Không tạo lại môi trường đang có chỉ để chạy demo.

`genetic_algorithm.py` dùng thư viện chuẩn; `experiments.py` cần Matplotlib. Các dependency đang được ghim phiên bản trong `requirements.txt`; chưa kiểm tra cài mới trên các phiên bản Python khác trong lượt này.

## 4. Đánh giá GA để lấy số liệu báo cáo

Để đánh giá hai chế độ mới, chạy `python -m optipass.experiments --preset slide --repeats 30 --output outputs/slide_eval` và lệnh tương ứng `--preset enhanced --output outputs/enhanced_eval`, giữ cùng `--budget`, N, μ, mục tiêu, alphabet. Các kết quả số ở phần dưới là dữ liệu lịch sử của `legacy`, không phải kết quả mới.

Thử nhanh GA 3 lần:

```powershell
.\.venv\Scripts\python.exe -m optipass.experiments --preset legacy --repeats 3 --output outputs\thu_nhanh
```

Lấy số liệu GA, 30 lần, seed 42–71, ngân sách 20.000 lần đánh giá:

```powershell
.\.venv\Scripts\python.exe -m optipass.experiments --preset legacy --repeats 30 --output outputs\ga
```

Số liệu GA đã kiểm tra trước khi đổi chế độ mặc định: thành công **30/30**, trung bình **2.595,4** lần đánh giá; trung vị trên các lần thành công **2.158,5**. Dùng các chỉ số này để đánh giá khả năng tìm mật khẩu của GA trong ngân sách đã đặt.

Khảo sát 9 cấu hình GA:

```powershell
.\.venv\Scripts\python.exe -m optipass.experiments --preset legacy --sweep --repeats 30 --output outputs\khao_sat
```

Cấu hình N=50, μ=0,1 có trung bình đánh giá thấp nhất trong 9 cấu hình đã thử: **2.133,7**, thành công **30/30**. Cấu hình N=50, μ=0,01 chỉ thành công **25/30**. Lệnh mặc định hiện chỉ chạy GA, nên xuất 270 dòng kết quả khi lặp 30 lần cho 9 cấu hình.

Tùy chọn mở rộng: so sánh thêm đối chứng. Phần này không bắt buộc cho demo chính:

```powershell
.\.venv\Scripts\python.exe -m optipass.experiments --preset legacy --algorithms ga random hill --repeats 30 --output outputs\so_sanh
```

Muốn có thêm vét cạn thì dùng không gian nhỏ:

```powershell
.\.venv\Scripts\python.exe -m optipass.experiments --preset legacy --target 789 --charset digits --budget 2000 --repeats 30 --algorithms ga random hill bruteforce --output outputs\khong_gian_nho
```

Kết quả đã xác minh: GA 30/30, ngẫu nhiên 25/30, leo đồi 30/30, vét cạn 30/30. Vét cạn tìm `789` ở lần đánh giá thứ 790 do duyệt từ `000`.

Mỗi thư mục thực nghiệm chứa:

- `runs.csv`: dữ liệu từng lần chạy.
- `summary.csv`: thống kê tổng hợp, mở bằng Excel.
- `comparison.png`: tỷ lệ thành công và chi phí đánh giá trung bình.

Đọc tỷ lệ thành công trước, sau đó đọc chi phí. Trung bình số đánh giá tính cả lần thất bại; trung vị khi thành công chỉ tính các lần tìm thấy. Số thế hệ không phải số lần đánh giá. Với N=100 và elitism=2, thế hệ đầy đủ sau khởi tạo chỉ chấm 98 cá thể mới; thế hệ cuối có thể dừng giữa chừng.

Các số liệu ở mục này tái lập được bằng các lệnh bên trên. Bằng chứng cho bảng thực nghiệm trong báo cáo Word nằm ở `outputs/report_20261110` (`runs.csv`, `summary.csv`, `manifest.json`, `tests.txt` và script `collect_results.py`). Thư mục `outputs` bị Git bỏ qua; khi đóng gói nộp bài cần chủ động kèm thư mục này.

## 5. Bố cục báo cáo đề xuất

Tên đề tài: **“Ứng dụng giải thuật di truyền (Genetic Algorithm) để đoán mật khẩu”**. Phần phạm vi và mô hình tính toán giải thích cách dùng mật khẩu đích để chấm fitness trong mô phỏng.

Giữ tổng bản nộp không quá 20 trang; có thể bố trí khoảng 18 trang như sau:

1. Bìa và thông tin thành viên: 1 trang.
2. Mục lục: 1 trang.
3. Đặt vấn đề, phạm vi mô phỏng, input/output: 2 trang.
4. Cơ sở GA và mô hình tối ưu: 3 trang. Nêu chuỗi `s`, mục tiêu `t`, tập ký tự `A`, độ dài `L`, công thức `F(s) = tổng 1[s[j] = t[j]]`, không gian `|A|^L`, các toán tử và điều kiện dừng.
5. Cài đặt: 3 trang. Giải thích `SearchConfig`, `fitness`, `_genetic`, các toán tử GA, vòng lặp chính và cách cửa sổ nhận kết quả từng thế hệ; chọn đoạn mã tiêu biểu thay vì chép toàn bộ code.
6. Thực nghiệm và thảo luận: 5 trang. Ghi cấu hình, seed, ngân sách; trình bày quá trình GA đoán mật khẩu, lịch sử fitness, trường hợp dừng sớm, 30 lần chạy GA và khảo sát tham số. Các phương pháp đối chứng có thể đưa vào phần mở rộng nếu còn dung lượng.
7. Kết luận, giới hạn, hướng phát triển: 2 trang.
8. Tài liệu tham khảo thực sự đã dùng: 1 trang.

Nên có lưu đồ GA, ảnh cửa sổ thể hiện input/output và biểu đồ hội tụ, bảng lịch sử rút gọn và các biểu đồ thực nghiệm. Khi đưa fitness trung bình vào báo cáo, ghi rõ thế hệ cuối có thể là quần thể chưa đủ N. Báo cáo hiện tại mô tả roulette/lai một điểm cho `enhanced`; giải thích riêng `slide` bỏ lai, E=0. Chỉ mô tả tournament/lai đều khi dùng dữ liệu `legacy`.

## 6. Kịch bản demo ngắn

1. Giới thiệu: “Em dùng Genetic Algorithm để đoán mật khẩu bằng cách tiến hóa một quần thể các chuỗi ứng viên.”
2. Mở cửa sổ, nhập mật khẩu, chọn tập ký tự và bấm **Chạy GA**. Giải thích fitness với `Opti2000` so với `Opti2026`: đúng 6/8 vị trí.
3. Chỉ vào chuỗi đoán, fitness, thế hệ và số lần đánh giá; liên hệ với chọn lọc, lai ghép, đột biến và elitism.
4. Khi GA dừng, kiểm tra mật khẩu đã tìm thấy hay chỉ đạt một phần fitness. Có thể dùng menu chọn 4 để minh họa giới hạn 3 thế hệ.
5. Trình bày thêm kết quả nhiều seed và khảo sát tham số GA; giải thích mật khẩu đích chỉ phục vụ chấm fitness trong mô hình.

Chi tiết các lệnh đã thực thi và bằng chứng kiểm tra nằm trong [notes/experiments.md](../notes/experiments.md).
