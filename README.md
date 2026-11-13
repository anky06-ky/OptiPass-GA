# OptiPass GA: đoán mật khẩu bằng giải thuật di truyền

Đồ án Nhập môn Tối ưu hoá, đề 5 (Đoán mật khẩu). Đây là mô phỏng: chương trình biết trước mật khẩu để chấm điểm từng chuỗi đoán, không dò mật khẩu thật.

## Chạy nhanh, không cần gõ lệnh

1. Mở thư mục dự án bằng File Explorer và nhấp đúp **[CHAY-GA.cmd](CHAY-GA.cmd)**.
2. Nhập mật khẩu muốn mô phỏng, rồi nhấn **Enter**.
3. Ở bước chọn tập ký tự, nhấn **Enter lần nữa** để chương trình tự chọn tập chứa đủ ký tự của mật khẩu. Không nhập lại mật khẩu ở bước này.

Chương trình chạy GA, hiển thị kết quả và tự lưu vào `outputs`. Cửa sổ giữ mở để đọc kết quả; nhấn phím bất kỳ để đóng. Nếu muốn có nút bấm và biểu đồ, dùng giao diện ở mục bên dưới.

## Chạy riêng từng file Python trong VS Code

Mở file muốn chạy, bấm nút **▶ Run Python File** ở góc trên bên phải. Chọn môi trường `.venv` của dự án nếu VS Code hỏi Python interpreter.

- **[genetic_algorithm.py](optipass/genetic_algorithm.py):** hỏi mật khẩu trong terminal; nhập mật khẩu rồi nhấn Enter, nhấn Enter lần nữa để tự chọn tập ký tự và chạy GA.
- **[gui.py](optipass/gui.py):** mở cửa sổ có nút **Chạy GA**, biểu đồ và lịch sử thế hệ.
- **[experiments.py](optipass/experiments.py):** chạy GA 30 lần với các seed khác nhau, in bảng thống kê và lưu CSV/ảnh biểu đồ trong `outputs`. File này chạy thực nghiệm tự động, không hỏi nhập mật khẩu.
- **[OptiPass-GA.py](OptiPass-GA.py):** mở cùng giao diện như `gui.py`.

File `__init__.py` dùng để khai báo gói Python; các file trong `tests/` dùng để kiểm thử.

Nếu muốn gõ lệnh, các file chính cũng chạy trực tiếp được từ thư mục dự án:

```powershell
python optipass/genetic_algorithm.py
python optipass/gui.py
python optipass/experiments.py
```

Chạy từng lệnh riêng theo chức năng cần dùng. Với `experiments.py`, có thể thêm `--repeats 3` để thử nhanh. Các lệnh `python -m optipass.<tên module>` bên dưới vẫn hoạt động.

**Trọng tâm đồ án:** dùng Genetic Algorithm để đoán mật khẩu. Demo chính cần thể hiện mật khẩu mục tiêu, quần thể các chuỗi đoán, fitness, chọn lọc, lai ghép, đột biến và quá trình tiến hóa đến khi tìm thấy hoặc chạm giới hạn. Phần thực nghiệm mặc định chỉ chạy GA; các thuật toán khác là đối chứng tùy chọn.

**Cập nhật 10/11/2026 theo Buổi 8:** mặc định dùng `Hello World`, chọn lọc roulette và lai một điểm. Có chế độ **Theo slide 12** bỏ lai ghép và **Nâng cấp nhẹ** thêm lai một điểm, elitism. Xem [báo cáo Word hoàn chỉnh](docs/261_71ITAI51403_01_DOANMH_De_5_TranAnKy_Nguyen_Hoang_Hai.docx).

## Luồng trình bày chính

1. Nhập mật khẩu mục tiêu và chọn tập ký tự tìm kiếm.
2. GA tạo các chuỗi đoán ngẫu nhiên, chấm số ký tự đúng vị trí.
3. Chọn cha mẹ, lai ghép, đột biến và giữ cá thể tốt để tạo thế hệ tiếp theo.
4. Quan sát chuỗi tốt nhất và fitness theo thế hệ.
5. Kết luận tìm thấy mật khẩu hay đã đạt giới hạn; lưu lịch sử làm bằng chứng.

Chạy nhiều seed và khảo sát tham số là phần đánh giá GA sau demo. Chỉ chạy so sánh phương pháp nếu cần bổ sung phần thảo luận. Hiện chưa có file `OptiPass-GA.ipynb`; dùng các lệnh Python bên dưới.

## Chạy cửa sổ demo

Mở [OptiPass-GA.py](OptiPass-GA.py) bằng Python, hoặc chạy từ terminal tại thư mục đồ án:

```powershell
.\.venv\Scripts\pythonw.exe -m optipass.gui
```

Trong cửa sổ, nhập mật khẩu mục tiêu, để **Tập ký tự = Tự động** rồi bấm **Chạy GA**. Chương trình nhận diện chữ tiếng Việt có dấu cả hoa và thường, gồm dạng Unicode tổ hợp; ví dụ `TRẦN AN KỲ`, `ĐỖ THỊ ÁNH`. Dòng bên dưới cập nhật ngay tập ký tự đang dùng. Có thể chọn tập thủ công khi cần thực nghiệm; chương trình phân biệt chữ hoa/thường và giữ nguyên dấu cách trong mật khẩu.

Theo dõi chuỗi đoán, fitness, biểu đồ hội tụ và lịch sử từng thế hệ ngay trong cửa sổ. Dùng **Dừng** để kết thúc lần chạy hiện tại, **Chạy GA** để bắt đầu lần mới. Khi GA kết thúc, **Lưu kết quả** sẽ xuất `report.txt`, `history.csv`, `result.json` vào thư mục riêng `outputs/gui_<thời gian>`.

Nhịp mặc định 200 ms/thế hệ giúp quan sát; có thể chọn 500 ms hoặc “Không chờ”. Nhịp hiển thị không làm đổi các toán tử hay kết quả GA. GUI dùng Tkinter có sẵn trong bản Python Windows đang kiểm tra, không cần thêm thư viện giao diện.

Chọn **Theo slide 12** để dùng `Hello World`, roulette, không lai và E=0; **Nâng cấp nhẹ** thêm lai một điểm với xác suất 0,85, giữ E=2 cá thể tốt. Cả hai dùng ASCII, N=100, μ=0,04, seed=42. N, μ và seed là tham số của bản cài đặt, slide 12 không ấn định chúng.

Tab **Quần thể & toán tử GA** cho xem nhiễm sắc thể, fitness, pᵢ, n·pᵢ và một cá thể con thực tế: cha/mẹ, điểm cắt, chuỗi trước/sau đột biến. Chọn số thế hệ hoặc một dòng lịch sử để xem lại; bỏ **Theo dõi thế hệ mới** để giữ màn hình ở thế hệ đang phân tích. Bảng hiển thị quần thể cha mẹ ở thế hệ trước, đúng với ví dụ sinh con bên cạnh.

## Tùy chọn: chạy bằng terminal

Nhập mật khẩu rồi quan sát GA đoán qua từng thế hệ trong terminal:

```powershell
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --interactive
```

Nhập mật khẩu rồi nhấn **Enter** ở bước chọn tập ký tự để chương trình tự chọn tập phù hợp. Có thể nhập số **1–5** theo hướng dẫn nếu muốn tự chọn; tên cũ như `alnum`, `ascii`, `vietnamese` vẫn dùng được. `alnum` không chứa dấu cách; tên có dấu cách cần `ascii`, tên có dấu tiếng Việt cần `vietnamese`. Mỗi thế hệ được in ngay khi GA tính xong và kết quả tự lưu trong `outputs`. Mật khẩu nhập vào dùng làm đáp án cho hàm fitness; chuỗi đoán vẫn do khởi tạo, chọn lọc, lai ghép và đột biến tạo ra.

Nếu muốn chọn ví dụ có sẵn:

```powershell
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --demo
```

Chọn 1 để chạy `Opti2026`, 2 để chạy `789`, 3 để chạy `Hello World`, hoặc 4 để minh họa giới hạn 3 thế hệ. Mỗi lần demo tự lưu `report.txt`, `history.csv`, `result.json` vào thư mục riêng trong `outputs`. Nhập `q` để thoát menu.

## Bố cục thư mục

- `optipass/`: mã nguồn Python; chạy các module bằng `python -m optipass.<tên module>` từ thư mục gốc.
- `docs/`: báo cáo Word hoàn chỉnh ([261_71ITAI51403_01_DOANMH_De_5_TranAnKy_Nguyen_Hoang_Hai.docx](docs/261_71ITAI51403_01_DOANMH_De_5_TranAnKy_Nguyen_Hoang_Hai.docx)).
- `tests/`: kiểm tra tự động; chạy `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`.
- `notes/`: nhật ký thực nghiệm.
- `outputs/`: kết quả chạy, CSV và biểu đồ; được Git bỏ qua.

Ba module chính trong `optipass/`:

- [gui.py](optipass/gui.py): cửa sổ nhập mật khẩu, điều khiển GA, biểu đồ fitness và lịch sử; dùng lại `run_search`.
- [genetic_algorithm.py](optipass/genetic_algorithm.py): hàm fitness, GA và 3 thuật toán đối chứng; chạy bằng `python -m optipass.genetic_algorithm` để xem từng thế hệ.
- [experiments.py](optipass/experiments.py): mặc định chạy GA 30 lần, khảo sát tham số, lưu CSV/PNG; bật đối chứng bằng `--algorithms`.

Launcher `OptiPass-GA.py`, `CHAY-GA.cmd`, `README.md` và `requirements.txt` nằm ở thư mục gốc.

Tài liệu này trả lời lần lượt 5 câu: dùng thuật toán gì, tối ưu được cái gì, tối ưu thuật toán gì, input/output của từng đoạn code, cách chạy từng file.

## 1. Dùng thuật toán gì?

**Giải thuật di truyền (GA)**, cài trong hàm `_genetic` của [genetic_algorithm.py](optipass/genetic_algorithm.py). Mỗi cá thể là một chuỗi có cùng độ dài L với mật khẩu. Đối chiếu trang 10–12 (quy trình/mật khẩu), 17/22 (roulette), 18/23 (lai một điểm) của slide Buổi 8.

| Bước | Cách làm | Mặc định | Hàm liên quan |
| --- | --- | --- | --- |
| 1. Khởi tạo | Sinh N chuỗi ngẫu nhiên cùng độ dài với mật khẩu (thế hệ 0) | N = 100 | `_genetic`, `_Run.random_candidate` |
| 2. Đánh giá | Tính fitness của từng chuỗi bằng hàm `fitness` | | `fitness`, `_Run.evaluate` |
| 3. Chọn lọc roulette | Chọn theo pᵢ=fᵢ/Σf; nếu Σf=0 thì chọn đều | roulette | `_roulette` |
| 4. Lai một điểm | Cắt bên trong chuỗi, ghép đầu cha với đuôi mẹ; chế độ slide bỏ bước này | 0,85; slide: 0 | `_one_point`, `_genetic` |
| 5. Đột biến | Mỗi ký tự của con có xác suất μ bị thay bằng một ký tự ngẫu nhiên | μ = 0,04 | `_genetic` |
| 6. Giữ cá thể tốt (elitism) | Chép nguyên E chuỗi tốt nhất sang thế hệ sau, không chấm điểm lại | E = 2; slide: 0 | `_genetic` |

Ở mỗi thế hệ mới, chương trình làm bước 6 trước, rồi lặp bước 3 → 4 → 5 → 2 cho đến khi đủ N cá thể.

GA dừng khi gặp một trong ba điều kiện:

- tìm thấy mật khẩu (F = L);
- hết ngân sách số lần đánh giá fitness (`_Run.stopped`);
- đạt số thế hệ tối đa, mặc định 500 (`_genetic`).

<details>
<summary>Phần mở rộng: ba thuật toán đối chứng</summary>

**Ba thuật toán đối chứng** (hàm `_baseline`) dùng để so sánh với GA khi được chọn thêm bằng `--algorithms`. Mọi thuật toán được cấp cùng ngân sách số lần đánh giá fitness.

| Thuật toán | Cách làm |
| --- | --- |
| Tìm kiếm ngẫu nhiên | Mỗi lần sinh một chuỗi ngẫu nhiên mới |
| Leo đồi | Đổi ngẫu nhiên 1 ký tự, giữ thay đổi nếu fitness không giảm |
| Vét cạn | Duyệt lần lượt mọi chuỗi theo thứ tự tập ký tự (000, 001, 002, …) |

</details>

Slide 12 riêng cho bài mật khẩu ghi **không thực hiện trao đổi chéo**. Vì vậy `slide` đặt p_lai=0, E=0; `enhanced` thêm lai một điểm và elitism. Tournament/lai đều vẫn có trong preset `legacy` để tái lập kết quả cũ.

## 2. Tối ưu được cái gì?

Bài toán tối ưu:

- **Biến quyết định:** chuỗi $s = (s_1, \dots, s_L)$, mỗi ký tự thuộc tập ký tự $A$.
- **Hàm mục tiêu (tối đa hoá):** $F(s) = \sum_{j=1}^{L} \mathbf{1}(s_j = t_j)$, tức số vị trí mà $s$ trùng mật khẩu $t$. Cài đặt: hàm `fitness`. Ví dụ với $t$ = `Opti2026` thì $F$(`Opti2000`) = 6.
- **Nghiệm tối ưu:** $F(s) = L$, khi đó $s = t$. Tương đương tối thiểu hoá khoảng cách Hamming $d(s) = L - F(s)$.
- **Không gian tìm kiếm:** $|A|^L$ chuỗi. Mặc định `Hello World` dài 11, tập ASCII in được gồm 95 ký tự: $95^{11}$ khả năng. Ví dụ cũ `Opti2026` dùng 62 ký tự và dài 8.
- **Thước đo chi phí:** số lần đánh giá fitness, không phụ thuộc tốc độ máy.

**Kiểm tra cấu hình nâng cấp mới, seed 42:** tìm được `Hello World`, fitness 11/11, sau 103 thế hệ và 10.189 lần đánh giá. Đây là một lần chạy, chưa phải kết luận thống kê về hiệu quả nâng cấp.

**Các số liệu cũ bên dưới thuộc preset `legacy`** (tournament + lai đều, `Opti2026`), không phải mặc định mới. Preset này vẫn tái lập được 1.270 đánh giá, 12 thế hệ. Dữ liệu 30 seed cũ: 30/30 thành công, trung bình 2.595,4 đánh giá.

<details>
<summary>Kết quả đối chứng bổ sung</summary>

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

</details>

## 3. Tối ưu thuật toán gì?

### 3.1. GA là thuật toán tối ưu dùng để giải bài toán

GA là phương pháp tối ưu không cần đạo hàm. Biến quyết định là chuỗi ký tự (không gian rời rạc) và $F$ không có đạo hàm, nên gradient descent hay nhân tử Lagrange (Lab 1, 2) không áp dụng được. GA chỉ cần so sánh giá trị $F$ của các chuỗi.

### 3.2. Tối ưu tham số của GA bằng thực nghiệm

Số liệu lịch sử của preset `legacy`: N và μ được khảo sát trên `Opti2026`, tập 62 ký tự, ngân sách 20.000, 30 seed (42–71). Tái lập bằng `python -m optipass.experiments --preset legacy --sweep`; thêm `--algorithms ga random hill` nếu cần đối chứng. Dùng `--preset enhanced` để khảo sát bản nâng cấp và báo cáo dữ liệu mới riêng.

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

\* Trung bình trên mọi lần chạy, kể cả lần hết ngân sách; không phải chi phí trung bình để tìm ra.

Kết luận:

- **Tỷ lệ đột biến ảnh hưởng mạnh nhất.** μ = 0,01 chậm (trung bình 4.373–13.535 lần) và có lần thất bại (N = 50 chỉ thành công 25/30). μ = 0,05–0,1 luôn thành công với khoảng 2.100–2.800 lần.
- **Quần thể lớn bù được phần nào khi μ nhỏ:** N = 200, μ = 0,01 vẫn thành công 30/30.
- **Cấu hình tốt nhất trong khảo sát:** N = 50, μ = 0,1 (trung bình 2.134 lần).
- **Kết luận chính:** GA tìm được mật khẩu bằng cách cải thiện quần thể qua các thế hệ; chọn tham số ảnh hưởng đến chi phí và độ ổn định. Các kết quả đối chứng ở phần mở rộng không phải mục tiêu chính của đồ án.

### 3.3. Phần giống bài học và phần nâng cấp

- **Giống bài học:** gene/cá thể/quần thể, khởi tạo, fitness theo vị trí, roulette, đột biến và điều kiện dừng. `slide` dùng `Hello World`, không lai như trang 12; E=0 là lựa chọn tham chiếu của bản cài đặt.
- **Nâng cấp nhẹ:** `enhanced` thêm lai một điểm, E=2, biểu đồ hội tụ và dữ liệu từng thế hệ để thuyết trình. Đột biến vẫn chọn ngẫu nhiên từ tập ký tự, không lấy ký tự đích để sửa con.
- **Phép chọn:** pᵢ là xác suất của một lượt chọn; n·pᵢ là số lần xuất hiện kỳ vọng trong n lượt chọn, không bảo đảm đúng số lần đó. Nếu mọi fitness bằng 0 thì pᵢ=1/n.
- **Bản ghi thật:** cha mẹ, điểm cắt và đột biến lấy từ con đã được đánh giá; ghi chi tiết không tiêu thụ thêm số ngẫu nhiên. Mỗi lượt ghép tạo một con, lặp đến khi đủ N. “Tốt nhất đã gặp” là kỷ lục cả lần chạy, khác fitness trung bình hiện tại.
- **Đánh giá:** so sánh nhiều seed với cùng mục tiêu, tập ký tự, N, μ và ngân sách trước khi kết luận hiệu quả. Preset nâng cấp đồng thời đổi lai ghép và elitism nên không quy toàn bộ khác biệt cho một toán tử.

## 4. Input và output của từng đoạn code

### 4.1. genetic_algorithm.py (chỉ dùng thư viện chuẩn của Python)

| Đoạn code | Input | Output |
| --- | --- | --- |
| `SearchConfig` | Mật khẩu, tập ký tự, seed, ngân sách, N, số thế hệ tối đa, μ, tỷ lệ lai ghép, k, E | Một gói cấu hình |
| `check()` | Cấu hình | Không trả gì nếu hợp lệ; báo `ValueError` khi mật khẩu rỗng, có ký tự ngoài tập ký tự, ngân sách ≤ 0, N < 2, số thế hệ âm hoặc tỷ lệ ngoài [0, 1] |
| `fitness(candidate, target)` | Hai chuỗi cùng độ dài | Số vị trí trùng; ví dụ `fitness("Opti2000", "Opti2026")` = 6 |
| `_Run` | Cấu hình | Trạng thái một lần chạy: `evaluate()` chấm điểm và đếm số lần đánh giá, `stopped()` kiểm tra điều kiện dừng, `random_candidate()` sinh chuỗi ngẫu nhiên |
| `_tournament` | Quần thể, k, bộ sinh số ngẫu nhiên | Chuỗi của cá thể thắng vòng chọn lọc |
| `_genetic` | Trạng thái lần chạy | Danh sách `Snapshot` từng thế hệ: số thế hệ, số lần đánh giá, chuỗi tốt nhất, fitness tốt nhất và trung bình |
| `_baseline` | Trạng thái lần chạy, tên thuật toán | Không trả về; cập nhật chuỗi tốt nhất và bộ đếm trong trạng thái lần chạy |
| `run_search(config, algorithm)` | Cấu hình và tên thuật toán: `"ga"`, `"random"`, `"hill"`, `"bruteforce"` | `SearchResult`: chuỗi tốt nhất, fitness, số lần đánh giá, số thế hệ, lý do dừng, lịch sử từng thế hệ |
| `match_positions`, `format_result` | Chuỗi đoán/mục tiêu hoặc kết quả chạy | Dấu vị trí đúng/sai và phần tóm tắt tiếng Việt |
| `export_result` | Kết quả chạy và thư mục lưu | `report.txt`, `history.csv`, `result.json` |
| `select_demo`, `main` | Lựa chọn menu hoặc tham số dòng lệnh (mục 5.1) | Bảng từng thế hệ, tóm tắt và các file kết quả nếu bật lưu |

`input_password` đọc mật khẩu và tập ký tự trong chế độ `--interactive`. `run_search` nhận callback tùy chọn `on_generation` để cung cấp snapshot ngay sau mỗi thế hệ; các toán tử và cách sinh số ngẫu nhiên của GA giữ nguyên.

### 4.2. experiments.py

| Đoạn code | Input | Output |
| --- | --- | --- |
| `run_experiments(config, repeats, algorithms)` | Cấu hình, số lần lặp, danh sách thuật toán | Danh sách kết quả, mỗi lần chạy một dòng (seed 42, 43, 44, …) |
| `summarize(rows)` | Danh sách kết quả | Thống kê theo thuật toán, N và μ: số lần chạy, số lần thành công, tỷ lệ thành công, số đánh giá trung bình, trung vị khi thành công |
| `print_table(summaries)` | Bảng thống kê | Bảng in ra màn hình |
| `write_csv(path, rows)` | Đường dẫn và danh sách dữ liệu | File CSV (mở được bằng Excel) |
| `save_chart(summaries, path)` | Bảng thống kê và đường dẫn | Ảnh `comparison.png`: tỷ lệ thành công và số đánh giá trung bình |
| `main()` | Tham số dòng lệnh (mục 5.2) | Bảng thống kê trên màn hình; `runs.csv`, `summary.csv`, `comparison.png` trong thư mục kết quả |

## 5. Cách chạy từng file

Mở PowerShell (hoặc terminal trong VS Code) tại thư mục đồ án. Lần đầu trên máy mới, cần Python 3.11 trở lên (đã kiểm thử trên 3.14.8), rồi cài môi trường:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`genetic_algorithm.py` chỉ dùng thư viện chuẩn; thư viện matplotlib trong `requirements.txt` dùng để `experiments.py` vẽ biểu đồ.

### 5.1. genetic_algorithm.py: chạy GA một lần

```powershell
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm
```

Kết quả in ra (thế hệ 0 là quần thể khởi tạo):

```text
Mục tiêu        : Hello World
Chuỗi tốt nhất  : Hello World
Fitness         : 11/11
Số thế hệ       : 103
Số lần đánh giá : 10,189
Lý do dừng      : Đã tìm thấy chuỗi mục tiêu
```

Bản demo hiện tại còn hiển thị cột **Đúng vị trí** (`^` đúng, `.` sai), phần trăm vị trí đúng và phần tóm tắt từng chỉ số ở cuối. Đoạn trên rút gọn cách trình bày để tập trung vào số liệu.

| Tham số | Ý nghĩa | Mặc định |
| --- | --- | --- |
| `--target` | Mật khẩu mục tiêu (dữ liệu giả lập) | `Hello World` |
| `--charset` | Tập ký tự: `digits` (10), `lowercase` (26), `alnum` (62), `ascii` (95, có dấu cách), `vietnamese` (229, thêm chữ có dấu) | `ascii`; mật khẩu có dấu tự chuyển `vietnamese` |
| `--population` | Kích thước quần thể N | 100 |
| `--crossover` | Xác suất lai ghép | 0.85 |
| `--mutation` | Xác suất đột biến μ cho mỗi ký tự | 0.04 |
| `--generations` | Số thế hệ tối đa | 500 |
| `--seed` | Seed ngẫu nhiên để tái lập kết quả | 42 |
| `--demo` | Mở menu 4 ví dụ, tự lưu kết quả | tắt |
| `--interactive` | Nhập mật khẩu và tập ký tự, theo dõi GA từng thế hệ, tự lưu kết quả | tắt |
| `--output` | Thư mục lưu `report.txt`, `history.csv`, `result.json` | không lưu khi chạy thường |

Mật khẩu tiếng Việt có dấu: tập ký tự tăng từ 95 lên 229 nên mỗi lần đột biến khó trúng ký tự đúng hơn, cần nhiều thế hệ hơn. Với seed 42, `Trần An Kỳ` cần 590 thế hệ (57.845 lần đánh giá), nên tăng giới hạn thế hệ:

```powershell
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --target "Trần An Kỳ" --generations 1000
```

Chọn `--preset slide|enhanced|legacy`. Có thể chỉnh `--selection roulette|tournament`, `--crossover-method one_point|uniform`, `--elitism E`, `--crossover p`. Thêm `--details` để JSON lưu cả quần thể và ví dụ sinh con. Seed mặc định 42. Ngân sách được đặt bằng N × (số thế hệ + 1), nên GA chỉ dừng khi tìm thấy hoặc hết số thế hệ.

Lưu kết quả một lần chạy, không mở menu:

```powershell
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --output outputs\demo_bao_cao
```

Nếu dùng lại cùng thư mục `--output`, các file kết quả cùng tên được ghi đè. Chế độ `--demo` hoặc `--interactive` không chỉ định `--output` sẽ tự tạo thư mục riêng cho mỗi lần chạy.

Chạy trực tiếp chế độ tham chiếu slide 12 (roulette, không lai) hoặc bản nâng cấp có dữ liệu chi tiết:

```powershell
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --preset enhanced --details
.\.venv\Scripts\python.exe -m optipass.genetic_algorithm --preset slide --details
```

### 5.2. experiments.py: đánh giá GA và khảo sát tham số

```powershell
# Đánh giá GA trên 30 seed - phần thực nghiệm chính
.\.venv\Scripts\python.exe -m optipass.experiments --output outputs\ga
# Khảo sát 9 tổ hợp N × μ của GA - bảng mục 3.2
.\.venv\Scripts\python.exe -m optipass.experiments --preset legacy --sweep --output outputs\sweep
# Tùy chọn: so sánh thêm các phương pháp đối chứng
.\.venv\Scripts\python.exe -m optipass.experiments --preset legacy --algorithms ga random hill --output outputs\compare
# Không gian nhỏ, có vét cạn - bảng cuối mục 2
.\.venv\Scripts\python.exe -m optipass.experiments --preset legacy --target 789 --charset digits --budget 2000 --algorithms ga random hill bruteforce --output outputs\small
```

Kết quả lịch sử của lệnh so sánh tùy chọn với `--preset legacy`:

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
| `--target` | Mật khẩu mục tiêu | `Hello World` |
| `--charset` | Tập ký tự: `digits`, `lowercase`, `alnum`, `ascii`, `vietnamese` | `ascii`; mật khẩu có dấu tự chuyển `vietnamese` |
| `--repeats` | Số lần chạy mỗi cấu hình (seed 42, 43, …) | 30 |
| `--budget` | Ngân sách số lần đánh giá fitness, dùng chung cho mọi thuật toán | 20000 |
| `--population` | Kích thước quần thể N | 100 |
| `--mutation` | Tỷ lệ đột biến μ | 0.04 |
| `--algorithms` | Thuật toán cần chạy: `ga random hill bruteforce` | `ga` |
| `--sweep` | Khảo sát GA với N = 50/100/200 và μ = 0.01/0.05/0.1 | tắt |
| `--output` | Thư mục lưu kết quả | `outputs\experiment_<thời gian>` |

Để tái lập số liệu cần giữ đúng preset, seed, mục tiêu, tập ký tự và ngân sách. CSV hiện lưu thêm phương pháp chọn/lai, tỷ lệ lai và E; tránh trộn dữ liệu hai chế độ.

## Giới hạn của mô hình

- Chương trình biết trước mật khẩu và báo số ký tự đúng vị trí. Hệ thống thật chỉ báo đúng hoặc sai cả chuỗi, nên hàm fitness này không áp dụng được để dò mật khẩu thật.
- GA không bảo đảm tìm được mật khẩu trong một ngân sách hữu hạn. Vì fitness tách rời theo từng vị trí, leo đồi có thể hiệu quả hơn GA.
