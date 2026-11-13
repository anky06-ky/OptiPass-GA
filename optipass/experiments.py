"""Đánh giá GA đoán mật khẩu và khảo sát tham số; có thể bật thêm thuật toán đối chứng.

Bấm Run trong VS Code hoặc chạy: python optipass/experiments.py
Vẫn hỗ trợ: python -m optipass.experiments   (xem tham số với --help)
"""

# Cho phép ghi kiểu dữ liệu kiểu mới (vd: "list[dict]").
from __future__ import annotations

# argparse: đọc tham số dòng lệnh (--repeats, --sweep, ...).
import argparse
# csv: ghi file CSV.
import csv
# sys: đổi bảng mã đầu ra sang UTF-8 để in tiếng Việt trên Windows.
import sys
# unicodedata: chuẩn hoá chữ có dấu về dạng dựng sẵn (NFC) để mỗi chữ có dấu là 1 ký tự.
import unicodedata
# replace: sao chép cấu hình và đổi vài trường (seed, N, μ).
from dataclasses import replace
# datetime: đặt tên thư mục kết quả theo thời gian.
from datetime import datetime
# Path: thao tác đường dẫn file/thư mục.
from pathlib import Path
# mean: trung bình; median: trung vị.
from statistics import mean, median

# Figure: hình vẽ của matplotlib, lưu thẳng ra file PNG mà không mở cửa sổ.
from matplotlib.figure import Figure

# Lấy các thành phần chính từ genetic_algorithm.py.
if __name__ == "__main__" and not __package__:
    # Khi bấm Run trực tiếp, thêm thư mục dự án để Python tìm được gói optipass.
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = "optipass"

from .genetic_algorithm import ALGORITHMS, CHARSETS, PRESETS, SearchConfig, charset_for, preset_config, run_search


# Mặc định chỉ đánh giá GA, đúng trọng tâm đồ án đoán mật khẩu.
DEFAULT_ALGORITHMS = ("ga",)
# Mỗi thuật toán một màu cố định trên biểu đồ.
COLORS = {"ga": "#0d9488", "random": "#94a3b8", "hill": "#6366f1", "bruteforce": "#f59e0b"}


# Chạy mỗi thuật toán `repeats` lần với seed 42, 43, 44, ...; trả về danh sách các dòng kết quả.
def run_experiments(config: SearchConfig, repeats: int, algorithms) -> list[dict]:
    # Nơi chứa kết quả từng lần chạy.
    rows = []
    # Lặp theo số lần lặp (mỗi lần lặp dùng một seed).
    for repeat in range(repeats):
        # Trong cùng một lần lặp, chạy lần lượt từng thuật toán với cùng seed.
        for algorithm in algorithms:
            # Chạy một lần với seed = seed gốc + số thứ tự lần lặp.
            result = run_search(replace(config, seed=config.seed + repeat), algorithm)
            # N và μ chỉ có nghĩa với GA; đối chứng để trống.
            ga = algorithm == "ga"
            # Lưu kết quả lần chạy thành một dòng dữ liệu.
            rows.append({
                # Mã thuật toán.
                "algorithm": algorithm,
                # Chuỗi mục tiêu.
                "target": config.target,
                "alphabet": config.alphabet,
                # Seed của lần chạy.
                "seed": result.config.seed,
                # Kích thước quần thể N (chỉ GA).
                "population_size": config.population_size if ga else None,
                # Tỷ lệ đột biến μ (chỉ GA).
                "mutation_rate": config.mutation_rate if ga else None,
                "selection_method": config.selection_method if ga else None,
                "crossover_method": config.crossover_method if ga else None,
                "crossover_rate": config.crossover_rate if ga else None,
                "elitism": config.elitism if ga else None,
                # Ngân sách số lần đánh giá.
                "max_evaluations": config.max_evaluations,
                # Có tìm thấy đích hay không.
                "success": result.success,
                # Chuỗi tốt nhất tìm được.
                "best": result.best,
                # Fitness của chuỗi tốt nhất.
                "best_fitness": result.best_fitness,
                # Số lần đã gọi fitness.
                "evaluations": result.evaluations,
                # Số thế hệ (chỉ GA).
                "generations": result.generations,
                # Lý do dừng.
                "stop_reason": result.stop_reason,
            })
    # Trả về mọi dòng kết quả.
    return rows


# Thống kê theo từng nhóm (cùng thuật toán, cùng N và μ).
def summarize(rows: list[dict]) -> list[dict]:
    # Từ điển: khoá nhóm -> danh sách các lần chạy thuộc nhóm đó.
    groups = {}
    # Duyệt từng lần chạy.
    for row in rows:
        # Thêm lần chạy vào nhóm của nó (tạo nhóm mới nếu chưa có).
        key = (row["algorithm"], row["population_size"], row["mutation_rate"],
               row["selection_method"], row["crossover_method"], row["crossover_rate"], row["elitism"])
        groups.setdefault(key, []).append(row)
    # Danh sách kết quả thống kê.
    summaries = []
    # Tính thống kê cho từng nhóm.
    for (algorithm, population, mutation, selection, crossover_method, crossover_rate, elitism), group in groups.items():
        # Số lần đánh giá của các lần chạy THÀNH CÔNG.
        solved = [row["evaluations"] for row in group if row["success"]]
        # Thêm một dòng thống kê.
        summaries.append({
            # Thuật toán của nhóm.
            "algorithm": algorithm,
            # N của nhóm (trống với đối chứng).
            "population_size": population,
            # μ của nhóm (trống với đối chứng).
            "mutation_rate": mutation,
            "selection_method": selection,
            "crossover_method": crossover_method,
            "crossover_rate": crossover_rate,
            "elitism": elitism,
            # Số lần chạy.
            "runs": len(group),
            # Số lần thành công.
            "successes": len(solved),
            # Tỷ lệ thành công (0–1).
            "success_rate": len(solved) / len(group),
            # Số đánh giá trung bình trên MỌI lần chạy (gồm cả lần hết ngân sách), không phải chi phí trung bình để giải được.
            "mean_evaluations": mean(row["evaluations"] for row in group),
            # Trung vị số đánh giá của các lần thành công; để trống nếu không lần nào thành công.
            "median_evaluations_success": median(solved) if solved else None,
        })
    # Trả về danh sách thống kê.
    return summaries


# In bảng thống kê ra màn hình.
def print_table(summaries: list[dict]):
    # Dòng tiêu đề.
    print(f"\n{'Thuật toán':<20}  {'N':>4}  {'μ':>5}  {'Thành công':>10}  {'Đánh giá TB':>11}  {'Trung vị khi đạt':>16}")
    # Mỗi nhóm một dòng.
    for row in summaries:
        # Đối chứng không có N nên in dấu gạch.
        population = "—" if row["population_size"] is None else row["population_size"]
        # Đối chứng không có μ nên in dấu gạch.
        mutation = "—" if row["mutation_rate"] is None else row["mutation_rate"]
        # Số lần thành công / tổng số lần chạy.
        successes = f"{row['successes']}/{row['runs']}"
        # Trung vị khi thành công; không lần nào thành công thì in dấu gạch.
        solved = "—" if row["median_evaluations_success"] is None else f"{row['median_evaluations_success']:,.1f}"
        # In một dòng: tên thuật toán, N, μ, số lần thành công...
        print(f"{ALGORITHMS[row['algorithm']]:<20}  {population:>4}  {mutation:>5}  {successes:>10}  "
              # ...số đánh giá trung bình và trung vị khi thành công.
              f"{row['mean_evaluations']:>11,.1f}  {solved:>16}")


# Ghi danh sách dict ra file CSV (UTF-8 có BOM để Excel đọc đúng tiếng Việt).
def write_csv(path: Path, rows: list[dict]):
    # Mở file để ghi; "utf-8-sig" thêm BOM.
    with path.open("w", newline="", encoding="utf-8-sig") as output:
        # Bộ ghi CSV; tên cột lấy theo khoá của dòng đầu tiên.
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        # Ghi dòng tiêu đề.
        writer.writeheader()
        # Ghi toàn bộ dữ liệu.
        writer.writerows(rows)


# Vẽ biểu đồ so sánh (trái: tỷ lệ thành công, phải: số đánh giá trung bình) và lưu ra file PNG.
def save_chart(summaries: list[dict], path: Path):
    # Tạo hình; chiều rộng tăng theo số cột để nhãn không bị chồng.
    figure = Figure(figsize=(max(9, len(summaries) * 1.1), 4.5), layout="constrained")
    # Chia hình thành 2 biểu đồ đặt cạnh nhau.
    left, right = figure.subplots(1, 2)
    # Nhãn dưới mỗi cột: GA ghi thêm N và μ...
    labels = [f"GA\nN={row['population_size']}, μ={row['mutation_rate']}\n"
              f"{row['selection_method']}, {row['crossover_method']}\n"
              f"p={row['crossover_rate']}, E={row['elitism']}" if row["algorithm"] == "ga"
              # ...đối chứng chỉ ghi tên.
              else ALGORITHMS[row["algorithm"]] for row in summaries]
    # Màu theo thuật toán của từng cột.
    colors = [COLORS[row["algorithm"]] for row in summaries]
    # Vị trí các cột trên trục x: 0, 1, 2, ...
    positions = list(range(len(summaries)))
    # Biểu đồ trái: tỷ lệ thành công (%).
    left.bar(positions, [row["success_rate"] * 100 for row in summaries], color=colors)
    # Tiêu đề, nhãn trục y, giới hạn 0–110%.
    left.set(title="Tỷ lệ thành công", ylabel="% số lần chạy", ylim=(0, 110))
    # Biểu đồ phải: số đánh giá trung bình trên mọi lần chạy.
    right.bar(positions, [row["mean_evaluations"] for row in summaries], color=colors)
    # Tiêu đề và nhãn trục y.
    right.set(title="Số lần đánh giá fitness trung bình", ylabel="Lần đánh giá (tính mọi lần chạy)")
    # Định dạng chung cho cả hai biểu đồ.
    for ax in (left, right):
        # Đặt nhãn dưới cột; nhiều hơn 4 cột thì xoay chéo cho đỡ chồng chữ.
        ax.set_xticks(positions, labels, rotation=35 if len(labels) > 4 else 0,
                      # Căn lề nhãn và cỡ chữ.
                      ha="right" if len(labels) > 4 else "center", fontsize=8)
        # Kẻ lưới ngang mờ.
        ax.grid(axis="y", alpha=0.15)
    # Lưu ảnh PNG độ phân giải 150 dpi.
    figure.savefig(path, dpi=150)


# Điểm vào khi chạy từ dòng lệnh: python -m optipass.experiments ...
def main():
    # Đặt stdout sang UTF-8 để in được tiếng Việt và ký tự μ trên console Windows.
    if hasattr(sys.stdout, "reconfigure"):
        # Đổi bảng mã đầu ra.
        sys.stdout.reconfigure(encoding="utf-8")
    # Tạo bộ đọc tham số dòng lệnh.
    parser = argparse.ArgumentParser(description="Đánh giá GA đoán mật khẩu và khảo sát tham số GA.")
    parser.add_argument("--preset", choices=PRESETS, default="enhanced", help="cấu hình mẫu: slide, enhanced hoặc legacy")
    # Chuỗi mục tiêu.
    parser.add_argument("--target", help="mật khẩu mục tiêu (mặc định theo preset)")
    # Tập ký tự: digits, lowercase, alnum, ascii hoặc vietnamese.
    parser.add_argument("--charset", choices=CHARSETS, help="tập ký tự (mặc định theo preset)")
    # Số lần chạy mỗi cấu hình.
    parser.add_argument("--repeats", type=int, default=30, help="số lần chạy mỗi cấu hình (mặc định 30)")
    # Ngân sách số lần đánh giá fitness, dùng chung cho mọi thuật toán.
    parser.add_argument("--budget", type=int, default=20_000, help="ngân sách đánh giá fitness (mặc định 20000)")
    # Kích thước quần thể N của GA.
    parser.add_argument("--population", type=int, default=100, help="kích thước quần thể N (mặc định 100)")
    # Tỷ lệ đột biến μ của GA.
    parser.add_argument("--mutation", type=float, default=0.04, help="tỷ lệ đột biến μ (mặc định 0.04)")
    # Danh sách thuật toán cần chạy (có thể nhiều).
    parser.add_argument("--algorithms", choices=ALGORITHMS, nargs="+", default=list(DEFAULT_ALGORITHMS),
                        # Lời giải thích khi gõ --help.
                        help="thuật toán cần chạy (mặc định: ga; thêm đối chứng khi cần)")
    # Bật khảo sát 9 tổ hợp N × μ cho GA.
    parser.add_argument("--sweep", action="store_true", help="khảo sát GA với N = 50/100/200 và μ = 0.01/0.05/0.1")
    # Thư mục xuất kết quả (không ghi thì tự đặt tên theo thời gian).
    parser.add_argument("--output", type=Path, help="thư mục lưu kết quả (mặc định outputs/experiment_<thời gian>)")
    # Đọc tham số người dùng nhập.
    args = parser.parse_args()
    # Tạo cấu hình gốc từ các tham số.
    base = preset_config(args.preset)
    # Mật khẩu: lấy từ --target hoặc của preset, chuẩn hoá chữ có dấu về dạng NFC.
    target = unicodedata.normalize("NFC", base.target if args.target is None else args.target)
    # Không ghi --charset thì dùng tập của preset; mật khẩu có ký tự ngoài tập đó thì tự đổi sang tập đủ chứa.
    config = replace(base, target=target, alphabet=CHARSETS[args.charset or charset_for(target, base.alphabet)],
                          # Ngân sách đánh giá dùng chung cho mọi thuật toán.
                          max_evaluations=args.budget,
                          # N và μ của GA.
                          population_size=args.population, mutation_rate=args.mutation)
    # Kiểm tra input trước khi chạy lâu; sai thì in lỗi gọn rồi thoát.
    try:
        # Báo lỗi nếu cấu hình sai.
        config.check()
        # Số lần lặp phải dương.
        if args.repeats < 1:
            # Báo lỗi số lần lặp.
            raise ValueError("Số lần lặp phải lớn hơn 0.")
    # Input sai.
    except ValueError as exc:
        # In lỗi theo chuẩn argparse rồi thoát.
        parser.error(str(exc))
    # Mặc định chỉ một kịch bản: cấu hình gốc với các thuật toán đã chọn.
    scenarios = [(config, args.algorithms)]
    # Chế độ khảo sát tham số GA.
    if args.sweep:
        # 9 kịch bản GA: N ∈ {50, 100, 200} × μ ∈ {0,01; 0,05; 0,1}.
        scenarios = [(replace(config, population_size=n, mutation_rate=mu), ["ga"])
                     # Hai vòng lặp lồng nhau tạo tổ hợp N × μ.
                     for n in (50, 100, 200) for mu in (0.01, 0.05, 0.1)]
        # Đối chứng (thuật toán đã chọn trừ GA) chạy một lần với cấu hình gốc, vì N và μ không ảnh hưởng đến chúng.
        baselines = [name for name in args.algorithms if name != "ga"]
        # Có đối chứng thì thêm kịch bản.
        if baselines:
            # Thêm kịch bản đối chứng.
            scenarios.append((config, baselines))
    # Nơi gom kết quả của mọi kịch bản.
    rows = []
    # Chạy từng kịch bản.
    for scenario, algorithms in scenarios:
        # In tiến độ ra màn hình.
        print(f"Đang chạy {', '.join(algorithms)} (N = {scenario.population_size}, μ = {scenario.mutation_rate}) × {args.repeats} lần")
        # Chạy thực nghiệm và gom kết quả.
        rows.extend(run_experiments(scenario, args.repeats, algorithms))
    # Tính thống kê theo nhóm.
    summaries = summarize(rows)
    # In bảng thống kê (output chính).
    print_table(summaries)
    # Thư mục xuất: dùng --output nếu có, không thì outputs/experiment_<thời gian>.
    destination = args.output or Path("outputs") / datetime.now().strftime("experiment_%Y%m%d_%H%M%S")
    # Tạo thư mục xuất nếu chưa có.
    destination.mkdir(parents=True, exist_ok=True)
    # Ghi dữ liệu từng lần chạy.
    write_csv(destination / "runs.csv", rows)
    # Ghi bảng thống kê.
    write_csv(destination / "summary.csv", summaries)
    # Vẽ và lưu biểu đồ so sánh.
    save_chart(summaries, destination / "comparison.png")
    # Báo số lần chạy đã lưu và đường dẫn đầy đủ của thư mục kết quả.
    print(f"\nĐã lưu {len(rows)} lần chạy vào {destination.resolve()} (runs.csv, summary.csv, comparison.png)")


# Chỉ chạy main() khi file được chạy trực tiếp, không chạy khi được import từ file khác.
if __name__ == "__main__":
    # Gọi hàm chính.
    main()
