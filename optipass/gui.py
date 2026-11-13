"""Giao diện demo GA. Bấm Run trong VS Code hoặc chạy: python optipass/gui.py."""

from __future__ import annotations

import tkinter as tk
import sys
# unicodedata: chuẩn hoá chữ có dấu về dạng dựng sẵn (NFC) để mỗi chữ có dấu là 1 ký tự.
import unicodedata
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from queue import Empty, Queue
from threading import Event, Thread
from tkinter import ttk

if __name__ == "__main__" and not __package__:
    # Cho phép bấm Run trực tiếp mà vẫn nạp cùng một gói như lệnh python -m optipass.gui.
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = "optipass"

from .genetic_algorithm import (
    CHARSETS, PRESETS, STOP_REASONS, SearchConfig, SearchResult, Snapshot,
    export_result, match_positions, preset_config, roulette_probabilities, run_search, smallest_charset,
)


SPEEDS = {"200 ms / thế hệ": 0.2, "500 ms / thế hệ": 0.5, "Không chờ": 0.0}
AUTO_CHARSET = "Tự động"
CHARSET_DESCRIPTIONS = {
    "digits": "chữ số 0–9",
    "lowercase": "chữ thường a–z, không dấu",
    "alnum": "chữ HOA/thường và số; không có dấu cách",
    "ascii": "chữ HOA/thường không dấu, số, dấu câu và dấu cách",
    "vietnamese": "chữ Việt HOA/thường có dấu, số, dấu câu và dấu cách",
}
DEFAULTS = {
    "preset": "enhanced", "target": "Hello World", "charset": AUTO_CHARSET, "population": "100",
    "mutation": "0.04", "crossover": "0.85", "generations": "500", "seed": "42",
    "elitism": "2",
}


def resolve_charset(target: str, choice: str) -> str:
    """Resolve the automatic choice without changing a manually selected alphabet."""
    if choice == AUTO_CHARSET:
        name = smallest_charset(target)
        if name is None:
            raise ValueError("Mật khẩu có ký tự chưa hỗ trợ. Hiện hỗ trợ chữ tiếng Việt hoa/thường, "
                             "số, dấu câu và dấu cách.")
        return name
    if choice not in CHARSETS:
        raise ValueError("Hãy chọn Tự động hoặc một tập ký tự trong danh sách.")
    return choice


def make_config(values: dict[str, str]) -> SearchConfig:
    """Validate form values before starting a worker thread."""
    target = unicodedata.normalize("NFC", values["target"])
    charset = resolve_charset(target, values["charset"])
    try:
        population = int(values["population"])
        base = preset_config(values.get("preset", "enhanced"))
        config = replace(base,
            # Mật khẩu (chuẩn hoá NFC) và tập ký tự người dùng chọn.
            target=target, alphabet=CHARSETS[charset],
            population_size=population, mutation_rate=float(values["mutation"].replace(",", ".")),
            crossover_rate=float(values["crossover"].replace(",", ".")),
            max_generations=int(values["generations"]), seed=int(values["seed"]),
            max_evaluations=population * (int(values["generations"]) + 1),
            elitism=int(values.get("elitism", str(base.elitism))),
        )
    except ValueError as exc:
        raise ValueError("Kiểm tra tham số: N, thế hệ và seed là số nguyên; tỷ lệ là số thập phân.") from exc
    config.check()
    return config


def describe_reproduction(snapshot: Snapshot) -> str:
    """Explain an actual child; do not invent an illustrative mating."""
    example = snapshot.reproduction
    if example is None:
        return ("THẾ HỆ 0 — KHỞI TẠO\n\n"
                "Mỗi ký tự là một gene. Một chuỗi là một nhiễm sắc thể (cá thể).\n\n"
                "Sinh ngẫu nhiên n cá thể, rồi đếm số ký tự đúng vị trí để tính fitness.\n\n"
                "Chưa có chọn cha mẹ, lai ghép hoặc đột biến ở bước khởi tạo.")
    point = example.crossover_point
    def chromosome(value):
        return repr(value[:point] + " | " + value[point:] if point is not None else value)
    def probability(value):
        return f" · p={value:.2%}" if value is not None else ""
    crossover = (f"Cắt sau gene {point}. Ghép đầu cha + đuôi mẹ." if point is not None else
                 "Lai đều: lấy gene từ cha hoặc mẹ." if example.crossed else
                 "Không lai trong lượt này; sao chép cha để đột biến.")
    positions = ", ".join(str(index + 1) for index in example.mutation_positions) or "không có ký tự thay đổi"
    return (
        f"MỘT CÁ THỂ CON THẬT — THẾ HỆ {snapshot.generation}\n"
        f"Cha mẹ lấy từ thế hệ {snapshot.generation - 1} (bảng bên trái).\n\n"
        f"1. CHỌN LỌC\nCha: {chromosome(example.parent_a)}\n"
        f"Fitness={example.parent_a_fitness}{probability(example.parent_a_probability)}\n"
        f"Mẹ : {chromosome(example.parent_b)}\n"
        f"Fitness={example.parent_b_fitness}{probability(example.parent_b_probability)}\n\n"
        f"2. LAI GHÉP\n{crossover}\nTrước đột biến: {chromosome(example.before_mutation)}\n\n"
        f"3. ĐỘT BIẾN\nSau đột biến: {example.child!r}\nVị trí đổi (từ 1): {positions}\n\n"
        f"4. ĐÁNH GIÁ & THAY THẾ\nFitness con = {example.child_fitness}. Con được thêm vào thế hệ mới.\n"
        "Các vị trí đổi ghi nhận sự thay đổi thật, không tính lần chọn lại đúng ký tự cũ."
    )


class SearchCancelled(Exception):
    """Interrupt at a generation boundary without changing the GA operators."""


class OptiPassApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("OptiPass GA — Buổi 8 · Giải thuật di truyền")
        root.geometry(f"1140x{min(850, max(680, root.winfo_screenheight() - 100))}")
        root.minsize(980, 660)
        root.configure(background="#f5f7fa")
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.events: Queue = Queue()
        self.cancel = Event()
        self.running = False
        self.result: SearchResult | None = None
        self.config: SearchConfig | None = None
        self.history: list[Snapshot] = []
        self.variables = {key: tk.StringVar(value=value) for key, value in DEFAULTS.items()}
        self.charset_hint = tk.StringVar()
        self.preset_label = tk.StringVar(value=PRESETS[DEFAULTS["preset"]])
        self.mode_description = tk.StringVar()
        self.generation_choice = tk.StringVar(value="0")
        self.follow_latest = tk.BooleanVar(value=True)
        self.population_summary = tk.StringVar(value="Quần thể sẽ xuất hiện sau khi khởi tạo.")
        self.speed = tk.StringVar(value=next(iter(SPEEDS)))
        self.status = tk.StringVar(value="Nhập mật khẩu mục tiêu rồi bấm Chạy GA. Tập ký tự được tự nhận diện.")
        self.best = tk.StringVar(value="—")
        self.matches = tk.StringVar(value="^ đúng vị trí · . chưa đúng")
        self.metrics = tk.StringVar(value="Fitness: —     Thế hệ: —     Số lần đánh giá: —")
        self.fields: list[ttk.Widget] = []
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TFrame", background="#f5f7fa")
        style.configure("TLabel", background="#f5f7fa", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10), padding=(12, 7))
        style.configure("Run.TButton", background="#245aca", foreground="white")
        style.map("Run.TButton", background=[("active", "#1947ac"), ("disabled", "#b1bdd2")])
        style.configure("Treeview", rowheight=27, font=("Consolas", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("GA.Horizontal.TProgressbar", background="#245aca", troughcolor="#e5eaf2")

        body = ttk.Frame(root, padding=16)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(4, weight=1)
        header = ttk.Frame(body)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        ttk.Label(header, text="Giải thuật di truyền · Đoán mật khẩu", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(header, text="Buổi 8: Khởi tạo → Fitness → Điều kiện dừng → Chọn lọc → Lai ghép → Đột biến → Lặp",
                  foreground="#596678").pack(anchor="w", pady=(5, 0))
        presets = ttk.Frame(header)
        presets.pack(fill="x", pady=(7, 0))
        ttk.Label(presets, text="Chế độ bài học").pack(side="left", padx=(0, 8))
        preset = ttk.Combobox(presets, textvariable=self.preset_label,
                              values=[PRESETS[key] for key in ("slide", "enhanced")], state="readonly", width=19)
        preset.pack(side="left")
        preset.bind("<<ComboboxSelected>>", self.apply_preset)
        self.fields.append(preset)
        ttk.Label(presets, textvariable=self.mode_description, foreground="#596678").pack(side="left", padx=12)

        form = ttk.Frame(body)
        form.grid(row=1, column=0, sticky="ew")
        for column in range(6):
            form.columnconfigure(column, weight=1)
        self.password_entry = self.field(form, "Mật khẩu mục tiêu", "target", 0, 0, span=3)
        self.field(form, "Tập ký tự", "charset", 0, 3, span=1, choices=[AUTO_CHARSET, *CHARSETS])
        ttk.Label(form, text="Nhịp hiển thị").grid(row=0, column=4, columnspan=2, sticky="w")
        speed = ttk.Combobox(form, textvariable=self.speed, values=list(SPEEDS), state="readonly", width=20)
        speed.grid(row=1, column=4, columnspan=2, sticky="ew", padx=(0, 8), pady=(4, 10))
        self.fields.append(speed)
        for column, (label, key) in enumerate([
            ("Quần thể N", "population"), ("Tỷ lệ lai ghép", "crossover"),
            ("Đột biến / ký tự", "mutation"), ("Thế hệ tối đa", "generations"), ("Seed", "seed"),
            ("Giữ tốt nhất E", "elitism"),
        ]):
            self.field(form, label, key, 2, column)
        ttk.Label(form, textvariable=self.charset_hint, wraplength=1040,
                  font=("Segoe UI", 9), foreground="#596678").grid(
                      row=4, column=0, columnspan=6, sticky="ew", pady=(0, 6))

        actions = ttk.Frame(body)
        actions.grid(row=2, column=0, sticky="ew", pady=(3, 8))
        self.run_button = ttk.Button(actions, text="Chạy GA", style="Run.TButton", command=self.start)
        self.run_button.pack(side="left")
        self.stop_button = ttk.Button(actions, text="Dừng", command=self.stop, state="disabled")
        self.stop_button.pack(side="left", padx=8)
        self.save_button = ttk.Button(actions, text="Lưu kết quả", command=self.save, state="disabled")
        self.save_button.pack(side="left")

        current = ttk.Frame(body)
        self.current_panel = current
        current.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        ttk.Label(current, text="CHUỖI TỐT NHẤT ĐÃ GẶP", foreground="#596678", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        ttk.Entry(current, textvariable=self.best, state="readonly", font=("Consolas", 18)).pack(fill="x", pady=(4, 3))
        ttk.Label(current, textvariable=self.matches, font=("Consolas", 10), foreground="#245aca").pack(anchor="w")
        ttk.Label(current, textvariable=self.metrics, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(4, 3))
        self.progress = ttk.Progressbar(current, maximum=100, style="GA.Horizontal.TProgressbar")
        self.progress.pack(fill="x")

        self.notebook = ttk.Notebook(body)
        self.notebook.grid(row=4, column=0, sticky="nsew", pady=(0, 8))
        overview = ttk.Frame(self.notebook)
        self.notebook.add(overview, text="Hội tụ & lịch sử")
        content = ttk.Panedwindow(overview, orient="horizontal")
        content.pack(fill="both", expand=True)
        self.chart = tk.Canvas(content, background="white", width=340, height=190,
                               highlightthickness=1, highlightbackground="#d8dfe8")
        content.add(self.chart, weight=1)
        self.chart.bind("<Configure>", lambda _: self.draw_chart())
        table = ttk.Frame(content)
        content.add(table, weight=2)
        table.rowconfigure(0, weight=1)
        table.columnconfigure(0, weight=1)
        self.table = ttk.Treeview(table, columns=("generation", "best", "fitness", "mean", "evaluations"),
                                  show="headings", height=6)
        for key, label, width in [
            ("generation", "Thế hệ", 65), ("best", "Chuỗi đoán tốt nhất", 250),
            ("fitness", "Fitness", 70), ("mean", "Fitness TB", 85), ("evaluations", "Lần đánh giá", 100),
        ]:
            self.table.heading(key, text=label)
            self.table.column(key, width=width, minwidth=65, anchor="w" if key == "best" else "center")
        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.table.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(table, orient="horizontal", command=self.table.xview)
        horizontal.grid(row=1, column=0, sticky="ew")
        self.table.configure(yscrollcommand=scrollbar.set, xscrollcommand=horizontal.set)
        self.table.bind("<<TreeviewSelect>>", self.inspect_generation)
        self.build_details()
        self.notebook.bind("<<NotebookTabChanged>>", self.change_tab)
        ttk.Label(body, textvariable=self.status, wraplength=1040).grid(row=5, column=0, sticky="ew", pady=(6, 3))
        ttk.Label(body, text="Mô phỏng: mật khẩu đích dùng để chấm fitness. GA tự sinh và tiến hóa các chuỗi đoán.",
                  font=("Segoe UI", 9), foreground="#596678").grid(row=6, column=0, sticky="w")
        self.password_entry.focus_set()
        self.update_mode_description()
        self.variables["target"].trace_add("write", self.update_charset_hint)
        self.variables["charset"].trace_add("write", self.update_charset_hint)
        self.update_charset_hint()
        root.after(40, self.poll)

    def update_charset_hint(self, *_):
        target = unicodedata.normalize("NFC", self.variables["target"].get())
        if not target:
            self.charset_hint.set("Nhập mật khẩu để tự nhận diện tập ký tự, gồm chữ Việt HOA/thường có dấu.")
            return
        try:
            name = resolve_charset(target, self.variables["charset"].get())
        except ValueError as exc:
            self.charset_hint.set(str(exc))
            return
        missing = set(target) - set(CHARSETS[name])
        if missing:
            names = ", ".join("dấu cách" if char == " " else repr(char) for char in sorted(missing))
            self.charset_hint.set(f"Tập {name} thiếu: {names}. Chọn Tự động để nhận diện tập phù hợp.")
            return
        prefix = "Tự nhận diện" if self.variables["charset"].get() == AUTO_CHARSET else "Đang dùng"
        self.charset_hint.set(f"{prefix}: {name} ({len(CHARSETS[name])} ký tự) · "
                              f"{CHARSET_DESCRIPTIONS[name]}. Phân biệt chữ HOA/thường.")

    def update_mode_description(self):
        self.mode_description.set("Mẫu: roulette · bỏ lai ghép · E=0 (slide 12)" if
                                  self.variables["preset"].get() == "slide" else
                                  "Mẫu: roulette · lai một điểm · giữ 2 cá thể tốt")

    def change_tab(self, _=None):
        if self.notebook.index("current") == 1:
            self.current_panel.grid_remove()
        else:
            self.current_panel.grid()

    def apply_preset(self, _=None):
        name = next(key for key in ("slide", "enhanced") if PRESETS[key] == self.preset_label.get())
        config = preset_config(name)
        for key, value in {"preset": name, "target": config.target, "charset": AUTO_CHARSET,
                           "crossover": str(config.crossover_rate), "elitism": str(config.elitism)}.items():
            self.variables[key].set(value)
        self.update_mode_description()

    def build_details(self):
        details = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(details, text="Quần thể & toán tử GA")
        toolbar = ttk.Frame(details)
        toolbar.pack(fill="x", pady=(0, 6))
        ttk.Label(toolbar, text="Xem thế hệ").pack(side="left")
        self.generation_picker = ttk.Combobox(toolbar, textvariable=self.generation_choice,
                                              values=["0"], state="readonly", width=7)
        self.generation_picker.pack(side="left", padx=8)
        self.generation_picker.bind("<<ComboboxSelected>>", self.choose_generation)
        ttk.Checkbutton(toolbar, text="Theo dõi thế hệ mới", variable=self.follow_latest,
                        command=self.choose_generation).pack(side="left")
        ttk.Label(details, textvariable=self.population_summary, wraplength=1030).pack(fill="x", pady=(0, 6))
        panes = ttk.Panedwindow(details, orient="horizontal")
        panes.pack(fill="both", expand=True)
        population = ttk.Frame(panes)
        population.rowconfigure(0, weight=1)
        population.columnconfigure(0, weight=1)
        panes.add(population, weight=1)
        self.population_table = ttk.Treeview(population, columns=("id", "chromosome", "fitness", "p", "expected"),
                                             show="headings", height=6)
        for key, label, width in [("id", "Cá thể", 55), ("chromosome", "Nhiễm sắc thể", 190),
                                  ("fitness", "Fitness", 65), ("p", "pᵢ", 75), ("expected", "n·pᵢ", 65)]:
            self.population_table.heading(key, text=label)
            self.population_table.column(key, width=width, minwidth=50,
                                         anchor="w" if key == "chromosome" else "center")
        self.population_table.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(population, orient="vertical", command=self.population_table.yview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(population, orient="horizontal", command=self.population_table.xview)
        horizontal.grid(row=1, column=0, sticky="ew")
        self.population_table.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        trace = ttk.Frame(panes)
        trace.rowconfigure(0, weight=1)
        trace.columnconfigure(0, weight=1)
        panes.add(trace, weight=1)
        self.trace = tk.Text(trace, font=("Consolas", 10), wrap="word", state="disabled",
                             background="white", foreground="#253348", relief="flat", padx=10, pady=8, width=45)
        self.trace.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(trace, orient="vertical", command=self.trace.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.trace.configure(yscrollcommand=scroll.set)
        ttk.Label(details, text="pᵢ = fᵢ / Σf. Khi Σf = 0, chọn đều. n·pᵢ là kỳ vọng của n lượt chọn, không phải số con thực tế.",
                  font=("Segoe UI", 9), foreground="#596678").pack(fill="x", pady=(6, 0))

    def choose_generation(self, event=None):
        if not self.history:
            return
        if event is not None:
            self.follow_latest.set(False)
        index = self.history[-1].generation if self.follow_latest.get() else int(self.generation_choice.get())
        self.show_details(self.history[index])

    def inspect_generation(self, _=None):
        selected = self.table.selection()
        if selected:
            self.follow_latest.set(False)
            self.show_details(self.history[int(selected[0])])

    def show_details(self, snapshot: Snapshot):
        self.generation_choice.set(str(snapshot.generation))
        source = self.history[max(0, snapshot.generation - 1)]
        population = source.population
        probabilities = roulette_probabilities(population)
        self.population_table.delete(*self.population_table.get_children())
        ranked = sorted(enumerate(population), key=lambda item: item[1][1], reverse=True)
        for index, (candidate, score) in ranked:
            probability = probabilities[index]
            self.population_table.insert("", "end", values=(index + 1, repr(candidate), score,
                                         f"{probability:.2%}", f"{len(population) * probability:.2f}"))
        total = sum(score for _, score in population)
        self.population_summary.set(f"Đích: {self.config.target!r}. Quần thể thế hệ {source.generation}: n={len(population)}, Σf={total}. " +
                                    (f"Chọn cha mẹ từ bảng này để sinh thế hệ {snapshot.generation}." if snapshot.generation else
                                     "Khởi tạo ngẫu nhiên và tính độ thích nghi."))
        self.trace.configure(state="normal")
        self.trace.delete("1.0", "end")
        self.trace.insert("1.0", describe_reproduction(snapshot))
        self.trace.configure(state="disabled")

    def field(self, parent, label, key, row, column, *, span=1, choices=None):
        ttk.Label(parent, text=label).grid(row=row, column=column, columnspan=span, sticky="w")
        widget = (ttk.Combobox(parent, textvariable=self.variables[key], values=choices, state="readonly", width=14)
                  if choices else ttk.Entry(parent, textvariable=self.variables[key], width=14))
        widget.grid(row=row + 1, column=column, columnspan=span, sticky="ew", padx=(0, 8), pady=(4, 6))
        self.fields.append(widget)
        return widget

    def start(self):
        if self.running:
            return
        try:
            config = make_config({key: value.get() for key, value in self.variables.items()})
        except ValueError as exc:
            self.status.set(f"Chưa chạy: {exc}")
            return
        self.config = config
        self.result = None
        self.history.clear()
        self.follow_latest.set(True)
        self.generation_choice.set("0")
        self.generation_picker.configure(values=["0"])
        self.table.delete(*self.table.get_children())
        self.best.set("Đang khởi tạo quần thể…")
        self.matches.set("^ đúng vị trí · . chưa đúng")
        self.metrics.set("Fitness: —     Thế hệ: 0     Số lần đánh giá: 0")
        self.progress["value"] = 0
        self.draw_chart()
        self.cancel.clear()
        self.set_running(True)
        self.status.set("GA đang chạy · đang khởi tạo quần thể và đánh giá fitness.")
        Thread(target=self.search, args=(config, SPEEDS[self.speed.get()]), daemon=True).start()

    def search(self, config: SearchConfig, delay: float):
        def observe(snapshot: Snapshot):
            if self.cancel.is_set():
                raise SearchCancelled
            self.events.put(("generation", snapshot))
            if snapshot.best_fitness < len(config.target) and self.cancel.wait(delay):
                raise SearchCancelled

        try:
            result = run_search(config, on_generation=observe, capture_details=True)
            self.events.put(("finished", result))
        except SearchCancelled:
            self.events.put(("cancelled", None))
        except Exception as exc:
            self.events.put(("error", str(exc)))

    def poll(self):
        changed = False
        for _ in range(100):
            try:
                kind, payload = self.events.get_nowait()
            except Empty:
                break
            if kind == "generation":
                self.history.append(payload)
                self.show_snapshot(payload)
                changed = True
            elif kind == "finished":
                self.result = payload
                self.set_running(False)
                self.save_button.configure(state="normal")
                self.status.set(f"{STOP_REASONS[payload.stop_reason]} · {payload.generations} thế hệ · {payload.evaluations:,} lần đánh giá.")
            else:
                self.set_running(False)
                self.status.set("Đã dừng theo yêu cầu. Có thể sửa cấu hình và chạy lại."
                                if kind == "cancelled" else f"Không chạy được: {payload}")
        if changed:
            self.draw_chart()
        self.root.after(40, self.poll)

    def show_snapshot(self, snapshot: Snapshot):
        length = len(self.config.target)
        self.best.set(snapshot.best)
        self.matches.set(match_positions(snapshot.best, self.config.target) + "  (^ đúng vị trí · . chưa đúng)")
        self.metrics.set(f"Fitness: {snapshot.best_fitness}/{length}     Thế hệ: {snapshot.generation}     Số lần đánh giá: {snapshot.evaluations:,}")
        self.progress["value"] = 100 * snapshot.best_fitness / length
        item = self.table.insert("", "end", iid=str(snapshot.generation), values=(snapshot.generation, snapshot.best,
                                 f"{snapshot.best_fitness}/{length}", f"{snapshot.mean_fitness:.2f}", f"{snapshot.evaluations:,}"))
        self.table.see(item)
        self.generation_picker.configure(values=[str(row.generation) for row in self.history])
        if self.follow_latest.get():
            self.show_details(snapshot)
        if self.running:
            self.status.set(f"GA đang chạy · roulette · xác suất lai={self.config.crossover_rate:g} · "
                            f"đột biến={self.config.mutation_rate:g} · giữ E={self.config.elitism}.")

    def draw_chart(self):
        canvas = self.chart
        canvas.delete("all")
        width, height = max(canvas.winfo_width(), 300), max(canvas.winfo_height(), 100)
        canvas.create_text(16, 16, anchor="w", text="Fitness theo thế hệ", font=("Segoe UI", 11, "bold"), fill="#253348")
        if not self.history:
            canvas.create_text(width / 2, height / 2, text="Bấm Chạy GA để theo dõi quá trình tiến hóa.", fill="#596678")
            return
        compact = width < 550
        left, right, top, bottom = 58, width - 25, 60 if compact else 42, height - 42
        length = len(self.config.target)
        generations = max(1, self.history[-1].generation)
        for index in range(5):
            score = length * index / 4
            y = bottom - (bottom - top) * index / 4
            canvas.create_line(left, y, right, y, fill="#e6ebf2")
            canvas.create_text(left - 9, y, anchor="e", text=f"{score:g}", fill="#596678")
        for generation in sorted({round(generations * index / 4) for index in range(5)}):
            x = left + (right - left) * generation / generations
            canvas.create_text(x, bottom + 12, text=str(generation), fill="#596678")
        canvas.create_text(14, (top + bottom) / 2, text="Fitness (vị trí)", angle=90, fill="#596678", font=("Segoe UI", 8))
        canvas.create_text((left + right) / 2, height - 12, text="Thế hệ", fill="#596678", font=("Segoe UI", 9))
        for field, color, label, offset, compact_x in [
            ("best_fitness", "#245aca", "Tốt nhất đã gặp", 250, 58), ("mean_fitness", "#8b97a8", "TB quần thể", 125, 200),
        ]:
            points = [(left + (right - left) * row.generation / generations,
                       bottom - (bottom - top) * getattr(row, field) / length) for row in self.history]
            if len(points) > 1:
                canvas.create_line(*[coordinate for point in points for coordinate in point], fill=color, width=2)
            x, y = points[-1]
            canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=color, outline=color)
            canvas.create_text(compact_x if compact else width - offset, 36 if compact else 16,
                               anchor="w", text="━ " + label, fill=color, font=("Segoe UI", 9))

    def set_running(self, running: bool):
        self.running = running
        self.run_button.configure(state="disabled" if running else "normal")
        self.stop_button.configure(state="normal" if running else "disabled")
        self.save_button.configure(state="disabled")
        for field in self.fields:
            field.configure(state="disabled" if running else "readonly" if isinstance(field, ttk.Combobox) else "normal")

    def stop(self):
        if self.running:
            self.cancel.set()
            self.stop_button.configure(state="disabled")
            self.status.set("Đang dừng sau thế hệ hiện tại…")

    def save(self):
        if self.result is None or self.running:
            return
        directory = Path(__file__).resolve().parent.parent / "outputs" / datetime.now().strftime("gui_%Y%m%d_%H%M%S_%f")
        try:
            export_result(self.result, directory)
        except OSError as exc:
            self.status.set(f"Không lưu được kết quả: {exc}")
            return
        self.status.set(f"Đã lưu report.txt, history.csv và result.json vào {directory}")

    def close(self):
        self.cancel.set()
        self.root.destroy()


def main():
    root = tk.Tk()
    OptiPassApp(root)
    if root.tk.call("tk", "windowingsystem") == "win32":
        root.state("zoomed")
    root.mainloop()


if __name__ == "__main__":
    main()
