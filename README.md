# OptiPass GA: đoán mật khẩu bằng giải thuật di truyền

Đồ án Nhập môn Tối ưu hoá, đề 5 (Đoán mật khẩu). Đây là mô phỏng: chương trình biết trước mật khẩu để chấm điểm từng chuỗi đoán, không dò mật khẩu thật.

Đồ án có 2 file code:

| File | Làm gì |
| --- | --- |
| [genetic_algorithm.py](genetic_algorithm.py) | Thuật toán: hàm fitness, giải thuật di truyền (GA) và 3 thuật toán đối chứng. Chạy trực tiếp để xem GA tìm mật khẩu qua từng thế hệ. |
| [experiments.py](experiments.py) | Chạy mỗi thuật toán 30 lần, so sánh các thuật toán, khảo sát tham số GA, in bảng thống kê và lưu CSV, biểu đồ PNG. |

Tài liệu này trả lời lần lượt 5 câu: dùng thuật toán gì, tối ưu được cái gì, tối ưu thuật toán gì, input/output của từng đoạn code, cách chạy từng file.

## 1. Dùng thuật toán gì?

**Giải thuật di truyền (GA)**, cài trong hàm `_genetic` ([genetic_algorithm.py](genetic_algorithm.py), dòng 220–274). Mỗi cá thể là một chuỗi có cùng độ dài L với mật khẩu. Số bước dưới đây trùng với chú thích "Bước 1…6" trong code.

| Bước | Cách làm | Mặc định | Dòng code |
| --- | --- | --- | --- |
| 1. Khởi tạo | Sinh N chuỗi ngẫu nhiên cùng độ dài với mật khẩu (thế hệ 0) | N = 100 | 225–234 |
| 2. Đánh giá | Tính fitness của từng chuỗi bằng hàm `fitness` (dòng 107–109) | | 233–234, 267–268 |
| 3. Chọn lọc tournament | Bốc ngẫu nhiên k chuỗi, chuỗi có fitness cao nhất làm cha hoặc mẹ | k = 3 | 211–216, 255–258 |
| 4. Lai ghép đều | Với xác suất lai ghép, ở mỗi vị trí lấy ký tự của cha hoặc mẹ (50/50) | 0,85 | 259–262 |
| 5. Đột biến | Mỗi ký tự của con có xác suất μ bị thay bằng một ký tự ngẫu nhiên | μ = 0,04 | 263–266 |
| 6. Giữ cá thể tốt (elitism) | Chép nguyên E chuỗi tốt nhất sang thế hệ sau, không chấm điểm lại | E = 2 | 249–252 |

Ở mỗi thế hệ mới, chương trình làm bước 6 trước, rồi lặp bước 3 → 4 → 5 → 2 cho đến khi đủ N cá thể.

GA dừng khi gặp một trong ba điều kiện:

- tìm thấy mật khẩu (F = L);
- hết ngân sách số lần đánh giá fitness (dòng 172–182);
- đạt số thế hệ tối đa, mặc định 500 (dòng 241–246).

**Ba thuật toán đối chứng** (hàm `_baseline`, dòng 278–308) dùng để so sánh với GA. Mọi thuật toán được cấp cùng ngân sách số lần đánh giá fitness.

| Thuật toán | Cách làm |
| --- | --- |
| Tìm kiếm ngẫu nhiên | Mỗi lần sinh một chuỗi ngẫu nhiên mới |
| Leo đồi | Đổi ngẫu nhiên 1 ký tự, giữ thay đổi nếu fitness không giảm |
| Vét cạn | Duyệt lần lượt mọi chuỗi theo thứ tự tập ký tự (000, 001, 002, …) |

So với slide Buổi 8, slide chọn lọc bằng bánh xe roulette và lai một điểm. Code dùng tournament và lai đều; lý do ở mục 3.3.

## 2. Tối ưu được cái gì?

Bài toán tối ưu:

- **Biến quyết định:** chuỗi $s = (s_1, \dots, s_L)$, mỗi ký tự thuộc tập ký tự $A$.
- **Hàm mục tiêu (tối đa hoá):** $F(s) = \sum_{j=1}^{L} \mathbf{1}(s_j = t_j)$, tức số vị trí mà $s$ trùng mật khẩu $t$. Cài đặt: hàm `fitness`, dòng 107–109. Ví dụ với $t$ = `Opti2026` thì $F$(`Opti2000`) = 6.
- **Nghiệm tối ưu:** $F(s) = L$, khi đó $s = t$. Tương đương tối thiểu hoá khoảng cách Hamming $d(s) = L - F(s)$.
- **Không gian tìm kiếm:** $|A|^L$ chuỗi. Mặc định $|A| = 62$ (chữ hoa, chữ thường, chữ số) và $L = 8$, nên có $62^8 \approx 2{,}2 \times 10^{14}$ chuỗi.
- **Thước đo chi phí:** số lần đánh giá fitness, không phụ thuộc tốc độ máy.

**Kết quả:** GA tìm ra `Opti2026` sau 1.270 lần đánh giá (12 thế hệ, seed 42). Chạy 30 lần (seed 42–71), GA thành công cả 30 lần, trung bình 2.595 lần đánh giá.

| Phương pháp | Số lần đánh giá để tìm ra `Opti2026` |
| --- | --- |
| Vét cạn | Trung bình $(\lvert A \rvert^L + 1)/2 \approx 1{,}1 \times 10^{14}$ (theo công thức) |
| Tìm kiếm ngẫu nhiên | Trung bình $\lvert A \rvert^L \approx 2{,}2 \times 10^{14}$; thực nghiệm: 0/30 lần tìm ra trong 20.000 lần đánh giá |
| **GA** | **Trung bình 2.595, thành công 30/30** |
| Leo đồi | Trung bình 1.446, thành công 30/30 |

Trên không gian nhỏ (mật khẩu `789`, tập chữ số, ngân sách 2.000 lần), vét cạn chạy được đến đích:

| Thuật toán | Thành công | Đánh giá TB |
| --- | --- | --- |
| GA | 30/30 | 176,6 |
| Tìm kiếm ngẫu nhiên | 25/30 | 890,7 |
| Leo đồi | 30/30 | 45,9 |
| Vét cạn | 30/30 | 790 |

## 3. Tối ưu thuật toán gì?

### 3.1. GA là thuật toán tối ưu dùng để giải bài toán

GA là phương pháp tối ưu không cần đạo hàm. Biến quyết định là chuỗi ký tự (không gian rời rạc) và $F$ không có đạo hàm, nên gradient descent hay nhân tử Lagrange (Lab 1, 2) không áp dụng được. GA chỉ cần so sánh giá trị $F$ của các chuỗi.

### 3.2. Tối ưu tham số của GA bằng thực nghiệm

Thử 9 tổ hợp kích thước quần thể N và tỷ lệ đột biến μ. Mật khẩu `Opti2026`, 62 ký tự, ngân sách 20.000 lần, mỗi cấu hình chạy 30 lần (seed 42–71). Tái lập bằng lệnh `experiments.py --sweep` (mục 5.2).

| Thuật toán | N | μ | Thành công | Đánh giá TB* | Trung vị khi đạt |
| --- | --- | --- | --- | --- | --- |
| GA | 50 | 0,01 | 25/30 | 13.534,7 | 13.289,0 |
| GA | 50 | 0,05 | 30/30 | 2.756,7 | 2.628,5 |
| GA | 50 | 0,1 | 30/30 | **2.133,7** | 1.783,5 |
| GA | 100 | 0,01 | 29/30 | 7.846,4 | 7.629,0 |
| GA | 100 | 0,05 | 30/30 | 2.429,6 | 2.138,0 |
| GA | 100 | 0,1 | 30/30 | 2.184,0 | 1.846,5 |
| GA | 200 | 0,01 | 30/30 | 4.372,5 | 1.932,5 |
| GA | 200 | 0,05 | 30/30 | 2.316,4 | 1.906,5 |
| GA | 200 | 0,1 | 30/30 | 2.598,3 | 2.286,5 |
| Leo đồi | — | — | 30/30 | 1.445,5 | 1.402,0 |
| Tìm kiếm ngẫu nhiên | — | — | 0/30 | 20.000,0 | — |

\* Trung bình trên mọi lần chạy, kể cả lần hết ngân sách; không phải chi phí trung bình để tìm ra.

Kết luận:

- **Tỷ lệ đột biến ảnh hưởng mạnh nhất.** μ = 0,01 chậm (trung bình 4.373–13.535 lần) và có lần thất bại (N = 50 chỉ thành công 25/30). μ = 0,05–0,1 luôn thành công với khoảng 2.100–2.800 lần.
- **Quần thể lớn bù được phần nào khi μ nhỏ:** N = 200, μ = 0,01 vẫn thành công 30/30.
- **Cấu hình tốt nhất trong khảo sát:** N = 50, μ = 0,1 (trung bình 2.134 lần).
- **GA vượt xa tìm kiếm ngẫu nhiên và vét cạn**, nhưng leo đồi còn tốn ít lần đánh giá hơn GA (1.446 lần) vì fitness tách rời theo từng vị trí. Đồ án không khẳng định GA luôn tốt nhất; GA được dùng để minh hoạ một phương pháp tối ưu không cần đạo hàm trên bài toán rời rạc.

### 3.3. Vì sao chọn tournament thay cho roulette của slide

Cùng mật khẩu `Opti2026`, N = 100, μ = 0,04, 30 lần chạy:

| Chọn lọc | Lai ghép | Thành công | Đánh giá TB |
| --- | --- | --- | --- |
| **Tournament k = 3 (code)** | Đều | 30/30 | **2.595** |
| Roulette (slide) | Đều | 30/30 | 5.382 |
| Roulette (slide) | Một điểm | 30/30 | 5.425 |
| Roulette (slide) | Không lai (slide 12) | 24/30 | 13.715 |

Roulette chọn theo tỷ lệ $f_i / \sum f_i$. Ở bài này fitness chỉ từ 0 đến 8, lúc đầu đa số cá thể có F = 0–1, nên xác suất được chọn của các cá thể gần bằng nhau: áp lực chọn lọc yếu, tốn khoảng gấp đôi số lần đánh giá. Tournament chỉ so sánh lớn hơn hay nhỏ hơn nên cá thể tốt luôn có lợi thế rõ ràng.

Dòng đầu là đúng code của đồ án. Các dòng roulette được đo bằng một script thử nghiệm riêng, không nằm trong đồ án.

## 4. Input và output của từng đoạn code

### 4.1. genetic_algorithm.py (chỉ dùng thư viện chuẩn của Python)

| Đoạn code (dòng) | Input | Output |
| --- | --- | --- |
| `SearchConfig` (58–103) | Mật khẩu, tập ký tự, seed, ngân sách, N, số thế hệ tối đa, μ, tỷ lệ lai ghép, k, E | Một gói cấu hình |
| `check()` (81–103) | Cấu hình | Không trả gì nếu hợp lệ; báo `ValueError` khi mật khẩu rỗng, có ký tự ngoài tập ký tự, ngân sách ≤ 0, N < 2 hoặc tỷ lệ ngoài [0, 1] |
| `fitness(candidate, target)` (107–109) | Hai chuỗi cùng độ dài | Số vị trí trùng; ví dụ `fitness("Opti2000", "Opti2026")` = 6 |
| `_Run` (155–200) | Cấu hình | Trạng thái một lần chạy: `evaluate()` chấm điểm và đếm số lần đánh giá, `stopped()` kiểm tra điều kiện dừng, `random_candidate()` sinh chuỗi ngẫu nhiên |
| `_tournament` (212–216) | Quần thể, k, bộ sinh số ngẫu nhiên | Chuỗi của cá thể thắng vòng chọn lọc |
| `_genetic` (220–274) | Trạng thái lần chạy | Danh sách `Snapshot` từng thế hệ: số thế hệ, số lần đánh giá, chuỗi tốt nhất, fitness tốt nhất và trung bình |
| `_baseline` (278–308) | Trạng thái lần chạy, tên thuật toán | Không trả về; cập nhật chuỗi tốt nhất và bộ đếm trong trạng thái lần chạy |
| `run_search(config, algorithm)` (312–332) | Cấu hình và tên thuật toán: `"ga"`, `"random"`, `"hill"`, `"bruteforce"` | `SearchResult`: chuỗi tốt nhất, fitness, số lần đánh giá, số thế hệ, lý do dừng, lịch sử từng thế hệ |
| `main()` (336–392) | Tham số dòng lệnh (mục 5.1) | Bảng từng thế hệ và kết quả cuối in ra màn hình |

### 4.2. experiments.py

| Đoạn code (dòng) | Input | Output |
| --- | --- | --- |
| `run_experiments(config, repeats, algorithms)` (38–77) | Cấu hình, số lần lặp, danh sách thuật toán | Danh sách kết quả, mỗi lần chạy một dòng (seed 42, 43, 44, …) |
| `summarize(rows)` (81–114) | Danh sách kết quả | Thống kê theo thuật toán, N và μ: số lần chạy, số lần thành công, tỷ lệ thành công, số đánh giá trung bình, trung vị khi thành công |
| `print_table(summaries)` (118–134) | Bảng thống kê | Bảng in ra màn hình |
| `write_csv(path, rows)` (138–146) | Đường dẫn và danh sách dữ liệu | File CSV (mở được bằng Excel) |
| `save_chart(summaries, path)` (150–180) | Bảng thống kê và đường dẫn | Ảnh `comparison.png`: tỷ lệ thành công và số đánh giá trung bình |
| `main()` (184–266) | Tham số dòng lệnh (mục 5.2) | Bảng thống kê trên màn hình; `runs.csv`, `summary.csv`, `comparison.png` trong thư mục kết quả |

## 5. Cách chạy từng file

Mở PowerShell (hoặc terminal trong VS Code) tại thư mục đồ án. Lần đầu trên máy mới, cần Python 3.11 trở lên, rồi cài môi trường:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`genetic_algorithm.py` chỉ dùng thư viện chuẩn; thư viện matplotlib trong `requirements.txt` dùng để `experiments.py` vẽ biểu đồ.

### 5.1. genetic_algorithm.py: chạy GA một lần

```powershell
.\.venv\Scripts\python.exe genetic_algorithm.py
```

Kết quả in ra (thế hệ 0 là quần thể khởi tạo):

```text
Mật khẩu mục tiêu: Opti2026 (L = 8, tập 62 ký tự, không gian 62^8 ≈ 2.2e+14 chuỗi)
Tham số: N = 100, lai ghép 0.85, đột biến μ = 0.04, tối đa 500 thế hệ, tournament k = 3, elitism 2, seed 42

Thế hệ  Chuỗi tốt nhất  Fitness  TB quần thể  Số lần đánh giá
     0  2Ztd26fE            2/8         0.17              100
     1  2Ztd26fE            2/8         0.39              198
   ...
    11  Optr2026            7/8         5.70            1,178
    12  Opti2026            8/8         6.01            1,270

Kết quả: Đã tìm thấy chuỗi mục tiêu · chuỗi tốt nhất Opti2026 · fitness 8/8 · 12 thế hệ · 1,270 lần đánh giá
```

| Tham số | Ý nghĩa | Mặc định |
| --- | --- | --- |
| `--target` | Mật khẩu mục tiêu (dữ liệu giả lập) | `Opti2026` |
| `--charset` | Tập ký tự: `digits` (10), `lowercase` (26), `alnum` (62), `ascii` (95, có dấu cách) | `alnum` |
| `--population` | Kích thước quần thể N | 100 |
| `--crossover` | Xác suất lai ghép | 0.85 |
| `--mutation` | Xác suất đột biến μ cho mỗi ký tự | 0.04 |
| `--generations` | Số thế hệ tối đa | 500 |

Các tham số cố định: tournament k = 3, elitism 2, seed 42. Ngân sách được đặt bằng N × (số thế hệ + 1), nên GA chỉ dừng khi tìm thấy hoặc hết số thế hệ.

Thử ví dụ "Hello World" của slide 12 (cần tập `ascii` vì có dấu cách); GA tìm thấy ở thế hệ 79. Thêm `--crossover 0` để chạy không lai ghép như slide 12; khi đó GA cần 119 thế hệ.

```powershell
.\.venv\Scripts\python.exe genetic_algorithm.py --target "Hello World" --charset ascii
.\.venv\Scripts\python.exe genetic_algorithm.py --target "Hello World" --charset ascii --crossover 0
```

### 5.2. experiments.py: so sánh thuật toán và khảo sát tham số

```powershell
# So sánh GA, tìm kiếm ngẫu nhiên, leo đồi (mỗi thuật toán 30 lần) - mục 2
.\.venv\Scripts\python.exe experiments.py --output outputs\compare
# Khảo sát 9 tổ hợp N × μ của GA - bảng mục 3.2
.\.venv\Scripts\python.exe experiments.py --sweep --output outputs\sweep
# Không gian nhỏ, có vét cạn - bảng cuối mục 2
.\.venv\Scripts\python.exe experiments.py --target 789 --charset digits --budget 2000 --algorithms ga random hill bruteforce --output outputs\small
```

Kết quả in ra của lệnh đầu:

```text
Đang chạy ga, random, hill (N = 100, μ = 0.04) × 30 lần

Thuật toán               N      μ  Thành công  Đánh giá TB  Trung vị khi đạt
Giải thuật di truyền   100   0.04       30/30      2,595.4           2,158.5
Tìm kiếm ngẫu nhiên      —      —        0/30     20,000.0                 —
Leo đồi                  —      —       30/30      1,445.5           1,402.0

Đã lưu 90 lần chạy vào D:\OptiPass-GA\outputs\compare (runs.csv, summary.csv, comparison.png)
```

Thư mục kết quả có 3 file: `runs.csv` (mỗi lần chạy một dòng), `summary.csv` (bảng thống kê, mở bằng Excel) và `comparison.png` (biểu đồ tỷ lệ thành công và số lần đánh giá trung bình).

| Tham số | Ý nghĩa | Mặc định |
| --- | --- | --- |
| `--target` | Mật khẩu mục tiêu | `Opti2026` |
| `--charset` | Tập ký tự: `digits`, `lowercase`, `alnum`, `ascii` | `alnum` |
| `--repeats` | Số lần chạy mỗi cấu hình (seed 42, 43, …) | 30 |
| `--budget` | Ngân sách số lần đánh giá fitness, dùng chung cho mọi thuật toán | 20000 |
| `--population` | Kích thước quần thể N | 100 |
| `--mutation` | Tỷ lệ đột biến μ | 0.04 |
| `--algorithms` | Thuật toán cần chạy: `ga random hill bruteforce` | `ga random hill` |
| `--sweep` | Khảo sát GA với N = 50/100/200 và μ = 0.01/0.05/0.1 | tắt |
| `--output` | Thư mục lưu kết quả | `outputs\experiment_<thời gian>` |

Vì dùng seed cố định, chạy lại các lệnh trên luôn ra đúng các số trong tài liệu này.

## Giới hạn của mô hình

- Chương trình biết trước mật khẩu và báo số ký tự đúng vị trí. Hệ thống thật chỉ báo đúng hoặc sai cả chuỗi, nên hàm fitness này không áp dụng được để dò mật khẩu thật.
- GA không bảo đảm tìm được mật khẩu trong một ngân sách hữu hạn. Vì fitness tách rời theo từng vị trí, leo đồi có thể hiệu quả hơn GA.
