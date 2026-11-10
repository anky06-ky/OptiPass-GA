# Giải thích đồ án OptiPass GA và hướng dẫn demo

Tài liệu này giúp bạn hiểu code, chạy demo và trình bày đồ án Nhập môn Tối ưu hóa về tìm chuỗi bằng giải thuật di truyền.

Mã nguồn nằm trong `optipass/`; chạy các lệnh bên dưới từ thư mục gốc dự án. Đề bài PDF và bản Word báo cáo hiện có nằm trong `docs/` cùng tài liệu này.

**Trọng tâm:** dùng GA để đoán mật khẩu và giải thích quá trình tiến hóa. Mở cửa sổ bằng `.\.venv\Scripts\pythonw.exe -m optipass.gui`, nhập mật khẩu và bấm **Chạy GA** để xem fitness qua từng thế hệ. Phần thực nghiệm mặc định chỉ đánh giá GA; so sánh các phương pháp khác là phần mở rộng tùy chọn. Xem [hướng dẫn chạy](HUONG-DAN-CHAY.md). Hiện chưa có file notebook trong thư mục.

## 1. Đồ án đang làm gì?

Chương trình tìm một chuỗi mục tiêu; mặc định `Hello World` theo ví dụ ở trang 12 của slide Buổi 8. Nó tạo nhiều chuỗi đoán, chấm điểm rồi cải thiện các chuỗi qua nhiều thế hệ bằng giải thuật di truyền (Genetic Algorithm, viết tắt GA).

Điểm của một chuỗi là số ký tự **đúng cả giá trị lẫn vị trí**. Khi tất cả vị trí đúng thì tìm thấy mục tiêu.

Chương trình biết trước chuỗi mục tiêu để chấm điểm. Đây là mô phỏng tối ưu hóa, không phải công cụ kết nối website hay dò tài khoản thật.

## 2. Tại sao đây là bài toán tối ưu?

Ta có chuỗi đích `t` dài `L` và tập ký tự cho phép `A`. Cần tìm chuỗi `s` dài `L`, mỗi ký tự nằm trong `A`, sao cho fitness lớn nhất:

```text
F(s) = tổng số vị trí j mà s[j] bằng t[j]
0 ≤ F(s) ≤ L
Mục tiêu: F(s) = L
```

Ví dụ:

```text
Mục tiêu : Opti2026
Chuỗi thử: Opti2000
Vị trí   : ^^^^^^..
Fitness  : 6/8
```

Dấu `^` nghĩa là đúng vị trí; dấu `.` nghĩa là sai. Fitness 6/8 nghĩa là đúng 6 trong 8 vị trí, không có nghĩa là xác suất tìm ra mật khẩu bằng 75%.

Với tập chữ hoa, chữ thường và số có 62 ký tự, chuỗi dài 8 có `62^8` khả năng. GA dùng điểm fitness để hướng tìm kiếm đến các chuỗi tốt hơn, thay vì chỉ đoán độc lập hoặc duyệt lần lượt.

## 3. Giải thích GA bằng ngôn ngữ dễ hiểu

- **Gene:** một ký tự ở một vị trí trong chuỗi.
- **Cá thể:** một chuỗi đoán hoàn chỉnh.
- **Quần thể:** tập N cá thể cùng tồn tại trong một thế hệ.
- **Fitness:** số vị trí đúng; càng lớn càng tốt.
- **Thế hệ:** một vòng thay thế quần thể bằng các cá thể mới và những cá thể được giữ lại.

Bản **Nâng cấp nhẹ** đi qua các bước sau. Bản **Theo slide 12** cùng quy trình nhưng bỏ lai ghép và đặt E=0; slide 12 không yêu cầu elitism. N=100, μ=0,04 và seed=42 là lựa chọn của bản cài đặt:

1. **Khởi tạo:** sinh ngẫu nhiên N chuỗi và tính điểm. Đây là thế hệ 0.
2. **Giữ cá thể tốt (elitism):** sao chép 2 cá thể tốt nhất sang thế hệ tiếp theo. Điểm cũ được dùng lại.
3. **Chọn cha mẹ bằng roulette:** pᵢ=fᵢ/Σf. Cá thể có fitness cao có cơ hội cao hơn, không bảo đảm được chọn. Nếu mọi fitness bằng 0 thì chọn đều. Chọn độc lập, cha mẹ có thể trùng nhau.
4. **Lai một điểm:** với xác suất 0,85, chọn điểm cắt bên trong chuỗi, ghép đầu cha với đuôi mẹ để tạo một con. Ví dụ cha `11000`, mẹ `10011`, cắt sau gene 2: `11|000` + `10|011` → `11|011`, giống ví dụ trang 18. Nếu không lai thì sao chép cha để đột biến.
5. **Đột biến:** mỗi vị trí có xác suất 0,04 được chọn lại một ký tự ngẫu nhiên. Ký tự được chọn lại có thể giống ký tự cũ.
6. **Đánh giá con:** tính fitness, tăng bộ đếm đánh giá và đưa con vào thế hệ mới.
7. Lặp bước chọn cha mẹ, lai ghép, đột biến và đánh giá đến khi đủ quần thể hoặc phải dừng; sau đó ghi lịch sử thế hệ.

Ba điều kiện dừng là tìm thấy mục tiêu, hết ngân sách đánh giá hoặc đạt giới hạn thế hệ. Chương trình kiểm tra tìm thấy trước, nên nếu vừa dùng hết ngân sách và vừa tìm thấy thì vẫn báo thành công.

Đột biến giúp tạo ký tự mới khi quần thể thiếu ký tự cần thiết ở một vị trí. Elitism giữ lại nghiệm tốt đã có. Cả hai đều có vai trò riêng; không nên hiểu đột biến càng cao hoặc quần thể càng lớn thì luôn tốt hơn.

## 4. Các file code có nhiệm vụ gì?

### gui.py — cửa sổ demo chính

Nhập mật khẩu, tập ký tự, tham số và bấm **Chạy GA**. GUI gọi `run_search` từ file thuật toán, nhận snapshot của từng thế hệ và cập nhật chuỗi đoán, fitness, biểu đồ và bảng lịch sử. Thuật toán chạy trong luồng riêng để cửa sổ vẫn thao tác được. Nút **Dừng** kết thúc lần chạy; chạy lại sẽ khởi tạo một lần mới. Nút **Lưu kết quả** xuất dữ liệu của lần chạy đã hoàn tất.

### genetic_algorithm.py — thuật toán và demo một lần chạy

Các phần nên đọc theo thứ tự:

1. `CHARSETS`, `ALGORITHMS`, `STOP_REASONS`: tập ký tự, tên thuật toán và lý do dừng.
2. `SearchConfig`: cấu hình đầu vào. `check()` kiểm tra các điều kiện cấu hình đang hỗ trợ.
3. `fitness(candidate, target)`: đếm ký tự trùng ở cùng vị trí. Các thuật toán tạo chuỗi cùng độ dài với mục tiêu trước khi chấm điểm.
4. `_Run`: giữ bộ sinh số ngẫu nhiên, số lần đánh giá, chuỗi tốt nhất và lý do dừng.
5. `_roulette`, `roulette_probabilities`, `_one_point`: chọn cha/mẹ theo fitness và lai một điểm; `_tournament` dành cho cấu hình cũ `legacy`.
6. `_genetic`: vòng lặp GA vừa giải thích ở phần 3.
7. `_baseline`: ba thuật toán đối chứng gồm ngẫu nhiên, leo đồi và vét cạn.
8. `run_search`: nhận cấu hình và mã thuật toán; trả về `SearchResult` chứa kết quả và lịch sử.
9. `match_positions`, `format_result`, `export_result`: đánh dấu vị trí đúng/sai, tóm tắt và lưu kết quả.
10. `input_password`, `select_demo`, `main`: nhập mật khẩu, chọn ví dụ, đọc tham số và in kết quả từng thế hệ ngay trong lúc GA chạy.

Đầu vào chính: mục tiêu, tập ký tự, N, xác suất lai ghép, xác suất đột biến, số thế hệ tối đa và seed. Đầu ra: chuỗi tốt nhất, điểm, số lần đánh giá, lý do dừng và lịch sử.

### experiments.py — đánh giá GA qua nhiều lần chạy

- `run_experiments`: chạy từng thuật toán nhiều lần. Seed tăng từ 42, 43, 44… để có nhiều lần thử mà vẫn tái lập được.
- `summarize`: gom theo thuật toán, N và tỷ lệ đột biến rồi tính thống kê. Các nhóm trong một lệnh CLI dùng chung mục tiêu và ngân sách.
- `print_table`: in số lần thành công, đánh giá trung bình và trung vị số đánh giá khi thành công.
- `write_csv`, `save_chart`: lưu dữ liệu và biểu đồ so sánh.
- `main`: chọn các kịch bản chạy, gồm khảo sát 9 tổ hợp N và tỷ lệ đột biến nếu có `--sweep`.

Đầu vào: cấu hình, số lần lặp và danh sách thuật toán (mặc định chỉ GA). Đầu ra: bảng thống kê, `runs.csv`, `summary.csv` và `comparison.png`. Chỉ thêm đối chứng bằng `--algorithms` khi cần phần thảo luận mở rộng.

## 5. Nhập mật khẩu và xem GA đoán trong cửa sổ

Mở [OptiPass-GA.py](../OptiPass-GA.py) bằng Python hoặc chạy:

```powershell
.\.venv\Scripts\pythonw.exe -m optipass.gui
```

1. Chọn **Theo slide 12** hoặc **Nâng cấp nhẹ**; mục tiêu mặc định `Hello World`, tập `ascii`. Có thể nhập mục tiêu khác.
2. Chọn `alnum` cho chữ/số, `digits` cho số hoặc `ascii` nếu có dấu câu/dấu cách.
3. Giữ tham số mặc định và bấm **Chạy GA**.
4. Theo dõi chuỗi đoán và biểu đồ fitness; cột bên phải ghi từng thế hệ. Màu thanh tiến trình thể hiện tỷ lệ vị trí đã khớp, không phải xác suất tìm ra mật khẩu.
5. Mở tab **Quần thể & toán tử GA**, chọn thế hệ để xem pᵢ, n·pᵢ và một con thật: cha/mẹ, điểm cắt, trước/sau đột biến. Bảng nguồn ở thế hệ g−1, con ở thế hệ g. Tắt **Theo dõi thế hệ mới** để giữ bản phân tích.
6. Bấm **Lưu kết quả** sau khi hoàn tất; JSON lưu chi tiết quần thể và các ví dụ sinh con.

Nhịp hiển thị giúp quan sát mà không thay đổi kết quả GA. Cửa sổ mặc định mở tối đa để biểu đồ và bảng cùng hiển thị rõ.

### Tùy chọn terminal

Mở terminal trong thư mục `D:\OptiPass-GA`:

```powershell
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --interactive
```

Nhập mật khẩu mục tiêu và chọn tập ký tự. Để trống hai lần sẽ dùng `Hello World` và tập `ascii`. Chọn `--preset slide` để không lai, `--preset enhanced` để nâng cấp, `--preset legacy` để tái lập cấu hình cũ. Với mật khẩu chỉ có số có thể chọn `digits`; có dấu câu/dấu cách thì chọn `ascii`. GA vẫn phải tự tạo và cải thiện các chuỗi ứng viên; mật khẩu đích chỉ dùng để xác định độ dài và chấm fitness. Chế độ này tự lưu lịch sử và kết quả.

Muốn dùng ví dụ có sẵn, chạy:

```powershell
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --demo
```

Menu có 4 ví dụ:

1. `Opti2026`: ví dụ cơ bản, tập chữ và số.
2. `789`: chuỗi ngắn, tập chữ số, dễ quan sát.
3. `Hello World`: có dấu cách nên dùng tập ASCII.
4. `Opti2026` với tối đa 3 thế hệ: để giải thích trường hợp chưa tìm thấy.

Nhập số rồi Enter. Enter không nhập số sẽ chọn 1; nhập `q` để thoát. Menu chọn mục tiêu và tập ký tự thay cho `--target`, `--charset`; ví dụ 4 còn đặt số thế hệ tối đa là 3. Các tham số khác giữ theo lệnh đã nhập hoặc mặc định.

Menu tự lưu mỗi lần chạy vào một thư mục riêng trong `outputs/demo_<thời gian>`:

- `report.txt`: kết quả dễ đọc bằng tiếng Việt.
- `history.csv`: từng thế hệ, mở được bằng Excel.
- `result.json`: toàn bộ cấu hình, kết quả và lịch sử để kiểm tra lại.

Muốn chạy trực tiếp và chọn thư mục lưu:

```powershell
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --output outputs\demo_bao_cao
```

Chạy bình thường không có `--demo`, `--interactive` hoặc `--output` chỉ in ra terminal. Nếu chỉ định lại cùng một thư mục `--output`, các file cùng tên được ghi đè; dùng thư mục mới để giữ kết quả cũ.

Đổi seed để thử một lần chạy khác:

```powershell
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --seed 43
```

Trên máy mới, cài Python 3.11 trở lên (đã kiểm thử trên 3.14.8) rồi tạo môi trường:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

File GA chỉ dùng thư viện chuẩn. Matplotlib dùng trong file thực nghiệm để vẽ biểu đồ.

## 6. Đọc kết quả thế nào?

- **Thế hệ 0:** quần thể ngẫu nhiên lúc khởi tạo, chưa phải một vòng tiến hóa.
- **Chuỗi tốt nhất:** chuỗi có điểm cao nhất đã gặp từ đầu lần chạy.
- **Đúng vị trí:** dấu `^` tại các vị trí khớp với mục tiêu, dấu `.` tại vị trí sai.
- **Fitness:** điểm của chuỗi tốt nhất. Mục tiêu dài 8 thì cần đạt 8/8.
- **TB quần thể:** điểm trung bình của các cá thể trong thế hệ đang ghi nhận.
- **Số lần đánh giá:** tổng số lần tính fitness từ đầu, gồm cả khởi tạo và cá thể con trùng lặp.

Nếu dừng giữa lúc tạo thế hệ, điểm trung bình tính trên phần quần thể đã tạo, gồm cả cá thể được giữ lại. Không nên cho rằng dòng cuối luôn có đủ N cá thể.

Với cấu hình nâng cấp mặc định và seed 42, kết quả kiểm tra là `Hello World`, fitness 11/11, thế hệ 103, tổng 10.189 lần đánh giá. Cấu hình `legacy` vẫn cho `Opti2026`, 12 thế hệ, 1.270 đánh giá. Đổi cấu hình hoặc seed có thể cho số khác.

Số lần đánh giá không bằng số thế hệ. Với N = 100 và giữ lại 2 cá thể, một thế hệ mới đầy đủ thường chỉ chấm 98 cá thể mới; thế hệ cuối có thể dừng sớm khi tìm thấy.

## 7. Đánh giá GA và lấy số liệu báo cáo

Thử nhanh GA 3 lần trước khi thuyết trình:

```powershell
.\.venv\Scripts\python.exe -m optipass.experiments --repeats 3
```

Chạy 30 lần cho phần báo cáo:

```powershell
.\.venv\Scripts\python.exe -m optipass.experiments --repeats 30
```

Tùy chọn mở rộng: so sánh thêm các phương pháp khác trên chuỗi ngắn:

```powershell
.\.venv\Scripts\python.exe -m optipass.experiments --target 789 --charset digits --budget 2000 --algorithms ga random hill bruteforce
```

Khảo sát tham số GA:

```powershell
.\.venv\Scripts\python.exe -m optipass.experiments --sweep --repeats 30
```

Đọc **tỷ lệ thành công trước**, rồi đọc chi phí đánh giá. Chi phí trung bình tính cả những lần thất bại; nó không phải số lần đánh giá trung bình cần thiết để chắc chắn tìm được mục tiêu. Trung vị khi thành công chỉ xét những lần đã tìm được; để trống khi không có lần nào thành công.

Vét cạn có thể cần rất nhiều lần thử nên dùng ví dụ ngắn. Leo đồi có thể nhanh hơn GA ở mô hình này vì nó thay một vị trí và giữ thay đổi nếu điểm không giảm; fitness cũng cộng độc lập theo từng vị trí. Kết luận nên dựa vào dữ liệu, không mặc định GA luôn thắng.

## 8. Kịch bản trình bày khoảng 3–5 phút

1. **Giới thiệu:** “Em mô hình hóa việc tìm chuỗi thành bài toán tối đa hóa số ký tự đúng vị trí. Em dùng GA để cải thiện một quần thể chuỗi qua các thế hệ.”
2. **Giải thích fitness:** dùng ví dụ `Opti2000` so với `Opti2026`, đúng 6/8.
3. **Nêu các bước GA:** khởi tạo, giữ cá thể tốt, chọn cha mẹ, lai ghép, đột biến, đánh giá và lặp.
4. **Mở cửa sổ, nhập mật khẩu và bấm Chạy GA:** chỉ vào chuỗi đoán tốt nhất, dấu `^`, fitness, biểu đồ hội tụ và số lần đánh giá. Mỗi thế hệ cập nhật ngay khi GA tính xong; nhịp hiển thị giúp quan sát dễ hơn.
5. **Chạy lại menu, chọn 4:** giải thích GA có thể chưa tìm thấy khi giới hạn tài nguyên thấp.
6. **Mở kết quả GA:** dùng CSV lịch sử để giải thích fitness tăng qua thế hệ; dùng thực nghiệm nhiều seed và khảo sát tham số để đánh giá độ ổn định của GA.
7. **Kết thúc:** nêu vai trò chọn lọc, lai ghép, đột biến và điều kiện dừng; giải thích mục tiêu được dùng để chấm fitness trong mô phỏng.

## 9. Các câu thầy có thể hỏi

**Dùng thuật toán gì?**

GA với roulette, lai một điểm, đột biến từng ký tự và elitism ở bản nâng cấp. Bản slide 12 không lai, E=0; `legacy` dùng tournament/lai đều. Ngẫu nhiên, leo đồi và vét cạn là đối chứng.

**Tối ưu cái gì?**

Tối đa hóa số ký tự đúng vị trí. Số lần đánh giá là thước đo chi phí để so sánh các lần chạy và phương pháp, không phải chính hàm fitness.

**Tối ưu tham số gì?**

Khảo sát N = 50, 100, 200 và tỷ lệ đột biến 0,01; 0,05; 0,1. Chọn cấu hình theo kết quả khảo sát trên mục tiêu và ngân sách đã nêu; không coi đó là cấu hình tốt nhất cho mọi bài toán.

**Vì sao cần đột biến?**

Lai ghép chỉ kết hợp ký tự từ cha mẹ; đột biến có thể tạo ký tự đang thiếu ở vị trí cần tìm.

**Vì sao GA chưa chắc nhanh hơn leo đồi?**

Fitness của bài này tách rời theo vị trí, phù hợp với cách leo đồi đổi một ký tự rồi giữ nếu điểm không giảm. GA vẫn hữu ích để học cách tìm kiếm bằng quần thể và khảo sát tác động của các toán tử.

**Seed là gì?**

Giá trị khởi tạo bộ sinh số ngẫu nhiên. Cùng seed, thuật toán, cấu hình và môi trường sẽ giúp tái lập quá trình tìm kiếm. Cùng seed giữa các thuật toán không có nghĩa chúng thử cùng một dãy chuỗi.

**Biết trước mật khẩu thì còn ý nghĩa gì?**

Mục đích là có hàm mục tiêu kiểm tra được để học và đánh giá thuật toán tối ưu. Kết quả này không chứng minh khả năng dò mật khẩu ngoài thực tế.

**Bản nâng cấp thêm gì?**

So với bài mật khẩu trang 12, bản nâng cấp thêm lai một điểm và giữ E=2 cá thể tốt, kèm quần thể, pᵢ/n·pᵢ, ví dụ sinh con thật, xem lại từng thế hệ, biểu đồ và xuất JSON. Bản ghi chi tiết không thay đổi RNG hay kết quả tìm kiếm. n·pᵢ là kỳ vọng của n lượt chọn, không phải số con chắc chắn; tốt nhất đã gặp có thể vắng khỏi quần thể hiện tại khi E=0.

Nguồn đối chiếu: [slide Buổi 8](<NM Tối ưu hoá (LT) - HK261 - Buổi 8.pdf>), trang 10–12, 17–19, 22–24 và 31.
