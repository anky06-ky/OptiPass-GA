# Nhật ký kiểm tra thực nghiệm

> Từ 10/11/2026, ba file mã nguồn chuyển vào `optipass/`, hướng dẫn và PDF/Word chuyển vào `docs/`. Các đường dẫn cũ bên dưới mô tả cấu trúc tại thời điểm chạy; lệnh hiện tại dùng `python -m optipass.<tên module>` từ thư mục gốc.

## 09/11/2026, 22:54 (Asia/Bangkok) — kiểm tra trước khi báo cáo

- Mục tiêu: xác minh các lệnh chạy và số liệu trong README; đối chiếu chương trình với đề 5 và bản Word hiện có.
- Phiên bản: HEAD `28ad8d572bb9345a88174659bd6974df4908ed92`, có thay đổi chưa commit từ trước phiên kiểm tra.
- SHA-256 `genetic_algorithm.py`: `b81381ca01401e4223d825ac8375dcd9cd911f35fc05cfccf4a70986c0f8c18e`.
- SHA-256 `experiments.py`: `d12dc6c0bf7e4cc37befe2b9c7e86663ae037dc3713056b5af0f4a89ad0a2fe3`.
- Môi trường đã xác minh: Windows, PowerShell, `.venv`, CPython 3.14.8 64-bit, Matplotlib 3.11.2, NumPy 2.5.4; chạy CPU, không dùng dữ liệu bên ngoài hay GPU. `pip check`: không có dependency hỏng.
- Dữ liệu: chuỗi giả lập `Opti2026`, tập `alnum` 62 ký tự; kịch bản nhỏ dùng `789`, tập `digits` 10 ký tự. Không có train/validation/test vì đây là tìm kiếm chuỗi, không phải mô hình học máy.
- Giao thức: GA tournament k=3, elitism=2, crossover=0.85, N=100, mutation=0.04, tối đa 500 thế hệ. So sánh các thuật toán trên cùng chuỗi, tập ký tự, ngân sách và dải seed; đọc tỷ lệ thành công cùng chi phí. Trung bình số đánh giá tính trên mọi lần chạy, trung vị chỉ trên lần thành công.
- Smoke test đã chạy thành công: `.\.venv\Scripts\python.exe genetic_algorithm.py` — tìm thấy `Opti2026`, fitness 8/8, 12 thế hệ, 1.270 lần đánh giá, seed 42. Lệnh này chỉ in terminal, không lưu file.
- Thực nghiệm so sánh/khảo sát: chưa chạy lại trong phiên kiểm tra tại thời điểm ghi mục này; cập nhật bên dưới sau khi hoàn tất.
- Kết luận ban đầu: demo khớp README. File notebook được tài liệu nhắc đến hiện không có trong repository; file Word chứa nội dung mẫu Naive Bayes. Không sửa thuật toán hay nội dung Word trong lượt kiểm tra này.

### Kết quả hoàn tất

- Trạng thái: **success**. Ba lệnh thực nghiệm sau đều thoát mã 0:

```powershell
.\.venv\Scripts\python.exe experiments.py --repeats 30 --output outputs\review_20261109_2254\compare
.\.venv\Scripts\python.exe experiments.py --sweep --repeats 30 --output outputs\review_20261109_2254\sweep
.\.venv\Scripts\python.exe experiments.py --target 789 --charset digits --budget 2000 --repeats 30 --algorithms ga random hill bruteforce --output outputs\review_20261109_2254\small
```

- So sánh `Opti2026`, alnum, seed 42–71, ngân sách 20.000: GA 30/30 thành công, mean evaluations=2595.4, median success=2158.5; random 0/30, mean=20000; hill 30/30, mean=1445.5333333333333, median success=1402.0. Lưu 90 dòng tại `outputs/review_20261109_2254/compare/runs.csv` cùng `summary.csv`, `comparison.png`.
- Sweep: N thuộc {50,100,200}, μ thuộc {0.01,0.05,0.1}, crossover=0.85, k=3, E=2, tối đa 500 thế hệ, cùng mục tiêu/tập ký tự/ngân sách/dải seed. 270 lần GA và 60 lần đối chứng, lưu tại `outputs/review_20261109_2254/sweep`. Số liệu 9 cấu hình khớp README. N=50, μ=0.1 có mean=2133.7, success=30/30; N=50, μ=0.01 có mean=13534.666666666666, success=25/30.
- Không gian nhỏ `789`, digits, seed 42–71, ngân sách 2.000: GA 30/30, mean làm tròn=176.6; random 25/30, mean làm tròn=890.7; hill 30/30, mean làm tròn=45.9; bruteforce 30/30, mean=790. Lưu 120 dòng tại `outputs/review_20261109_2254/small`.
- Kiểm tra CLI/export qua `subprocess.run`, cùng Python `.venv`: mặc định với `--output` (8/8, thế hệ 12, 1270 đánh giá); `--generations 3` (3/8, 394 đánh giá, reason=generations); `--target "Hello World" --charset ascii` (11/11, thế hệ 79, 7765 đánh giá); menu `--demo` chọn 2 (tìm `789`, thế hệ 1, 162 đánh giá); menu chọn q (exit 0); `--target abc --charset digits` (từ chối input, exit 2). Log tương ứng tại `outputs/review_20261109_2254/{demo,limit,hello,menu,quit,invalid}.log`.
- Với các lần xuất JSON: xác minh fitness khớp chuỗi, số đánh giá không vượt ngân sách, snapshot cuối khớp tổng số đánh giá. Đọc cú pháp cả hai file bằng `ast.parse`: thành công. Không tạo bộ unit test mới.
- Đã mở ảnh `compare/comparison.png` và `sweep/comparison.png` để kiểm tra: nhãn tiếng Việt và các cột hiển thị đọc được. Chưa kiểm tra hình thức dàn trang file Word/PDF; chỉ trích nội dung để đối chiếu yêu cầu và chủ đề.
- Kết luận: các số liệu so sánh chính và sweep trong README tái lập được trên môi trường hiện tại. GA có hiệu quả trên mô hình này nhưng hill dùng ít đánh giá hơn. Bảng roulette chưa tái lập vì thiếu script đi kèm. Giới hạn “ứng dụng thực tế” của đề cần được giải thích rõ trong báo cáo; không suy ra giảng viên đã chấp nhận mô phỏng.
- Bàn giao: `HUONG-DAN-CHAY.md` chứa lệnh chạy, kết quả đã kiểm tra, điểm còn thiếu và bố cục báo cáo đề xuất. README và tài liệu giải thích được thêm ghi chú về notebook vắng mặt. Không thay đổi code thuật toán hay bản Word. Bước tiếp theo là hoàn thiện nội dung báo cáo Word theo đúng đồ án và giới hạn 20 trang.
- Kiểm tra cuối lúc 22:58 (Asia/Bangkok): tổng 540 dòng thực nghiệm; tính lại mean và số lần thành công từ dữ liệu từng lần chạy đều khớp summary; mọi lần chạy nằm trong ngân sách. Các liên kết trong hướng dẫn mới tồn tại. `git diff --check` không có lỗi khoảng trắng; SHA-256 hai file Python không đổi so với đầu phiên.

## 09/11/2026, 23:26 (Asia/Bangkok) — tập trung demo GA đoán mật khẩu

- Mục tiêu theo điều chỉnh của người dùng: luồng chính nhập mật khẩu, xem GA tiến hóa và đọc kết quả; phần đối chứng trở thành mở rộng tùy chọn.
- Phiên bản: cùng HEAD `28ad8d572bb9345a88174659bd6974df4908ed92`, có thay đổi chưa commit. SHA-256 sau thay đổi: `genetic_algorithm.py` = `890becc0bad69e4505ab5fdedf32f1d49e85ec5b61cd95ef0425057005e21a55`; `experiments.py` = `328e7833bd8bb400c5ddc500368ee0f0bbd7aa01f71bcfcc51fea41133ee696a`.
- Môi trường: Windows/PowerShell, Python `.venv` 3.14.8, các dependency như bản ghi trước; CPU, không dùng GPU. Dữ liệu chỉ là chuỗi mẫu `Opti2026`, `789`, `Hello World`, không có dữ liệu bên ngoài hay train/validation/test.
- Thay đổi: thêm `--interactive` để nhập mật khẩu và tập ký tự; thêm callback `on_generation` để in snapshot ngay khi từng thế hệ hoàn tất; `experiments.py` mặc định chỉ chạy GA. Toán tử GA và thứ tự gọi RNG giữ nguyên. Chế độ nhập mật khẩu tự xuất report/history/JSON. README và tài liệu hướng dẫn tập trung vào GA, bỏ hướng dẫn chạy notebook chưa có file và chuyển so sánh sang phần mở rộng.
- Kiểm tra hồi quy: `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` — **4 test pass**, gồm kết quả có callback giống bản không callback, callback chạy ngay ở thế hệ 0, ngân sách/giới hạn thế hệ được giữ và input giữ nguyên dấu cách/từ chối tập ký tự không phù hợp.
- Smoke/integration qua `subprocess.run` với Python `.venv`, tất cả thành công. Các lệnh sau dùng thư mục tương ứng bên dưới `outputs/ga_focus_20261109_2326`:
  - `genetic_algorithm.py --interactive --output .../default`, input Enter/Enter: `Opti2026`, alnum, seed=42, N=100, crossover=0.85, mutation=0.04, k=3, E=2, giới hạn 500 thế hệ/50.100 đánh giá; tìm thấy 8/8 ở thế hệ 12, 1.270 đánh giá.
  - Cùng chế độ, input `789`/`digits`: tìm thấy 3/3 ở thế hệ 1, 162 đánh giá.
  - Cùng chế độ, input `Hello World`/`alnum`/`ascii`: từ chối alphabet thiếu dấu cách, cho chọn lại, tìm thấy 11/11 ở thế hệ 79, 7.765 đánh giá.
  - Thêm `--generations 3`, input Enter/Enter: chưa tìm thấy, best=`OpOaIVy6`, fitness=3/8, thế hệ 3, 394 đánh giá, reason=generations.
  - EOF trong chế độ nhập: thoát mã 0; kết hợp `--interactive --demo`: bị từ chối mã 2.
  - `experiments.py --repeats 3 --output .../ga`: xuất đúng 3 dòng, đều algorithm=ga, seed 42–44, ngân sách 20.000.
  - `experiments.py --sweep --repeats 3 --output .../sweep`: xuất đúng 27 dòng GA, 9 tổ hợp N/μ, mỗi tổ hợp seed 42–44, ngân sách 20.000.
  - `experiments.py --algorithms ga random hill --repeats 1 --output .../optional_compare`: xuất đúng 3 dòng ga/random/hill, seed 42, ngân sách 20.000; phần đối chứng vẫn có thể bật riêng.
- Bằng chứng: các thư mục kết quả và file `*.log` cùng tên trường hợp kiểm tra trong `outputs/ga_focus_20261109_2326`. Không chạy lại 540 lượt của phiên trước; dữ liệu lịch sử vẫn giữ nguyên và gắn với hash code trước đó. Muốn tái lập phần đối chứng cũ bằng code hiện tại cần chỉ định `--algorithms ga random hill`.
- Trạng thái: **success**. Kết luận: demo tập trung trực tiếp vào việc GA đoán mật khẩu; thêm hiển thị không làm đổi nghiệm và chi phí của cùng cấu hình. Tài liệu báo cáo chính hướng đến gene/cá thể/quần thể, fitness, toán tử, hội tụ và ảnh hưởng tham số.

## 09/11/2026, 23:42 (Asia/Bangkok) — cửa sổ desktop theo lựa chọn người dùng

- Mục tiêu: nhập mật khẩu trong một cửa sổ và xem GA đoán qua từng thế hệ; dùng lại thuật toán đã kiểm tra, có nút chạy/dừng/lưu, biểu đồ và lịch sử.
- Phiên bản: cùng HEAD có thay đổi chưa commit. Thêm `gui.py`, launcher `OptiPass-GA.pyw`, `tests/test_gui.py`; cập nhật các tài liệu chạy. SHA-256 `gui.py` = `02123ca60b452dc6c759c2a86d8f8ff9ffc373ab0b5103d60506cca710d82109`. Hash hai file thuật toán/thực nghiệm không đổi so với mục 23:26.
- Môi trường: Windows, Python `.venv` 3.14.8, Tk 9.0; GUI chỉ dùng thư viện chuẩn. Không cài package mới, không dùng dữ liệu/model bên ngoài hay GPU; dữ liệu là các chuỗi mẫu như các lượt trước, không có train/validation/test.
- Cách chạy: `.\.venv\Scripts\pythonw.exe gui.py`, hoặc mở launcher `.pyw` bằng Python. GUI gọi `run_search` trong worker thread và nhận snapshot qua queue; nhịp hiển thị 0/200/500 ms không ảnh hưởng RNG hay các toán tử. Dừng sử dụng Event và ngắt tại ranh giới thế hệ; chạy lại khởi tạo lần mới. Lưu kết quả gọi `export_result` vào thư mục mới `outputs/gui_<thời gian>`.
- Giao thức kiểm tra: giữ GA mặc định N=100, mutation=0.04, crossover=0.85, k=3, E=2, seed=42, tối đa 500 thế hệ/50.100 đánh giá. Kiểm tra đối chiếu kết quả và khả năng ngắt thời gian chờ, không chạy lại bộ benchmark 540 lượt.
- Lệnh `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`: **9 test pass**. Bao gồm các hồi quy trước và 5 test desktop: giữ khoảng trắng/nhận dấu phẩy thập phân; từ chối input lỗi và N=2 làm không sinh con khi E=2; worker gửi snapshot rồi kết quả GA gốc; hủy trước khi chạy; hủy ngay trong lúc chờ hiển thị 30 giây rồi chạy lại thành công (không phải chờ đủ 30 giây).
- Đã mở GUI bằng `Start-Process` với Pythonw và kiểm tra bằng Computer Use. Quan sát bản GUI hiển thị `Opti2026`, fitness 8/8, thế hệ 12, 1.270 đánh giá; đồ thị fitness tốt nhất/trung bình và lịch sử khớp số liệu. Sau đó có thao tác người dùng trên cửa sổ, nên giữ lại cửa sổ đang dùng. Không ghi nhận việc đã kiểm thử thao tác Lưu bằng UI; hàm xuất kết quả đã được kiểm chứng trong lượt CLI trước.
- Kiểm tra bố cục: đã chuyển đồ thị và bảng sang hai phần cạnh nhau, bổ sung thanh cuộn; các điều chỉnh cuối thu gọn khoảng cách, tô màu tiến trình và đặt chú giải xuống dòng khi đồ thị hẹp. Bản cửa sổ đang mở dùng code đã nạp lúc khởi động; mở lại launcher để nhận các tinh chỉnh bố cục cuối.
- Trạng thái: **success**. Chương trình có cửa sổ demo GA đúng phạm vi người dùng chọn; README và hướng dẫn đã lấy cửa sổ làm luồng chính. Mật khẩu đích tiếp tục chỉ phục vụ độ dài/fitness của mô phỏng; không thay cách tìm kiếm hay sao chép mục tiêu vào chuỗi đoán.

## 10/11/2026 (Asia/Bangkok) — kiểm tra sau khi sắp xếp thư mục

- Mục tiêu: gom mã nguồn vào package `optipass/`, tài liệu vào `docs/`; xác minh import, launcher và đường dẫn xuất kết quả sau khi chuyển file.
- Phiên bản: HEAD `28ad8d572bb9345a88174659bd6974df4908ed92`, có thay đổi chưa commit. Chỉ sửa import, đường dẫn lưu GUI và hướng dẫn chạy; giữ các toán tử GA. Môi trường Windows, Python `.venv` 3.14.8, không cài thêm package.
- Lệnh `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`: **9 test pass** cả trước và sau sắp xếp. Kiểm tra `--help` của hai module thuật toán/thực nghiệm đều exit 0; launcher import đúng `optipass.gui.main`; khởi tạo GUI bằng Tk thành công.
- Smoke CLI: `.\.venv\Scripts\python.exe -B -m optipass.genetic_algorithm --output <thư mục tạm>/demo`, dùng chuỗi tổng hợp `Opti2026`, alnum, seed 42, N=100, μ=0.04, crossover=0.85, k=3, E=2, tối đa 500 thế hệ/50.100 đánh giá; tìm thấy mục tiêu, 1.270 đánh giá, có đủ report/CSV/JSON.
- Smoke thực nghiệm: `.\.venv\Scripts\python.exe -B -m optipass.experiments --target 789 --charset digits --repeats 1 --budget 2000 --output <thư mục tạm>/experiment`, GA, seed 42, các tham số còn lại mặc định; exit 0, có `runs.csv`, `summary.csv`, `comparison.png` khác rỗng. Đây là kiểm tra xuất file, không chạy lại benchmark hay báo cáo metric mới. Không có train/validation/test; không dùng GPU hoặc dữ liệu bên ngoài.
- Kết quả smoke được tạo bằng `TemporaryDirectory` và tự dọn sau kiểm tra; không thêm kết quả vào `outputs/`. Kiểm tra hàm Lưu GUI bằng mock xác nhận đích vẫn là `outputs/gui_<thời gian>` ở gốc dự án; chưa thao tác nút Lưu qua UI trong lượt này.
- Đối chiếu SHA-256: nội dung PDF, Word, các file cấu hình và toàn bộ kết quả cũ trong `outputs/` không đổi. Tất cả liên kết nội bộ trong README và hai hướng dẫn đều trỏ tới đường dẫn tồn tại.
- Trạng thái: **success**. Lệnh chạy hiện tại đã được cập nhật trong README và `docs/`; dữ liệu thực nghiệm cũ được giữ nguyên.

## 10/11/2026 (Asia/Bangkok) — thực nghiệm cho báo cáo theo mẫu Word

- Mục tiêu: cung cấp số liệu của bản hiện tại cho báo cáo OptiPass GA; so sánh tham chiếu slide 12, chỉ thêm elitism và bản nâng cấp có lai một điểm. Nội dung bài học dùng roulette; kết quả cũ tournament/lai đều không được gộp vào bảng mới.
- Phiên bản: working tree chưa commit; SHA-256 `optipass/genetic_algorithm.py` = `b9afc0f3c27b877da6ed2f6582844f4fbb85cf31cb8986b9e5d864804881bda1`. Hash các module còn lại nằm trong `outputs/report_20261110/manifest.json`.
- Môi trường: Windows 11, Python `.venv` 3.14.8, CPU; không cài package dự án mới, không dùng GPU/model/dữ liệu bên ngoài. Chuỗi tổng hợp `Hello World`, ascii 95 ký tự; không có bước train/validation/test.
- Giao thức: N=100, μ=0.04, Gmax=500, ngân sách 20.000 fitness, seed 42–71. Ba cấu hình đều roulette: `slide` (p_lai=0,E=0), `mutation_elite` (p_lai=0,E=2), `enhanced` (p_lai=0.85,một điểm,E=2). Tổng 90 lượt; seed và cấu hình không đổi giữa các nhóm. Cùng seed không đồng nghĩa cùng dãy ứng viên khi các toán tử khác nhau.
- Lệnh thu thập: `.\.venv\Scripts\python.exe -X utf8 -B <thư mục tác vụ>/collect_results.py`; script gọi `run_search(replace(config, seed=seed))`. Bản lưu tại `outputs/report_20261110/collect_results.py` có cùng giao thức, bổ sung đối số thư mục xuất để không ghi đè dữ liệu gốc. Chạy lại bằng `.\.venv\Scripts\python.exe -X utf8 -B outputs/report_20261110/collect_results.py outputs/report_rerun`; đích phải chưa tồn tại.
- Kết quả: slide 0/30, mean evaluations=20000, mean best fitness=7.1/11; chỉ elitism 2/30, mean=19787.366666666665, median thành công=16810.5, mean best fitness=9.366666666666667/11; nâng cấp 16/30, mean=15498.466666666667, median thành công=11171.5, mean best fitness=10.533333333333333/11. Mean chi phí tính mọi lượt, kể cả những lượt dừng ở ngân sách; không phải thời gian chắc chắn để tìm thấy.
- Demo riêng với seed 42, ngân sách 50.100: slide chưa tìm thấy, 7/11, 500 thế hệ, 50.100 đánh giá; chỉ elitism chưa tìm thấy, 10/11, 500 thế hệ, 49.100 đánh giá; nâng cấp tìm thấy, 11/11, 103 thế hệ, 10.189 đánh giá. Demo bật ghi chi tiết quần thể và ví dụ sinh con; không dùng ngân sách demo để lập bảng 90 lượt.
- Kiểm tra: `.\.venv\Scripts\python.exe -X utf8 -B -m unittest discover -s tests -v` — **21/21 pass**, log `outputs/report_20261110/tests.txt`.
- Bằng chứng: `outputs/report_20261110/runs.csv`, `summary.csv`, `manifest.json`; ba thư mục demo chứa report/history/JSON. Các kết quả lịch sử được giữ nguyên. Báo cáo dùng bảng/biểu đồ từ các file này, không suy rộng kết quả một mục tiêu thành ưu thế trên mọi bài toán.
- Trạng thái: **success**. Dữ liệu được sử dụng trong báo cáo Word; giữ trống thông tin sinh viên/lớp và giữ giảng viên Trần Ngọc Việt theo yêu cầu người dùng.
- Bàn giao: `docs/BAO-CAO-OptiPass-GA.docx`, 16 trang gồm bìa, lời cảm ơn, mục lục, 3 chương và tài liệu tham khảo; 6 bảng, 3 hình, 2 công thức. Đã render qua LibreOffice/Poppler và xem đủ 16 trang PNG; không có trang trắng, nội dung tràn hoặc chồng chữ. Cả 20 mục trong mục lục khớp trang thực tế. SHA-256 bản mẫu gốc không đổi; giữ nguyên 4 section và 20 phần ZIP của mẫu. Kiểm tra lại 90 dòng thực nghiệm khớp manifest, hash mã nguồn còn khớp; `git diff --check` đạt. File PDF/PNG kiểm tra nằm ngoài dự án, không đưa vào bàn giao.
