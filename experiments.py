"""Thực nghiệm lặp lại được, xuất CSV/JSON và biểu đồ PNG để đưa vào báo cáo."""

# Cho phép ghi kiểu dữ liệu kiểu mới (vd: "str | Path").
from __future__ import annotations

# argparse: đọc tham số dòng lệnh (--repeats, --sweep, ...).
import argparse
# csv: ghi file CSV.
import csv
# json: ghi file JSON.
import json
# platform: lấy phiên bản Python để ghi vào kết quả.
import platform
# sys: truy cập luồng xuất chuẩn (stdout).
import sys
# asdict: đổi dataclass thành dict; replace: sao chép cấu hình và đổi vài trường.
from dataclasses import asdict, replace
# datetime: lấy thời gian hiện tại để đặt tên thư mục và ghi thời điểm xuất.
from datetime import datetime
# Path: thao tác đường dẫn file/thư mục.
from pathlib import Path
# Random: bộ sinh ngẫu nhiên riêng để tạo chuỗi đích giả lập.
from random import Random
# Các hàm thống kê: trung bình, trung vị, độ lệch chuẩn mẫu.
from statistics import mean, median, stdev

# Lấy các thành phần chính từ genetic_algorithm.py.
from genetic_algorithm import ALGORITHMS, CHARSETS, SearchConfig, SearchResult, run_search


# Ba thuật toán chạy mặc định khi so sánh (vét cạn chỉ thêm khi không gian nhỏ).
DEFAULT_ALGORITHMS = ("ga", "random", "hill")
# Tên các trường cấu hình dùng để gom nhóm thống kê; bỏ "seed" vì mỗi lần lặp có seed khác nhau.
CONFIG_FIELDS = tuple(name for name in SearchConfig.__dataclass_fields__ if name != "seed")


# Sinh chuỗi đích giả lập có độ dài cho trước (dùng khi khảo sát nhiều độ dài).
def experiment_target(seed: int, length: int, alphabet: str) -> str:
    """Chuỗi đích giả lập lấy từ nguồn ngẫu nhiên riêng; seed của các lần chạy (seed + lần lặp) không bao giờ tạo lại nó."""
    # Seed dạng chuỗi "target-<seed>-<độ dài>" tách biệt với seed số nguyên của các lần chạy, nên đích không trùng chuỗi khởi tạo.
    return "".join(Random(f"target-{seed}-{length}").choices(alphabet, k=length))


# Chuyển một SearchResult thành một dòng dữ liệu (dict) để ghi CSV/JSON.
def result_row(result: SearchResult) -> dict:
    # Trả về dict gồm thông tin của lần chạy.
    return {
        # Mã thuật toán.
        "algorithm": result.algorithm,
        # Bung toàn bộ các trường cấu hình (target, alphabet, seed, N, μ, ...).
        **asdict(result.config),
        # Độ dài chuỗi đích L.
        "target_length": len(result.config.target),
        # Số ký tự trong alphabet |A|.
        "alphabet_size": len(result.config.alphabet),
        # Có tìm thấy đích hay không.
        "success": result.success,
        # Chuỗi tốt nhất tìm được.
        "best": result.best,
        # Fitness của chuỗi tốt nhất.
        "best_fitness": result.best_fitness,
        # Số lần đã gọi fitness.
        "evaluations": result.evaluations,
        # Số thế hệ (GA) hoặc số lô (đối chứng).
        "iterations": result.iterations,
        # Thời gian chạy (giây).
        "elapsed_seconds": result.elapsed_seconds,
        # Lý do dừng.
        "stop_reason": result.stop_reason,
    }


# Chạy nhiều lần lặp cho nhiều thuật toán trên cùng cấu hình; trả về danh sách các dòng kết quả.
def run_experiments(config, repeats=10, algorithms=DEFAULT_ALGORITHMS,
                    # on_progress: báo tiến độ cho giao diện; should_stop: kiểm tra yêu cầu dừng.
                    on_progress=None, should_stop=None) -> list[dict]:
    # Kiểm tra cấu hình hợp lệ trước khi chạy.
    config = config.validated()
    # Số lần lặp phải là số nguyên dương.
    if not isinstance(repeats, int) or repeats < 1:
        # Báo lỗi số lần lặp.
        raise ValueError("Số lần lặp phải là số nguyên dương.")
    # Danh sách thuật toán không được rỗng và phải toàn mã hợp lệ.
    if not algorithms or any(name not in ALGORITHMS for name in algorithms):
        # Báo lỗi danh sách thuật toán.
        raise ValueError("Danh sách thuật toán không hợp lệ.")
    # Nơi chứa kết quả từng lần chạy.
    rows = []
    # Tổng số lượt cần chạy, dùng để hiện thanh tiến độ.
    total = repeats * len(algorithms)
    # Lặp theo số lần lặp (mỗi lần lặp dùng một seed).
    for repeat in range(repeats):
        # Trong cùng một lần lặp, chạy lần lượt từng thuật toán (ghép cặp theo seed).
        for algorithm in algorithms:
            # Nếu người dùng đã bấm dừng thì trả về phần đã chạy.
            if should_stop and should_stop():
                # Trả kết quả hiện có.
                return rows
            # Chạy một lần với seed = seed gốc + số thứ tự lần lặp (42, 43, 44, ...).
            result = run_search(replace(config, seed=config.seed + repeat), algorithm,
                                # Truyền hàm dừng để có thể huỷ giữa chừng.
                                should_stop=should_stop)
            # Lưu kết quả lần chạy dưới dạng dòng dữ liệu.
            rows.append(result_row(result))
            # Báo tiến độ (đã xong bao nhiêu / tổng, dòng vừa chạy).
            if on_progress:
                # Gọi callback tiến độ.
                on_progress(len(rows), total, rows[-1])
            # Nếu lần chạy vừa rồi bị huỷ thì dừng toàn bộ thực nghiệm.
            if result.stop_reason == "cancelled":
                # Trả kết quả hiện có (gồm cả lần bị huỷ).
                return rows
    # Chạy xong toàn bộ, trả về mọi dòng kết quả.
    return rows


# Tính thống kê cho từng nhóm (cùng thuật toán và cùng cấu hình).
def summarize(rows: list[dict]) -> list[dict]:
    """Tách riêng các chuỗi đích và cấu hình GA khác nhau; bỏ qua các lần chạy bị huỷ."""
    # Từ điển: khoá nhóm -> danh sách các lần chạy thuộc nhóm đó.
    groups = {}
    # Duyệt từng lần chạy.
    for row in rows:
        # Lần bị huỷ thủ công không đưa vào thống kê.
        if row["stop_reason"] == "cancelled":
            # Bỏ qua lần chạy này.
            continue
        # Khoá nhóm = thuật toán + mọi trường cấu hình trừ seed.
        key = (row["algorithm"], *(row[name] for name in CONFIG_FIELDS))
        # Thêm lần chạy vào nhóm (tạo nhóm mới nếu chưa có).
        groups.setdefault(key, []).append(row)
    # Danh sách kết quả thống kê.
    summaries = []
    # Tính thống kê cho từng nhóm.
    for group in groups.values():
        # Lấy dòng đầu để đọc thông tin cấu hình chung của nhóm.
        first = group[0]
        # Các lần chạy thành công trong nhóm.
        successes = [row for row in group if row["success"]]
        # Số lần đánh giá của mọi lần chạy trong nhóm.
        evaluations = [row["evaluations"] for row in group]
        # Thêm một dòng thống kê.
        summaries.append({
            # Thuật toán của nhóm.
            "algorithm": first["algorithm"],
            # Các trường cấu hình của nhóm.
            **{name: first[name] for name in CONFIG_FIELDS},
            # Số lần chạy hợp lệ.
            "runs": len(group),
            # Số lần thành công.
            "successes": len(successes),
            # Tỷ lệ thành công (0–1).
            "success_rate": len(successes) / len(group),
            # Số đánh giá trung bình trên MỌI lần chạy (gồm lần hết ngân sách), không phải chi phí trung bình để giải được.
            "mean_evaluations_all": mean(evaluations),
            # Độ lệch chuẩn mẫu; chỉ tính được khi có từ 2 lần chạy trở lên.
            "std_evaluations_all": stdev(evaluations) if len(group) > 1 else 0.0,
            # Trung vị số đánh giá của các lần THÀNH CÔNG; None nếu không lần nào thành công.
            "median_evaluations_success": median(row["evaluations"] for row in successes) if successes else None,
            # Số đánh giá nhỏ nhất trong các lần thành công.
            "min_evaluations_success": min(row["evaluations"] for row in successes) if successes else None,
            # Số đánh giá lớn nhất trong các lần thành công.
            "max_evaluations_success": max(row["evaluations"] for row in successes) if successes else None,
            # Thời gian chạy trung bình (giây).
            "mean_seconds_all": mean(row["elapsed_seconds"] for row in group),
            # Fitness tốt nhất trung bình.
            "mean_best_fitness": mean(row["best_fitness"] for row in group),
        })
    # Trả về danh sách thống kê.
    return summaries


# Ghi danh sách dict ra file CSV.
def write_csv(path: Path, rows: list[dict]):
    # Không có dữ liệu thì không ghi.
    if not rows:
        # Báo lỗi chưa có dữ liệu.
        raise ValueError("Chưa có dữ liệu để xuất.")
    # Tạo thư mục cha nếu chưa có.
    path.parent.mkdir(parents=True, exist_ok=True)
    # Mở file ghi; "utf-8-sig" thêm BOM để Excel đọc đúng tiếng Việt.
    with path.open("w", newline="", encoding="utf-8-sig") as output:
        # Bộ ghi CSV; tên cột lấy theo khoá của dòng đầu tiên.
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        # Ghi dòng tiêu đề.
        writer.writeheader()
        # Ghi toàn bộ dữ liệu.
        writer.writerows(rows)


# Vẽ biểu đồ so sánh: trái là tỷ lệ thành công, phải là số đánh giá trung bình ± độ lệch chuẩn.
def draw_comparison(figure, summaries: list[dict]):
    # Xoá nội dung cũ của hình.
    figure.clear()
    # Chia hình thành 2 biểu đồ đặt cạnh nhau.
    left, right = figure.subplots(1, 2)
    # Chưa có dữ liệu thì chỉ hiện dòng hướng dẫn.
    if not summaries:
        # Duyệt cả hai trục.
        for ax in (left, right):
            # Ẩn trục toạ độ.
            ax.set_axis_off()
        # Hiện dòng chữ hướng dẫn ở biểu đồ trái.
        left.text(0.1, 0.5, "Chạy thực nghiệm để xem kết quả", transform=left.transAxes,
                  # Màu xám, cỡ chữ 12.
                  color="#64748b", fontsize=12)
        # Kết thúc, không vẽ gì thêm.
        return
    # Tên ngắn của thuật toán để ghi dưới cột.
    short = {"ga": "Genetic Algorithm", "random": "Ngẫu nhiên", "hill": "Leo đồi", "bruteforce": "Vét cạn"}
    # True nếu có thuật toán xuất hiện nhiều lần (nhiều cấu hình), khi đó cần ghi thêm cấu hình vào nhãn.
    multiple = len({row["algorithm"] for row in summaries}) < len(summaries)
    # Danh sách nhãn cho các cột.
    labels = []
    # Tạo nhãn cho từng dòng thống kê.
    for row in summaries:
        # Nhãn cơ bản là tên ngắn của thuật toán.
        label = short[row["algorithm"]]
        # Nếu có nhiều cấu hình thì thêm L, N, μ để phân biệt.
        if multiple:
            # Xuống dòng rồi ghi thêm cấu hình.
            label += f"\nL={len(row['target'])}, N={row['population_size']}, μ={row['mutation_rate']}"
        # Thêm nhãn vào danh sách.
        labels.append(label)
    # Mỗi thuật toán một màu cố định.
    colors = [{"ga": "#0d9488", "random": "#94a3b8", "hill": "#6366f1", "bruteforce": "#f59e0b"}[row["algorithm"]]
              # Lấy màu theo thuật toán của từng dòng.
              for row in summaries]
    # Vị trí các cột trên trục x: 0, 1, 2, ...
    positions = list(range(len(summaries)))
    # Biểu đồ trái: tỷ lệ thành công (%).
    left.bar(positions, [row["success_rate"] * 100 for row in summaries], color=colors, width=0.6)
    # Tiêu đề, nhãn trục y, giới hạn 0–110%.
    left.set(title="Tỷ lệ thành công", ylabel="% số lần chạy", ylim=(0, 110))
    # Biểu đồ phải: số đánh giá trung bình trên mọi lần chạy.
    right.bar(positions, [row["mean_evaluations_all"] for row in summaries], color=colors, width=0.6,
              # Thanh sai số là độ lệch chuẩn; capsize là độ rộng gạch ngang ở đầu thanh.
              yerr=[row["std_evaluations_all"] for row in summaries], capsize=4)
    # Tiêu đề và nhãn trục y.
    right.set(title="Số đánh giá đã dùng (mọi lần chạy)",
              # Nhãn trục y.
              ylabel="Trung bình ± độ lệch chuẩn")
    # Định dạng chung cho cả hai biểu đồ.
    for ax in (left, right):
        # Đặt nhãn dưới cột; nhiều hơn 4 cột thì xoay chéo 35° cho đỡ chồng chữ.
        ax.set_xticks(positions, labels, rotation=35 if len(labels) > 4 else 0,
                      # Căn lề nhãn và cỡ chữ 9.
                      ha="right" if len(labels) > 4 else "center", fontsize=9)
        # Kẻ lưới ngang mờ.
        ax.grid(axis="y", alpha=0.15)
        # Đặt lưới nằm phía sau cột.
        ax.set_axisbelow(True)
        # Ẩn viền trên và viền phải cho gọn.
        ax.spines[["top", "right"]].set_visible(False)


# Xuất toàn bộ kết quả thực nghiệm: runs.csv, summary.csv, results.json, comparison.png.
def export_experiments(rows: list[dict], directory: str | Path) -> Path:
    # Không có kết quả thì không xuất.
    if not rows:
        # Báo lỗi chưa có kết quả.
        raise ValueError("Chưa có kết quả thực nghiệm.")
    # Đổi đường dẫn sang kiểu Path.
    directory = Path(directory)
    # Tạo thư mục xuất nếu chưa có.
    directory.mkdir(parents=True, exist_ok=True)
    # Tính thống kê theo nhóm.
    summaries = summarize(rows)
    # Ghi dữ liệu từng lần chạy.
    write_csv(directory / "runs.csv", rows)
    # Chỉ ghi summary.csv khi có ít nhất một nhóm (mọi lần đều bị huỷ thì không có).
    if summaries:
        # Ghi bảng thống kê.
        write_csv(directory / "summary.csv", summaries)
    # Nội dung file results.json.
    metadata = {
        # Thời điểm xuất (kèm múi giờ).
        "created_at": datetime.now().astimezone().isoformat(),
        # Phiên bản Python đã dùng.
        "python": platform.python_version(),
        # Các ghi chú quy ước tính toán (ghi bằng tiếng Anh trong file kết quả).
        "notes": [
            # Fitness đếm số vị trí khớp với chuỗi đích đã biết.
            "Fitness counts matching positions against a known target string.",
            # Khởi tạo và con trùng lặp đều tốn lượt đánh giá; tinh hoa giữ nguyên thì dùng lại điểm.
            "Initialization and duplicate offspring consume fitness evaluations; unchanged elites reuse scores.",
            # Mọi thuật toán dùng chung ngân sách tối đa trên mỗi cấu hình.
            "All algorithms share the same maximum fitness evaluation budget per configuration.",
            # GA còn dừng theo số thế hệ tối đa, có thể chưa hết ngân sách.
            "GA also stops at max_generations. Results may finish before the evaluation budget.",
            # Số đánh giá trung bình gồm cả lần không thành công, không phải thời gian trung bình để giải được.
            "mean_evaluations_all includes unsuccessful, budget-limited runs; it is not mean time to solve.",
            # Lần bị huỷ vẫn có trong runs.csv nhưng bị loại khỏi summary.csv.
            "Cancelled runs remain in runs.csv but are excluded from summary.csv.",
            # Lưu chuỗi đích và alphabet để tái lập; chỉ dùng chuỗi giả lập.
            "Target and alphabet are exported for reproducibility; use synthetic targets.",
        ],
        # Dữ liệu gốc từng lần chạy.
        "runs": rows,
        # Bảng thống kê.
        "summary": summaries,
    }
    # Ghi JSON; ensure_ascii=False để giữ nguyên tiếng Việt, indent=2 cho dễ đọc.
    (directory / "results.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    # Import matplotlib ở đây (chỉ khi cần vẽ) để phần còn lại không phụ thuộc thư viện này; Agg vẽ ra ảnh, không mở cửa sổ.
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    # Lớp Figure của matplotlib.
    from matplotlib.figure import Figure

    # Tạo hình; chiều rộng tăng theo số cột để nhãn không bị chồng.
    figure = Figure(figsize=(max(10, len(summaries) * 1.2), 5), layout="constrained")
    # Gắn canvas Agg để hình có thể lưu ra file.
    FigureCanvasAgg(figure)
    # Vẽ biểu đồ so sánh.
    draw_comparison(figure, summaries)
    # Lưu ảnh PNG độ phân giải 180 dpi.
    figure.savefig(directory / "comparison.png", dpi=180)
    # Trả về thư mục đã xuất.
    return directory


# Xuất kết quả của một lần mô phỏng: history.csv, result.json, convergence.png.
def export_search(result: SearchResult, directory: str | Path) -> Path:
    # Đổi đường dẫn sang kiểu Path.
    directory = Path(directory)
    # Tạo thư mục nếu chưa có.
    directory.mkdir(parents=True, exist_ok=True)
    # Ghi lịch sử từng snapshot ra CSV.
    write_csv(directory / "history.csv", [asdict(snapshot) for snapshot in result.history])
    # Ghi kết quả cuối ra JSON.
    (directory / "result.json").write_text(json.dumps(result_row(result), ensure_ascii=False, indent=2), encoding="utf-8")
    # Import backend Agg để vẽ ra ảnh.
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    # Lớp Figure của matplotlib.
    from matplotlib.figure import Figure

    # Tạo hình kích thước 9 x 4,5 inch.
    figure = Figure(figsize=(9, 4.5), layout="constrained")
    # Gắn canvas Agg để lưu được file.
    FigureCanvasAgg(figure)
    # Tạo một trục toạ độ.
    ax = figure.subplots()
    # Vẽ đường bậc thang: trục x là số lần đánh giá, trục y là fitness tốt nhất.
    ax.step([s.evaluations for s in result.history], [s.best_fitness for s in result.history],
            # where="post": giữ nguyên giá trị đến mốc tiếp theo.
            where="post", color="#0d9488", label="Fitness tốt nhất đã gặp")
    # Vẽ đường ngang nét đứt tại y = L (mục tiêu).
    ax.axhline(len(result.config.target), color="#94a3b8", linestyle="--", label="Mục tiêu")
    # Nhãn trục và tiêu đề (tên thuật toán).
    ax.set(xlabel="Số lần đánh giá fitness", ylabel="Số vị trí khớp", title=ALGORITHMS[result.algorithm])
    # Hiện chú thích.
    ax.legend()
    # Kẻ lưới mờ.
    ax.grid(alpha=0.15)
    # Lưu biểu đồ hội tụ ra PNG.
    figure.savefig(directory / "convergence.png", dpi=180)
    # Trả về thư mục đã xuất.
    return directory


# Điểm vào khi chạy từ dòng lệnh: python experiments.py ...
def main():
    # Đặt stdout sang UTF-8 để in được tiếng Việt và ký tự μ trên console Windows.
    if hasattr(sys.stdout, "reconfigure"):
        # Đổi bảng mã đầu ra.
        sys.stdout.reconfigure(encoding="utf-8")
    # Tạo bộ đọc tham số dòng lệnh.
    parser = argparse.ArgumentParser(description="Thực nghiệm mô phỏng tìm chuỗi mục tiêu bằng GA.")
    # Chuỗi mục tiêu.
    parser.add_argument("--target", default="Opti2026")
    # Tập ký tự: digits, lowercase, alnum hoặc ascii.
    parser.add_argument("--charset", choices=CHARSETS, default="alnum")
    # Số lần lặp cho mỗi cấu hình (mặc định 30).
    parser.add_argument("--repeats", type=int, default=30)
    # Ngân sách số lần đánh giá fitness.
    parser.add_argument("--budget", type=int, default=20_000)
    # Kích thước quần thể N.
    parser.add_argument("--population", type=int, default=100)
    # Tỷ lệ đột biến μ.
    parser.add_argument("--mutation", type=float, default=0.04)
    # Seed bắt đầu.
    parser.add_argument("--seed", type=int, default=42)
    # Số thế hệ tối đa của GA.
    parser.add_argument("--max-generations", type=int, default=500)
    # Danh sách thuật toán cần chạy (có thể nhiều).
    parser.add_argument("--algorithms", choices=ALGORITHMS, nargs="+", default=list(DEFAULT_ALGORITHMS))
    # Khảo sát nhiều độ dài: tự sinh chuỗi đích cho từng độ dài.
    parser.add_argument("--lengths", type=int, nargs="+", help="Sinh chuỗi cố định cho từng độ dài, ví dụ 4 6 8 12")
    # Bật khảo sát 9 tổ hợp N × μ cho GA.
    parser.add_argument("--sweep", action="store_true", help="Thử GA với N=50/100/200 và μ=0.01/0.05/0.1")
    # Thư mục xuất kết quả (không ghi thì tự đặt tên theo thời gian).
    parser.add_argument("--output", type=Path)
    # Đọc tham số người dùng nhập.
    args = parser.parse_args()
    # Tạo cấu hình gốc từ các tham số.
    base = SearchConfig(target=args.target, alphabet=CHARSETS[args.charset], seed=args.seed,
                        # Ngân sách, N và μ.
                        max_evaluations=args.budget, population_size=args.population,
                        # μ và số thế hệ tối đa.
                        mutation_rate=args.mutation, max_generations=args.max_generations)
    # Nơi gom kết quả của mọi kịch bản.
    rows = []
    # Bắt lỗi cấu hình để in thông báo gọn thay vì traceback.
    try:
        # Độ dài khảo sát phải trong khoảng 1–64.
        if args.lengths and any(length < 1 or length > 64 for length in args.lengths):
            # Báo lỗi độ dài.
            raise ValueError("Độ dài thực nghiệm phải trong khoảng 1 đến 64.")
        # Không dùng --lengths thì chỉ có chuỗi --target; ngược lại sinh một chuỗi đích cho mỗi độ dài.
        targets = [args.target] if not args.lengths else [
            # dict.fromkeys bỏ độ dài bị nhập trùng nhưng giữ thứ tự.
            experiment_target(args.seed, length, base.alphabet) for length in dict.fromkeys(args.lengths)
        ]
        # Chạy lần lượt cho từng chuỗi đích.
        for target in targets:
            # Cấu hình cho chuỗi đích này (đã kiểm tra hợp lệ).
            config = replace(base, target=target).validated()
            # Mặc định chỉ có một kịch bản: cấu hình này với các thuật toán đã chọn.
            scenarios = [(config, tuple(args.algorithms))]
            # Chế độ khảo sát tham số.
            if args.sweep:
                # Khảo sát tham số GA nên bắt buộc phải có GA.
                if "ga" not in args.algorithms:
                    # Báo lỗi thiếu GA.
                    raise ValueError("Chế độ --sweep cần có thuật toán ga.")
                # Tạo 9 kịch bản GA: N ∈ {50, 100, 200} × μ ∈ {0,01; 0,05; 0,1}.
                scenarios = [(replace(config, population_size=n, mutation_rate=mu), ("ga",))
                             # Hai vòng lặp lồng nhau tạo tổ hợp N × μ.
                             for n in (50, 100, 200) for mu in (0.01, 0.05, 0.1)]
                # Các thuật toán đối chứng (mọi thuật toán trừ GA).
                baselines = tuple(a for a in args.algorithms if a != "ga")
                # Đối chứng chỉ chạy một lần với cấu hình gốc (N, μ không ảnh hưởng đến chúng).
                if baselines:
                    # Thêm kịch bản đối chứng.
                    scenarios.append((config, baselines))
            # Chạy từng kịch bản.
            for scenario, algorithms in scenarios:
                # In tiến độ ra màn hình.
                print(f"L={len(target)}, N={scenario.population_size}, μ={scenario.mutation_rate}, {','.join(algorithms)}")
                # Chạy thực nghiệm và gom kết quả.
                rows.extend(run_experiments(scenario, args.repeats, algorithms))
        # Thư mục xuất: dùng --output nếu có, không thì outputs/experiment_<thời gian>.
        destination = args.output or Path("outputs") / datetime.now().strftime("experiment_%Y%m%d_%H%M%S_%f")
        # Xuất CSV, JSON và PNG.
        export_experiments(rows, destination)
    # Lỗi cấu hình.
    except ValueError as exc:
        # In lỗi theo chuẩn argparse rồi thoát.
        parser.error(str(exc))
    # Báo số lần chạy đã lưu và đường dẫn đầy đủ của thư mục kết quả.
    print(f"Đã lưu {len(rows)} lần chạy vào {destination.resolve()}")


# Chỉ chạy main() khi file được chạy trực tiếp, không chạy khi được import từ file khác.
if __name__ == "__main__":
    # Gọi hàm chính.
    main()
