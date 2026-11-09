# csv: đọc lại file CSV đã xuất để kiểm tra.
import csv
# json: đọc lại file JSON đã xuất.
import json
# tempfile: tạo thư mục tạm, tự xoá sau khi test xong.
import tempfile
# unittest: thư viện kiểm thử có sẵn của Python.
import unittest
# replace: sao chép cấu hình và đổi vài trường.
from dataclasses import replace
# Path: thao tác đường dẫn.
from pathlib import Path
# Event: cờ dừng dùng để giả lập người dùng bấm "Dừng".
from threading import Event

# Các hàm cần kiểm thử trong experiments.py.
from experiments import (experiment_target, export_experiments, export_search, result_row,
                         # Hàm chạy thực nghiệm và hàm thống kê.
                         run_experiments, summarize)
# Các thành phần cần kiểm thử trong genetic_algorithm.py.
from genetic_algorithm import ALGORITHMS, CHARSETS, SearchConfig, fitness, run_search


# Nhóm test cho thuật toán tìm kiếm (genetic_algorithm.py).
class SearchTests(unittest.TestCase):
    # Chạy trước mỗi test: tạo cấu hình nhỏ để test chạy nhanh.
    def setUp(self):
        # Mục tiêu "abca" trên alphabet 3 ký tự, quần thể 20, ngân sách 400.
        self.config = SearchConfig(target="abca", alphabet="abc", population_size=20,
                                   # Tournament 3, giữ 2 cá thể tốt nhất, ngân sách 400.
                                   tournament_size=3, elitism=2, max_evaluations=400,
                                   # Đột biến 0,1 và seed cố định để tái lập.
                                   mutation_rate=0.1, seed=17)

    # Fitness phải đếm theo vị trí và báo lỗi khi khác độ dài.
    def test_fitness_is_position_sensitive_and_checks_length(self):
        # Trùng hoàn toàn: 4 vị trí đúng.
        self.assertEqual(fitness("abca", "abca"), 4)
        # Cùng ký tự nhưng lệch vị trí: 0 điểm.
        self.assertEqual(fitness("bcab", "abca"), 0)
        # Sai đúng một vị trí cuối: 3 điểm.
        self.assertEqual(fitness("abcc", "abca"), 3)
        # Khác độ dài thì phải báo lỗi.
        with self.assertRaises(ValueError):
            # Gọi với chuỗi dài 1 và 2.
            fitness("a", "ab")

    # Mọi thuật toán phải tôn trọng ngân sách và lịch sử phải hợp lý.
    def test_budget_and_history_invariants_for_every_algorithm(self):
        # Thử cả 4 thuật toán.
        for algorithm in ALGORITHMS:
            # Thử nhiều mức ngân sách, kể cả số lẻ không chia hết cho N.
            for budget in (1, 7, 20, 21, 61):
                # subTest giúp báo rõ trường hợp nào bị lỗi.
                with self.subTest(algorithm=algorithm, budget=budget):
                    # Cấu hình với ngân sách đang thử.
                    config = replace(self.config, max_evaluations=budget)
                    # Chạy tìm kiếm.
                    result = run_search(config, algorithm)
                    # Phải đánh giá ít nhất 1 lần.
                    self.assertGreater(result.evaluations, 0)
                    # Không được vượt ngân sách.
                    self.assertLessEqual(result.evaluations, budget)
                    # Fitness báo cáo phải đúng với chuỗi tốt nhất.
                    self.assertEqual(result.best_fitness, fitness(result.best, config.target))
                    # Thành công khi và chỉ khi chuỗi tốt nhất trùng mục tiêu.
                    self.assertEqual(result.success, result.best == config.target)
                    # Snapshot cuối phải khớp tổng số lần đánh giá.
                    self.assertEqual(result.history[-1].evaluations, result.evaluations)
                    # Fitness tốt nhất trong lịch sử.
                    scores = [s.best_fitness for s in result.history]
                    # Fitness tốt nhất không bao giờ giảm.
                    self.assertEqual(scores, sorted(scores))
                    # Số lần đánh giá trong lịch sử.
                    calls = [s.evaluations for s in result.history]
                    # Số lần đánh giá không bao giờ giảm.
                    self.assertEqual(calls, sorted(calls))
                    # Mọi chuỗi trong lịch sử đều có độ dài L.
                    self.assertTrue(all(len(s.best) == len(config.target) for s in result.history))
                    # Nếu không tìm thấy...
                    if not result.success:
                        # ...thì lý do dừng phải là hết ngân sách...
                        self.assertEqual(result.stop_reason, "budget")
                        # ...và đã dùng đúng toàn bộ ngân sách.
                        self.assertEqual(result.evaluations, budget)

    # Cùng seed phải cho ra cùng toàn bộ quá trình tìm kiếm.
    def test_seed_reproduces_the_whole_trace(self):
        # Thử cả 4 thuật toán.
        for algorithm in ALGORITHMS:
            # Chạy lần 1.
            first = run_search(self.config, algorithm)
            # Chạy lần 2 với cùng cấu hình.
            second = run_search(self.config, algorithm)
            # Lịch sử phải giống hệt.
            self.assertEqual(first.history, second.history)
            # Lý do dừng phải giống nhau.
            self.assertEqual(first.stop_reason, second.stop_reason)

    # Kiểm tra dừng tác vụ: dừng ngay từ đầu và dừng giữa chừng.
    def test_cancel_before_start_and_at_checkpoint(self):
        # Thử cả 4 thuật toán.
        for algorithm in ALGORITHMS:
            # Hàm dừng luôn trả True: phải dừng trước khi đánh giá.
            cancelled = run_search(self.config, algorithm, should_stop=lambda: True)
            # Chưa đánh giá lần nào.
            self.assertEqual(cancelled.evaluations, 0)
            # Lý do dừng là bị huỷ.
            self.assertEqual(cancelled.stop_reason, "cancelled")
            # Không được tính là thành công.
            self.assertFalse(cancelled.success)
        # Cờ dừng.
        stop = Event()
        # Mục tiêu 64 ký tự để chắc chắn không tìm thấy ngay.
        config = replace(self.config, target="a" * 64, alphabet="abc")
        # Bật cờ dừng ở snapshot đầu tiên (sau khi khởi tạo xong quần thể).
        result = run_search(config, on_progress=lambda _: stop.set(), should_stop=stop.is_set)
        # Phải dừng vì bị huỷ.
        self.assertEqual(result.stop_reason, "cancelled")
        # Chỉ đánh giá đúng N cá thể khởi tạo.
        self.assertEqual(result.evaluations, config.population_size)

    # Giới hạn 0 thế hệ: chỉ có quần thể khởi tạo.
    def test_generation_cap_includes_initial_population(self):
        # Chạy GA với max_generations = 0.
        result = run_search(replace(self.config, target="a" * 64, max_generations=0))
        # Lý do dừng là đạt giới hạn thế hệ.
        self.assertEqual(result.stop_reason, "generations")
        # Chưa qua thế hệ nào.
        self.assertEqual(result.iterations, 0)
        # Chỉ đánh giá N cá thể khởi tạo.
        self.assertEqual(result.evaluations, self.config.population_size)

    # Trường hợp biên: alphabet 1 ký tự (bị lặp) và mục tiêu dài 1.
    def test_single_symbol_and_single_character_targets(self):
        # Thử cả 4 thuật toán.
        for algorithm in ALGORITHMS:
            # Alphabet "aaa" sau khi bỏ trùng còn "a".
            result = run_search(replace(self.config, target="a", alphabet="aaa"), algorithm)
            # Phải tìm thấy.
            self.assertTrue(result.success)
            # Chỉ cần 1 lần đánh giá.
            self.assertEqual(result.evaluations, 1)
            # Alphabet đã được bỏ ký tự trùng.
            self.assertEqual(result.config.alphabet, "a")

    # Cả hai kiểu lai ghép đều phải tìm được mục tiêu nhỏ.
    def test_both_crossover_modes_find_a_small_target(self):
        # Lai ghép đều và một điểm.
        for crossover in ("uniform", "one_point"):
            # Chạy GA với ngân sách 2000.
            result = run_search(replace(self.config, max_evaluations=2000, crossover=crossover))
            # Phải thành công.
            self.assertTrue(result.success)

    # Vét cạn phải đếm đúng số lần thử, kể cả chuỗi đầu và chuỗi cuối.
    def test_exhaustive_search_counts_initial_and_final_candidates(self):
        # Mục tiêu "bb" trên alphabet "ab": thứ tự duyệt aa, ab, ba, bb.
        result = run_search(replace(self.config, target="bb", alphabet="ab", max_evaluations=4), "bruteforce")
        # Phải tìm thấy.
        self.assertTrue(result.success)
        # "bb" là chuỗi thứ 4.
        self.assertEqual(result.evaluations, 4)
        # Lý do dừng là đã tìm thấy.
        self.assertEqual(result.stop_reason, "found")

    # Các input không hợp lệ phải bị từ chối.
    def test_invalid_inputs_are_rejected(self):
        # Danh sách các thay đổi làm cấu hình sai: mục tiêu rỗng, alphabet rỗng, alphabet thiếu ký tự,
        invalid = ({"target": ""}, {"alphabet": ""}, {"alphabet": "ab"},
                   # ngân sách 0, quần thể 1,
                   {"max_evaluations": 0}, {"population_size": 1},
                   # thế hệ âm, elitism bằng N,
                   {"max_generations": -1}, {"elitism": 20},
                   # tournament 0, tỷ lệ đột biến NaN,
                   {"tournament_size": 0}, {"mutation_rate": float("nan")},
                   # tỷ lệ lai ghép > 1, kiểu lai ghép lạ, seed không phải số nguyên.
                   {"crossover_rate": 1.1}, {"crossover": "unknown"}, {"seed": 2.5})
        # Thử từng thay đổi.
        for changes in invalid:
            # Mỗi trường hợp phải báo ValueError.
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                # Chạy với cấu hình sai.
                run_search(replace(self.config, **changes))
        # Tên thuật toán lạ cũng phải báo lỗi.
        with self.assertRaises(ValueError):
            # Chạy với thuật toán không tồn tại.
            run_search(self.config, "unknown")


# Nhóm test cho thực nghiệm và xuất dữ liệu (experiments.py).
class ExperimentTests(unittest.TestCase):
    # Cấu hình rất nhỏ để test nhanh.
    def setUp(self):
        # Mục tiêu "aa" trên alphabet "ab", ngân sách 12.
        self.config = SearchConfig(target="aa", alphabet="ab", max_evaluations=12,
                                   # Quần thể 10, seed 12.
                                   population_size=10, seed=12)

    # Các thuật toán dùng chung dãy seed và thống kê được gom nhóm đúng.
    def test_paired_seed_schedule_and_grouping(self):
        # 3 lần lặp × 3 thuật toán mặc định.
        rows = run_experiments(self.config, repeats=3)
        # Phải có 9 dòng.
        self.assertEqual(len(rows), 9)
        # Seed 12, 13, 14 tương ứng 3 lần lặp.
        for seed in (12, 13, 14):
            # Mỗi seed phải được chạy bởi đủ 3 thuật toán.
            self.assertEqual({r["algorithm"] for r in rows if r["seed"] == seed}, {"ga", "random", "hill"})
        # Thống kê có 3 nhóm, mỗi nhóm 3 lần chạy.
        self.assertEqual([r["runs"] for r in summarize(rows)], [3, 3, 3])
        # Kiểm tra thứ tự min ≤ trung vị ≤ max.
        for stats in summarize(rows):
            # Chỉ kiểm tra khi có lần thành công.
            if stats["successes"]:
                # min ≤ trung vị.
                self.assertLessEqual(stats["min_evaluations_success"], stats["median_evaluations_success"])
                # trung vị ≤ max.
                self.assertLessEqual(stats["median_evaluations_success"], stats["max_evaluations_success"])
        # Chạy thêm GA với tỷ lệ đột biến khác.
        other = run_experiments(replace(self.config, mutation_rate=0.5), repeats=1, algorithms=("ga",))
        # Cấu hình khác phải thành nhóm riêng: 3 + 1 = 4 nhóm.
        self.assertEqual(len(summarize(rows + other)), 4)

    # Lần bị huỷ không được làm thay đổi thống kê thành công.
    def test_cancelled_runs_do_not_change_success_statistics(self):
        # Một lần chạy bình thường.
        row = result_row(run_search(self.config))
        # Bản sao giả lập lần bị huỷ.
        cancelled = {**row, "stop_reason": "cancelled", "success": False}
        # Thống kê cả hai.
        stats = summarize([row, cancelled])
        # Chỉ tính 1 lần (lần bị huỷ bị loại).
        self.assertEqual(stats[0]["runs"], 1)
        # Tỷ lệ thành công chỉ dựa trên lần bình thường.
        self.assertEqual(stats[0]["success_rate"], float(row["success"]))
        # Chỉ có lần bị huỷ thì không có thống kê nào.
        self.assertEqual(summarize([cancelled]), [])

    # Chuỗi đích sinh tự động không được trùng chuỗi khởi tạo của các lần chạy.
    def test_generated_targets_are_not_replayed_by_run_seeds(self):
        # Các lần chạy dùng seed từ seed đến seed+repeats-1; không lần nào được bắt đầu đúng bằng chuỗi đích đã sinh.
        # Tập chữ và số 62 ký tự.
        alphabet = CHARSETS["alnum"]
        # Thử các độ dài dùng trong thực nghiệm.
        for length in (4, 6, 8, 12):
            # Cấu hình với chuỗi đích sinh tự động, ngân sách chỉ 1 lần đánh giá.
            config = SearchConfig(target=experiment_target(42, length, alphabet), alphabet=alphabet,
                                  # Seed 42, ngân sách 1.
                                  seed=42, max_evaluations=1)
            # 30 lần tìm kiếm ngẫu nhiên, mỗi lần chỉ thử đúng 1 chuỗi.
            rows = run_experiments(config, repeats=30, algorithms=("random",))
            # Không lần nào được trúng ngay (nếu trúng là do trùng seed).
            self.assertFalse(any(row["success"] for row in rows), f"L={length}")

    # Không thành công lần nào thì không được bịa ra chi phí tìm lời giải.
    def test_no_success_does_not_create_a_fake_solution_cost(self):
        # Mục tiêu 64 ký tự, ngân sách 1: chắc chắn không tìm thấy.
        row = result_row(run_search(replace(self.config, target="a" * 64, max_evaluations=1)))
        # Thống kê của lần chạy đó.
        stats = summarize([row])[0]
        # Tỷ lệ thành công bằng 0.
        self.assertEqual(stats["success_rate"], 0)
        # Trung vị phải để trống (None).
        self.assertIsNone(stats["median_evaluations_success"])
        # Min phải để trống.
        self.assertIsNone(stats["min_evaluations_success"])
        # Max phải để trống.
        self.assertIsNone(stats["max_evaluations_success"])
        # Số đánh giá trung bình vẫn tính đúng (1).
        self.assertEqual(stats["mean_evaluations_all"], 1)

    # File xuất phải chứa đúng dữ liệu và ảnh PNG thật.
    def test_exports_contain_reproducible_data_and_real_pngs(self):
        # 2 lần lặp × 3 thuật toán = 6 dòng.
        rows = run_experiments(self.config, repeats=2)
        # Thư mục tạm, tự xoá khi xong.
        with tempfile.TemporaryDirectory(prefix="optipass_test_") as temp:
            # Xuất kết quả thực nghiệm.
            directory = export_experiments(rows, Path(temp) / "experiment")
            # Đọc lại results.json.
            data = json.loads((directory / "results.json").read_text(encoding="utf-8"))
            # Dữ liệu gốc phải giống hệt.
            self.assertEqual(data["runs"], rows)
            # Mở lại runs.csv.
            with (directory / "runs.csv").open(encoding="utf-8-sig", newline="") as source:
                # Phải có đúng 6 dòng dữ liệu.
                self.assertEqual(len(list(csv.DictReader(source))), 6)
            # 8 byte đầu phải là chữ ký của file PNG.
            self.assertEqual((directory / "comparison.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
            # Xuất kết quả một lần mô phỏng.
            simulation = export_search(run_search(self.config), Path(temp) / "simulation")
            # Phải có history.csv.
            self.assertTrue((simulation / "history.csv").exists())
            # convergence.png phải là PNG thật.
            self.assertEqual((simulation / "convergence.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")


# Cho phép chạy trực tiếp: python tests/test_search.py
if __name__ == "__main__":
    # Chạy toàn bộ test.
    unittest.main()
