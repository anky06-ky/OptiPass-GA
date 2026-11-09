"""Giao diện một màn hình cho đồ án đoán mật khẩu bằng giải thuật di truyền (GA)."""

# Cho phép ghi kiểu dữ liệu kiểu mới.
from __future__ import annotations

# queue: hàng đợi an toàn để luồng nền gửi kết quả về giao diện.
import queue
# sys: chỉnh chu kỳ chuyển GIL giữa các luồng.
import sys
# threading: chạy GA ở luồng nền để cửa sổ không bị treo.
import threading
# tkinter: thư viện giao diện có sẵn của Python.
import tkinter as tk
# datetime: đặt tên thư mục lưu kết quả theo thời gian.
from datetime import datetime
# Path: thao tác đường dẫn.
from pathlib import Path
# perf_counter: đồng hồ để giới hạn số lần vẽ lại biểu đồ.
from time import perf_counter
# filedialog: hộp chọn thư mục; messagebox: hộp báo lỗi; ttk: widget có giao diện đẹp hơn.
from tkinter import filedialog, messagebox, ttk

# Cầu nối để nhúng biểu đồ matplotlib vào cửa sổ Tkinter.
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
# Lớp Figure (hình vẽ) của matplotlib.
from matplotlib.figure import Figure
# MaxNLocator: cho trục y chỉ hiện số nguyên (fitness là số ký tự đúng).
from matplotlib.ticker import MaxNLocator

# Hàm xuất history.csv, result.json, convergence.png.
from experiments import export_search
# Tập ký tự, lý do dừng, cấu hình và hàm chạy GA từ genetic_algorithm.py.
from genetic_algorithm import CHARSETS, STOP_REASONS, SearchConfig, run_search


# Màu nhấn (xanh ngọc) và màu chữ phụ (xám).
TEAL, MUTED = "#0d9488", "#64748b"
# Tên hiển thị trong ô chọn tập ký tự -> khoá trong CHARSETS.
CHARSET_OPTIONS = {"Chữ và số (62)": "alnum", "Chữ thường (26)": "lowercase",
                   # Hai lựa chọn còn lại.
                   "Chữ số (10)": "digits", "ASCII in được (95)": "ascii"}
# Bốn tham số GA trên giao diện: (nhãn, tên trường trong SearchConfig, giá trị mặc định).
GA_FIELDS = (("Quần thể N", "population_size", "100"), ("Lai ghép", "crossover_rate", "0.85"),
             # Xác suất đột biến mỗi ký tự và số thế hệ tối đa.
             ("Đột biến μ", "mutation_rate", "0.04"), ("Thế hệ tối đa", "max_generations", "500"))


# Ứng dụng: phần trên nhập INPUT, phần dưới hiện OUTPUT của từng thế hệ.
class OptiPassApp:
    # Dựng cửa sổ và các biến trạng thái.
    def __init__(self, root: tk.Tk):
        # Lưu cửa sổ gốc.
        self.root = root
        # Tiêu đề cửa sổ.
        root.title("OptiPass GA — Đoán mật khẩu bằng giải thuật di truyền")
        # Kích thước ban đầu.
        root.geometry("940x800")
        # Kích thước nhỏ nhất.
        root.minsize(760, 620)
        # Cột duy nhất giãn theo chiều ngang.
        root.columnconfigure(0, weight=1)
        # Hàng biểu đồ giãn theo chiều dọc.
        root.rowconfigure(3, weight=1)
        # Hàng bảng thế hệ giãn theo chiều dọc.
        root.rowconfigure(4, weight=1)
        # Bấm nút X thì gọi _close để dừng luồng nền trước.
        root.protocol("WM_DELETE_WINDOW", self._close)
        # Đối tượng quản lý kiểu dáng widget.
        style = ttk.Style()
        # Theme "clam" cho giao diện gọn.
        style.theme_use("clam")
        # Font mặc định.
        style.configure(".", font=("Segoe UI", 10))
        # Bảng dùng font đơn cách để các chuỗi thẳng cột.
        style.configure("Treeview", font=("Consolas", 11), rowheight=24)
        # Tiêu đề cột của bảng: chữ đậm.
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        # Nền cửa sổ cùng màu với nền của theme.
        root.configure(bg=style.lookup("TFrame", "background"))
        # GA chiếm GIL liên tục; chuyển GIL mỗi 0,5 ms (mặc định 5 ms) để giao diện không bị đứng khi GA chạy lâu.
        sys.setswitchinterval(0.0005)
        # Hàng đợi tin nhắn từ luồng nền.
        self.messages = queue.Queue()
        # Cờ dừng dùng chung giữa giao diện và luồng nền.
        self.cancel = threading.Event()
        # Cấu hình của lần chạy hiện tại.
        self.config = None
        # Kết quả cuối của lần chạy gần nhất.
        self.result = None
        # Danh sách snapshot (mỗi thế hệ một snapshot) để vẽ biểu đồ.
        self.trace = []
        # Thời điểm vẽ biểu đồ gần nhất.
        self.last_chart = 0.0
        # Tên tham số -> biến StringVar của ô nhập.
        self.values = {}
        # Danh sách (widget, trạng thái gốc) để khoá/mở khi đang chạy.
        self.inputs = []
        # Dựng phần nhập liệu.
        self._build_inputs()
        # Dựng phần kết quả.
        self._build_outputs()
        # Sau 100 ms bắt đầu vòng đọc tin nhắn từ luồng nền.
        root.after(100, self._poll)

    # Phần INPUT: 6 ô nhập, 3 nút và dòng ghi chú.
    def _build_inputs(self):
        # Khung chứa phần nhập liệu.
        form = ttk.Frame(self.root, padding=(16, 12, 16, 4))
        # Đặt ở hàng 0.
        form.grid(row=0, column=0, sticky="ew")
        # Dòng 1 của form.
        line = ttk.Frame(form)
        # Xếp dòng từ trên xuống.
        line.pack(fill="x", pady=3)
        # INPUT 1: mật khẩu mục tiêu.
        self._add_input(line, "Mật khẩu mục tiêu", "target", "Opti2026", width=26)
        # INPUT 2: tập ký tự.
        self._add_input(line, "Tập ký tự", "charset", next(iter(CHARSET_OPTIONS)), options=list(CHARSET_OPTIONS))
        # Dòng 2 của form.
        line = ttk.Frame(form)
        # Xếp bên dưới dòng 1.
        line.pack(fill="x", pady=3)
        # INPUT 3–6: quần thể N, lai ghép, đột biến μ, thế hệ tối đa.
        for label, key, default in GA_FIELDS:
            # Thêm từng ô vào dòng 2.
            self._add_input(line, label, key, default)
        # Dòng 3: các nút bấm.
        line = ttk.Frame(form)
        # Xếp bên dưới dòng 2.
        line.pack(fill="x", pady=(8, 0))
        # Nút "Bắt đầu" chạy GA.
        self.start_button = ttk.Button(line, text="Bắt đầu", command=self._start)
        # Đặt nút bên trái.
        self.start_button.pack(side="left")
        # Nút "Dừng" bật cờ dừng; ban đầu khoá vì chưa chạy.
        self.stop_button = ttk.Button(line, text="Dừng", command=self.cancel.set, state="disabled")
        # Đặt nút, cách nút trước 8 px.
        self.stop_button.pack(side="left", padx=8)
        # Nút "Lưu kết quả"; ban đầu khoá vì chưa có kết quả.
        self.save_button = ttk.Button(line, text="Lưu kết quả", command=self._save, state="disabled")
        # Đặt nút.
        self.save_button.pack(side="left")
        # Ghi chú về mô hình và các tham số cố định.
        ttk.Label(form, foreground=MUTED, wraplength=880, justify="left", text=(
            # Câu 1: đây là mô phỏng và cách tính fitness.
            "Mô phỏng: chương trình biết mật khẩu mục tiêu để tính fitness = số ký tự đúng vị trí. "
            # Câu 2: các tham số không hiện trên giao diện.
            "Tham số cố định: chọn lọc tournament k = 3, giữ lại 2 cá thể tốt nhất, lai ghép đều, seed 42.")
        # Đặt ghi chú bên dưới các nút.
        ).pack(fill="x", pady=(8, 0))

    # Tạo một cặp nhãn + ô nhập (hoặc ô chọn) trên một dòng.
    def _add_input(self, line, label, key, default, width=8, options=None):
        # Nhãn mô tả.
        ttk.Label(line, text=label).pack(side="left", padx=(0, 6))
        # Biến giữ giá trị ô nhập, lưu theo tên tham số.
        variable = self.values[key] = tk.StringVar(value=default)
        # Có danh sách lựa chọn thì dùng ô chọn chỉ đọc.
        if options:
            # Ô chọn (Combobox).
            widget = ttk.Combobox(line, textvariable=variable, values=options, state="readonly", width=18)
        # Không có thì dùng ô gõ tự do.
        else:
            # Ô nhập (Entry).
            widget = ttk.Entry(line, textvariable=variable, width=width)
        # Đặt ô, cách ô kế tiếp 18 px.
        widget.pack(side="left", padx=(0, 18))
        # Ghi nhớ widget và trạng thái gốc để khoá/mở khi chạy.
        self.inputs.append((widget, "readonly" if options else "normal"))

    # Phần OUTPUT: dòng tóm tắt, chuỗi tốt nhất, biểu đồ và bảng từng thế hệ.
    def _build_outputs(self):
        # Dòng tóm tắt: thế hệ, fitness, số lần đánh giá, lý do dừng.
        self.summary = tk.StringVar(value="Nhập mật khẩu mục tiêu rồi bấm Bắt đầu.")
        # Nhãn hiển thị dòng tóm tắt (chữ đậm).
        ttk.Label(self.root, textvariable=self.summary, font=("Segoe UI", 11, "bold")).grid(
            # Đặt ở hàng 1.
            row=1, column=0, sticky="w", padx=16, pady=(8, 4))
        # Ô hiển thị chuỗi tốt nhất, font đơn cách cỡ lớn, chỉ đọc.
        self.best = tk.Text(self.root, height=1, font=("Consolas", 18), relief="flat", padx=12, pady=6,
                            # Không xuống dòng, khoá không cho gõ.
                            wrap="none", state="disabled", takefocus=False)
        # Đặt ở hàng 2.
        self.best.grid(row=2, column=0, sticky="ew", padx=16)
        # Ký tự đúng vị trí: chữ xanh đậm trên nền xanh nhạt.
        self.best.tag_configure("match", foreground="#0f766e", background="#ccfbf1")
        # Ký tự sai: chữ xám.
        self.best.tag_configure("miss", foreground=MUTED)
        # Hình vẽ biểu đồ fitness theo thế hệ; tự căn lề để nhãn trục không bị cắt.
        figure = Figure(figsize=(8, 2.6), layout="constrained")
        # Trục toạ độ.
        self.ax = figure.subplots()
        # Nhúng biểu đồ vào cửa sổ.
        self.canvas = FigureCanvasTkAgg(figure, master=self.root)
        # Đặt biểu đồ ở hàng 3.
        self.canvas.get_tk_widget().grid(row=3, column=0, sticky="nsew", padx=16, pady=8)
        # Vẽ biểu đồ rỗng ban đầu.
        self._draw_chart()
        # Khung chứa bảng và thanh cuộn.
        table_frame = ttk.Frame(self.root, padding=(16, 0, 16, 16))
        # Đặt ở hàng 4.
        table_frame.grid(row=4, column=0, sticky="nsew")
        # Bảng giãn ngang.
        table_frame.columnconfigure(0, weight=1)
        # Bảng giãn dọc.
        table_frame.rowconfigure(0, weight=1)
        # Mã các cột của bảng.
        columns = ("generation", "best", "fitness", "mean")
        # Bảng từng thế hệ, giống các bảng thế hệ trong slide.
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
        # Đặt tiêu đề và độ rộng từng cột.
        for key, heading, width in zip(columns, ("Thế hệ", "Chuỗi tốt nhất", "Fitness", "TB quần thể"),
                                       # Độ rộng tương ứng (px).
                                       (80, 360, 100, 120)):
            # Tiêu đề cột.
            self.table.heading(key, text=heading)
            # Cột chuỗi căn trái, các cột số căn giữa.
            self.table.column(key, width=width, anchor="w" if key == "best" else "center")
        # Đặt bảng.
        self.table.grid(row=0, column=0, sticky="nsew")
        # Thanh cuộn dọc cho bảng.
        scroll = ttk.Scrollbar(table_frame, command=self.table.yview)
        # Liên kết bảng với thanh cuộn.
        self.table.configure(yscrollcommand=scroll.set)
        # Đặt thanh cuộn bên phải bảng.
        scroll.grid(row=0, column=1, sticky="ns")

    # Đọc 6 ô nhập thành SearchConfig hợp lệ.
    def _read_config(self):
        # Hàm phụ: lấy chuỗi trong ô nhập theo tên.
        def get(key):
            # Đọc giá trị StringVar.
            return self.values[key].get()
        # Bắt lỗi khi nhập chữ thay vì số hoặc giá trị không hợp lệ.
        try:
            # Đổi kích thước quần thể sang số nguyên.
            population = int(get("population_size"))
            # Đổi số thế hệ tối đa sang số nguyên.
            generations = int(get("max_generations"))
            # Tạo cấu hình từ mật khẩu và tập ký tự đã chọn...
            config = SearchConfig(target=get("target"), alphabet=CHARSETS[CHARSET_OPTIONS[get("charset")]],
                                  # ...kích thước quần thể và số thế hệ...
                                  population_size=population, max_generations=generations,
                                  # ...xác suất lai ghép và đột biến...
                                  crossover_rate=float(get("crossover_rate")), mutation_rate=float(get("mutation_rate")),
                                  # ...ngân sách đủ cho mọi thế hệ, nên GA chỉ dừng khi tìm thấy hoặc hết số thế hệ (như slide).
                                  max_evaluations=max(1, population * (generations + 1))).validated()
        # Nhập sai.
        except ValueError as exc:
            # Thêm lời nhắc rồi báo lỗi lên trên.
            raise ValueError(f"Kiểm tra lại cấu hình: {exc}") from exc
        # Giới hạn của giao diện để tránh chạy quá lâu.
        if len(config.target) > 64 or population > 1000 or generations > 10_000:
            # Báo các giới hạn cho người dùng.
            raise ValueError("Giới hạn giao diện: độ dài ≤ 64, quần thể ≤ 1.000, thế hệ ≤ 10.000.")
        # Trả về cấu hình đã kiểm tra.
        return config

    # Nút "Bắt đầu": đọc input rồi chạy GA ở luồng nền.
    def _start(self):
        # Đọc cấu hình.
        try:
            # Lấy SearchConfig từ các ô nhập.
            config = self._read_config()
        # Cấu hình sai.
        except ValueError as exc:
            # Hiện hộp báo lỗi.
            messagebox.showerror("Cấu hình chưa hợp lệ", str(exc), parent=self.root)
            # Không chạy.
            return
        # Lưu cấu hình, xoá kết quả và biểu đồ cũ.
        self.config, self.result, self.trace = config, None, []
        # Xoá các dòng cũ trong bảng.
        self.table.delete(*self.table.get_children())
        # Xoá cờ dừng của lần trước.
        self.cancel.clear()
        # Khoá ô nhập, bật nút Dừng.
        self._set_running(True)
        # Cập nhật dòng tóm tắt.
        self.summary.set("Đang chạy GA…")

        # Hàm chạy trong luồng nền.
        def worker():
            # Bắt mọi lỗi để giao diện không bị treo.
            try:
                # Chạy GA; mỗi thế hệ gửi một snapshot về hàng đợi; truyền cờ dừng.
                result = run_search(config, "ga", on_progress=lambda snapshot: self.messages.put(("snapshot", snapshot)),
                                    # Hàm kiểm tra người dùng có bấm Dừng không.
                                    should_stop=self.cancel.is_set)
                # Gửi kết quả cuối về giao diện.
                self.messages.put(("finished", result))
            # Có lỗi khi chạy.
            except Exception as exc:
                # Gửi thông báo lỗi về giao diện.
                self.messages.put(("error", str(exc)))

        # Khởi động luồng nền; daemon=True để luồng tự tắt khi đóng cửa sổ.
        threading.Thread(target=worker, daemon=True).start()

    # Mỗi 100 ms đọc tin nhắn từ luồng nền và cập nhật giao diện (chỉ luồng chính được sửa widget).
    def _poll(self):
        # Snapshot mới nhất và dòng bảng mới nhất trong lần đọc này.
        latest = latest_item = None
        # Mỗi lần chỉ xử lý tối đa 200 tin nhắn đang có, phần còn lại để lần sau; nhờ vậy giao diện không đơ và nút Dừng luôn bấm được.
        for _ in range(min(self.messages.qsize(), 200)):
            # Lấy một tin nhắn (chắc chắn có, vì chỉ luồng giao diện lấy tin ra).
            kind, payload = self.messages.get_nowait()
            # Snapshot của một thế hệ.
            if kind == "snapshot":
                # Thêm một dòng vào bảng và nhớ mã dòng đó.
                latest_item = self._add_row(payload)
                # Ghi nhớ để vẽ một lần.
                latest = payload
            # GA đã chạy xong.
            elif kind == "finished":
                # Hiện kết quả cuối.
                self._finished(payload)
            # GA bị lỗi.
            else:
                # Mở khoá giao diện.
                self._set_running(False)
                # Ghi lỗi lên dòng tóm tắt.
                self.summary.set(f"Chưa chạy xong: {payload}")
                # Hiện hộp báo lỗi.
                messagebox.showerror("Không thể hoàn tất", payload, parent=self.root)
        # Có dòng mới thì cuộn bảng xuống dòng cuối (cuộn một lần cho cả nhóm, vì cuộn từng dòng rất chậm).
        if latest_item is not None:
            # Cuộn tới dòng mới nhất.
            self.table.see(latest_item)
        # Đang chạy và có thế hệ mới thì cập nhật hiển thị.
        if latest is not None and self.result is None:
            # Hiện thế hệ mới nhất.
            self._show(latest)
        # Hẹn 100 ms sau đọc tiếp.
        self.root.after(100, self._poll)

    # Thêm một thế hệ vào bảng và vào dữ liệu biểu đồ.
    def _add_row(self, snapshot):
        # Lưu snapshot để vẽ.
        self.trace.append(snapshot)
        # Fitness trung bình (để "—" nếu chưa có quần thể).
        mean = "—" if snapshot.mean_fitness is None else f"{snapshot.mean_fitness:.2f}"
        # Chèn dòng: thế hệ, chuỗi tốt nhất, fitness F/L, fitness trung bình; trả về mã dòng để _poll cuộn tới.
        return self.table.insert("", "end", values=(snapshot.iteration, snapshot.best,
                                                    # Fitness dạng "số ký tự đúng / độ dài".
                                                    f"{snapshot.best_fitness}/{len(self.config.target)}", mean))

    # Hiện một thế hệ: dòng tóm tắt, chuỗi tốt nhất tô màu và biểu đồ.
    def _show(self, snapshot):
        # Độ dài mật khẩu L.
        length = len(self.config.target)
        # Dòng tóm tắt: thế hệ, fitness, số lần đánh giá.
        self.summary.set(f"Thế hệ {snapshot.iteration} · Fitness {snapshot.best_fitness}/{length} · "
                         # Tổng số lần đã tính fitness.
                         f"{snapshot.evaluations:,} lần đánh giá")
        # Mở khoá ô chuỗi để ghi.
        self.best.configure(state="normal")
        # Xoá chuỗi cũ.
        self.best.delete("1.0", "end")
        # Duyệt từng cặp (ký tự đã đoán, ký tự mục tiêu).
        for char, goal in zip(snapshot.best, self.config.target):
            # Ghi ký tự, tô xanh nếu đúng vị trí, xám nếu sai.
            self.best.insert("end", char, "match" if char == goal else "miss")
        # Khoá lại ô chuỗi.
        self.best.configure(state="disabled")
        # Vẽ lại biểu đồ tối đa 2 lần mỗi giây (vẽ tốn thời gian, vẽ dày quá sẽ làm GA chậm lại).
        if perf_counter() - self.last_chart >= 0.5:
            # Vẽ lại biểu đồ.
            self._draw_chart()

    # Vẽ fitness tốt nhất và fitness trung bình quần thể theo thế hệ.
    def _draw_chart(self):
        # Xoá hình cũ.
        self.ax.clear()
        # Chỉ vẽ khi đã có dữ liệu.
        if self.trace:
            # Trục x: số thứ tự thế hệ.
            generations = [snapshot.iteration for snapshot in self.trace]
            # Đường bậc thang fitness tốt nhất.
            self.ax.step(generations, [snapshot.best_fitness for snapshot in self.trace], where="post",
                         # Màu xanh, nét dày.
                         color=TEAL, linewidth=2, label="Tốt nhất")
            # Đường fitness trung bình của quần thể.
            self.ax.plot(generations, [snapshot.mean_fitness or 0 for snapshot in self.trace],
                         # Màu tím nhạt.
                         color="#818cf8", label="Trung bình quần thể")
            # Đường ngang nét đứt tại fitness = L (đoán đúng hết).
            self.ax.axhline(len(self.config.target), color="#94a3b8", linestyle="--", linewidth=1, label="Mục tiêu")
            # Trục y từ 0 đến L.
            self.ax.set_ylim(0, len(self.config.target) + 0.5)
            # Chú thích ở góc dưới phải.
            self.ax.legend(loc="lower right", fontsize=8)
        # Nhãn trục x.
        self.ax.set_xlabel("Thế hệ")
        # Nhãn trục y.
        self.ax.set_ylabel("Fitness")
        # Vạch chia trục y chỉ là số nguyên.
        self.ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        # Lưới mờ.
        self.ax.grid(alpha=0.15)
        # Yêu cầu vẽ lại khi rảnh.
        self.canvas.draw_idle()
        # Ghi lại thời điểm vẽ.
        self.last_chart = perf_counter()

    # Hiện OUTPUT cuối cùng khi GA dừng.
    def _finished(self, result):
        # Lưu kết quả để có thể bấm Lưu.
        self.result = result
        # Hiện thế hệ cuối cùng.
        self._show(result.history[-1])
        # Luôn vẽ biểu đồ đầy đủ khi kết thúc.
        self._draw_chart()
        # Dòng tóm tắt: lý do dừng, số thế hệ, fitness,
        self.summary.set(f"{STOP_REASONS[result.stop_reason]} · thế hệ {result.iterations} · "
                         # fitness cuối,
                         f"fitness {result.best_fitness}/{len(result.config.target)} · "
                         # tổng số lần đánh giá và thời gian chạy.
                         f"{result.evaluations:,} lần đánh giá · {result.elapsed_seconds:.2f} giây")
        # Mở khoá giao diện.
        self._set_running(False)

    # Khoá/mở ô nhập và nút bấm tuỳ theo đang chạy hay không.
    def _set_running(self, running):
        # Duyệt các ô nhập.
        for widget, state in self.inputs:
            # Đang chạy thì khoá, xong thì trả về trạng thái gốc.
            widget.configure(state="disabled" if running else state)
        # Nút Bắt đầu khoá khi đang chạy.
        self.start_button.configure(state="disabled" if running else "normal")
        # Nút Dừng chỉ bật khi đang chạy.
        self.stop_button.configure(state="normal" if running else "disabled")
        # Nút Lưu chỉ bật khi đã có kết quả và không chạy.
        self.save_button.configure(state="normal" if self.result and not running else "disabled")

    # Nút "Lưu kết quả": xuất history.csv, result.json và convergence.png.
    def _save(self):
        # Mở hộp chọn thư mục.
        directory = filedialog.askdirectory(title="Chọn thư mục lưu kết quả", parent=self.root)
        # Người dùng bấm Huỷ.
        if not directory:
            # Không lưu.
            return
        # Thư mục con riêng có dấu thời gian để không ghi đè kết quả cũ.
        destination = Path(directory) / datetime.now().strftime("ga_%Y%m%d_%H%M%S")
        # Bắt lỗi khi ghi file.
        try:
            # Xuất kết quả.
            export_search(self.result, destination)
        # Không ghi được (thiếu quyền, ổ đầy...).
        except OSError as exc:
            # Hiện hộp báo lỗi.
            messagebox.showerror("Không lưu được kết quả", str(exc), parent=self.root)
            # Dừng lại.
            return
        # Báo nơi đã lưu.
        self.summary.set(f"Đã lưu history.csv, result.json, convergence.png vào {destination}")

    # Đóng ứng dụng.
    def _close(self):
        # Báo luồng nền dừng.
        self.cancel.set()
        # Huỷ cửa sổ.
        self.root.destroy()


# Điểm vào khi chạy: python main.py
def main():
    # Tạo cửa sổ gốc Tkinter.
    root = tk.Tk()
    # Dựng ứng dụng trên cửa sổ.
    OptiPassApp(root)
    # Vòng lặp sự kiện: giữ cửa sổ mở và xử lý thao tác của người dùng.
    root.mainloop()


# Chỉ chạy khi file được chạy trực tiếp.
if __name__ == "__main__":
    # Gọi hàm chính.
    main()
