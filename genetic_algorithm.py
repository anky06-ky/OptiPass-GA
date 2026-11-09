"""Giải thuật di truyền (GA) tìm chuỗi mật khẩu mục tiêu đã biết trước (mô phỏng, không dò mật khẩu thật).

Chạy thử: python genetic_algorithm.py   (xem tham số: python genetic_algorithm.py --help)
"""

# Cho phép ghi kiểu dữ liệu kiểu mới (vd: "int | None") trên mọi bản Python 3.
from __future__ import annotations

# argparse: đọc tham số dòng lệnh khi chạy thử file này.
import argparse
# sys: đổi bảng mã đầu ra sang UTF-8 để in được tiếng Việt trên Windows.
import sys
# dataclass: tạo lớp chứa dữ liệu.
from dataclasses import dataclass
# product: sinh tích Descartes, dùng để vét cạn mọi tổ hợp ký tự.
from itertools import product
# Random: bộ sinh số ngẫu nhiên riêng, có seed để chạy lại ra đúng kết quả.
from random import Random
# Các tập ký tự có sẵn của Python: chữ hoa + thường, chữ thường, chữ số, dấu câu.
from string import ascii_letters, ascii_lowercase, digits, punctuation


# Các tập ký tự (alphabet A) có thể chọn.
CHARSETS = {
    # 10 chữ số 0–9.
    "digits": digits,
    # 26 chữ thường a–z.
    "lowercase": ascii_lowercase,
    # 62 ký tự: chữ hoa, chữ thường và chữ số (mặc định).
    "alnum": ascii_letters + digits,
    # 95 ký tự ASCII in được: chữ, số, dấu câu và dấu cách.
    "ascii": ascii_letters + digits + punctuation + " ",
}
# Mã thuật toán -> tên tiếng Việt.
ALGORITHMS = {
    # Giải thuật di truyền (thuật toán chính của đồ án).
    "ga": "Giải thuật di truyền",
    # Đối chứng 1: mỗi lần sinh một chuỗi ngẫu nhiên mới.
    "random": "Tìm kiếm ngẫu nhiên",
    # Đối chứng 2: đổi một ký tự, giữ lại nếu không tệ hơn.
    "hill": "Leo đồi",
    # Đối chứng 3: duyệt lần lượt mọi chuỗi có thể.
    "bruteforce": "Vét cạn",
}
# Mã lý do dừng -> câu giải thích tiếng Việt.
STOP_REASONS = {
    # Đã tìm được chuỗi trùng hoàn toàn với mục tiêu (F = L).
    "found": "Đã tìm thấy chuỗi mục tiêu",
    # Đã dùng hết số lần được phép tính fitness.
    "budget": "Đã hết ngân sách đánh giá",
    # GA đã chạy đủ số thế hệ tối đa.
    "generations": "Đã đạt giới hạn thế hệ",
}


# Cấu hình một lần chạy; frozen=True: không sửa được sau khi tạo, tránh vô tình thay đổi giữa lúc chạy.
@dataclass(frozen=True)
class SearchConfig:
    # Chuỗi mục tiêu t (mật khẩu giả lập) cần tìm.
    target: str = "Opti2026"
    # Tập ký tự A được phép dùng để tạo chuỗi.
    alphabet: str = CHARSETS["alnum"]
    # Seed của bộ sinh ngẫu nhiên, giúp chạy lại ra cùng kết quả.
    seed: int = 42
    # Ngân sách: số lần tối đa được gọi hàm fitness (để so sánh công bằng giữa các thuật toán).
    max_evaluations: int = 20_000
    # Kích thước quần thể N (số cá thể mỗi thế hệ).
    population_size: int = 100
    # Số thế hệ tối đa của GA (không tính quần thể khởi tạo).
    max_generations: int = 500
    # Xác suất đột biến μ cho từng ký tự.
    mutation_rate: float = 0.04
    # Xác suất lai ghép mỗi lần tạo cá thể con.
    crossover_rate: float = 0.85
    # Số cá thể k tham gia mỗi vòng chọn lọc tournament.
    tournament_size: int = 3
    # Số cá thể tốt nhất được giữ nguyên sang thế hệ sau (elitism).
    elitism: int = 2

    # Kiểm tra cấu hình; báo lỗi ValueError (tiếng Việt) nếu sai.
    def check(self):
        # Chuỗi mục tiêu không được rỗng.
        if not self.target:
            # Báo lỗi mục tiêu rỗng.
            raise ValueError("Chuỗi mục tiêu không được để trống.")
        # Tìm các ký tự có trong mục tiêu nhưng không có trong tập ký tự.
        missing = set(self.target) - set(self.alphabet)
        # Nếu thiếu thì không bao giờ tìm ra mục tiêu, nên báo lỗi ngay.
        if missing:
            # Liệt kê các ký tự còn thiếu để người dùng chọn tập ký tự khác.
            raise ValueError(f"Tập ký tự chưa chứa: {', '.join(repr(c) for c in sorted(missing))}.")
        # Phải được phép đánh giá ít nhất 1 lần.
        if self.max_evaluations < 1:
            # Báo lỗi ngân sách.
            raise ValueError("Ngân sách đánh giá phải lớn hơn 0.")
        # Cần ít nhất 2 cá thể để có thể lai ghép.
        if self.population_size < 2:
            # Báo lỗi quần thể quá nhỏ.
            raise ValueError("Quần thể phải có ít nhất 2 cá thể.")
        # Hai tỷ lệ phải là xác suất trong [0, 1].
        if not 0 <= self.mutation_rate <= 1 or not 0 <= self.crossover_rate <= 1:
            # Báo lỗi tỷ lệ ngoài khoảng.
            raise ValueError("Tỷ lệ đột biến và lai ghép phải nằm trong [0, 1].")


# Hàm thích nghi F(s) (hàm mục tiêu cần tối đa hoá): đếm số vị trí có ký tự trùng với mục tiêu.
def fitness(candidate: str, target: str) -> int:
    # zip ghép từng cặp ký tự cùng vị trí; a == b cho True (=1) hoặc False (=0); sum cộng lại thành F(s).
    return sum(a == b for a, b in zip(candidate, target))


# Snapshot: "ảnh chụp" một thế hệ GA, dùng để in bảng từng thế hệ.
@dataclass(frozen=True)
class Snapshot:
    # Số thứ tự thế hệ (0 là quần thể khởi tạo).
    generation: int
    # Tổng số lần đã gọi fitness tính đến thế hệ này.
    evaluations: int
    # Chuỗi tốt nhất đã gặp.
    best: str
    # Fitness của chuỗi tốt nhất.
    best_fitness: int
    # Fitness trung bình của quần thể ở thế hệ này.
    mean_fitness: float


# SearchResult: kết quả cuối cùng của một lần chạy.
@dataclass
class SearchResult:
    # Mã thuật toán đã dùng ("ga", "random", "hill", "bruteforce").
    algorithm: str
    # Cấu hình đã dùng.
    config: SearchConfig
    # Chuỗi tốt nhất tìm được.
    best: str
    # Fitness của chuỗi tốt nhất.
    best_fitness: int
    # Tổng số lần đã gọi fitness.
    evaluations: int
    # Số thế hệ GA đã chạy; đối chứng không có thế hệ nên để None.
    generations: int | None
    # Lý do dừng (một khoá trong STOP_REASONS).
    stop_reason: str
    # Danh sách snapshot từng thế hệ (chỉ GA có, đối chứng là list rỗng).
    history: list[Snapshot]

    # Thuộc tính tính toán: thành công khi chuỗi tốt nhất trùng hoàn toàn với mục tiêu.
    @property
    def success(self) -> bool:
        # So sánh trực tiếp chuỗi tốt nhất với chuỗi mục tiêu.
        return self.best == self.config.target


# _Run: trạng thái dùng chung trong một lần chạy: bộ sinh ngẫu nhiên, bộ đếm đánh giá, chuỗi tốt nhất, lý do dừng.
class _Run:
    # Khởi tạo trạng thái ban đầu của một lần chạy.
    def __init__(self, config: SearchConfig):
        # Lưu cấu hình để các bước sau dùng.
        self.config = config
        # Bộ sinh ngẫu nhiên riêng theo seed (không dùng random toàn cục) để tái lập được kết quả.
        self.rng = Random(config.seed)
        # Bộ đếm số lần đã gọi fitness.
        self.evaluations = 0
        # Chuỗi tốt nhất đã gặp (ban đầu chưa có).
        self.best = ""
        # Fitness tốt nhất; đặt -1 để chuỗi đầu tiên chắc chắn thay thế được.
        self.best_fitness = -1
        # Lý do dừng; chuỗi rỗng nghĩa là chưa dừng.
        self.reason = ""

    # Kiểm tra điều kiện dừng; trả True nếu phải dừng và ghi lại lý do.
    def stopped(self) -> bool:
        # Ưu tiên 1: đã tìm thấy đích (fitness = độ dài L).
        if self.best_fitness == len(self.config.target):
            # Ghi lý do: tìm thấy.
            self.reason = "found"
        # Ưu tiên 2: đã dùng hết ngân sách đánh giá.
        elif self.evaluations >= self.config.max_evaluations:
            # Ghi lý do: hết ngân sách.
            self.reason = "budget"
        # Có lý do (chuỗi khác rỗng) nghĩa là phải dừng.
        return bool(self.reason)

    # Tính fitness cho một chuỗi, tăng bộ đếm và cập nhật chuỗi tốt nhất.
    def evaluate(self, candidate: str) -> int:
        # Gọi hàm fitness F(s) so với mục tiêu.
        score = fitness(candidate, self.config.target)
        # Mỗi lần gọi fitness tốn 1 đơn vị ngân sách (kể cả lúc khởi tạo và chuỗi trùng lặp).
        self.evaluations += 1
        # Nếu chuỗi này tốt hơn chuỗi tốt nhất hiện có...
        if score > self.best_fitness:
            # ...thì lưu lại chuỗi và điểm của nó.
            self.best, self.best_fitness = candidate, score
        # Trả điểm để thuật toán dùng tiếp.
        return score

    # Sinh một chuỗi ngẫu nhiên có độ dài L từ tập ký tự.
    def random_candidate(self) -> str:
        # choices chọn có hoàn lại k = L ký tự; join ghép thành chuỗi.
        return "".join(self.rng.choices(self.config.alphabet, k=len(self.config.target)))


# Ghi lại một thế hệ: số thứ tự, số lần đánh giá, chuỗi tốt nhất và fitness trung bình của quần thể.
def _snapshot(run: _Run, generation: int, population: list) -> Snapshot:
    # Fitness trung bình = tổng điểm / số cá thể.
    mean = sum(score for _, score in population) / len(population)
    # Đóng gói thành Snapshot.
    return Snapshot(generation, run.evaluations, run.best, run.best_fitness, mean)


# Bước 3 – Chọn lọc tournament: bốc ngẫu nhiên k cá thể, trả về chuỗi của cá thể có fitness cao nhất.
def _tournament(population: list, k: int, rng: Random) -> str:
    # Bốc ngẫu nhiên k cá thể khác nhau (không quá số cá thể đang có).
    contestants = rng.sample(population, k=min(k, len(population)))
    # Lấy cá thể có fitness ([1]) cao nhất, chỉ trả về chuỗi ([0]).
    return max(contestants, key=lambda individual: individual[1])[0]


# Giải thuật di truyền: khởi tạo -> lặp (elitism, chọn lọc, lai ghép, đột biến, đánh giá); trả về lịch sử từng thế hệ.
def _genetic(run: _Run) -> list[Snapshot]:
    # Lấy cấu hình và bộ sinh ngẫu nhiên ra biến ngắn cho gọn.
    config, rng = run.config, run.rng
    # Quần thể là danh sách các cặp (chuỗi, fitness).
    population = []
    # Bước 1 – Khởi tạo: tạo N cá thể ngẫu nhiên.
    for _ in range(config.population_size):
        # Dừng sớm nếu đã tìm thấy đích hoặc hết ngân sách ngay khi khởi tạo.
        if run.stopped():
            # Thoát vòng lặp khởi tạo.
            break
        # Sinh một chuỗi ngẫu nhiên.
        candidate = run.random_candidate()
        # Bước 2 – Đánh giá: tính fitness rồi thêm cặp (chuỗi, điểm) vào quần thể.
        population.append((candidate, run.evaluate(candidate)))
    # Thế hệ 0 là quần thể khởi tạo.
    generation = 0
    # Ghi snapshot của thế hệ 0.
    history = [_snapshot(run, generation, population)]
    # Vòng lặp tiến hoá: chạy đến khi gặp một điều kiện dừng.
    while not run.stopped():
        # Kiểm tra giới hạn số thế hệ trước khi tạo thế hệ mới.
        if generation >= config.max_generations:
            # Ghi lý do dừng: đạt giới hạn thế hệ.
            run.reason = "generations"
            # Thoát vòng lặp tiến hoá.
            break
        # Bắt đầu một thế hệ mới.
        generation += 1
        # Sắp xếp quần thể theo fitness giảm dần (cá thể tốt nhất lên đầu).
        population.sort(key=lambda individual: individual[1], reverse=True)
        # Bước 6 – Elitism: chép thẳng E cá thể tốt nhất sang thế hệ mới, dùng lại điểm cũ (không tốn ngân sách).
        children = population[:config.elitism]
        # Tạo cá thể con cho đến khi đủ N hoặc phải dừng.
        while len(children) < config.population_size and not run.stopped():
            # Bước 3 – Chọn lọc: vòng tournament thứ nhất chọn cha.
            first = _tournament(population, config.tournament_size, rng)
            # Vòng tournament thứ hai (độc lập) chọn mẹ.
            second = _tournament(population, config.tournament_size, rng)
            # Bước 4 – Lai ghép đều: chỉ thực hiện với xác suất crossover_rate.
            if rng.random() < config.crossover_rate:
                # Ở mỗi vị trí, tung đồng xu 50/50 để lấy ký tự từ cha (a) hoặc mẹ (b).
                first = "".join(a if rng.random() < 0.5 else b for a, b in zip(first, second))
            # Bước 5 – Đột biến: mỗi ký tự có xác suất μ bị thay bằng một ký tự ngẫu nhiên (có thể trùng ký tự cũ).
            child = "".join(rng.choice(config.alphabet) if rng.random() < config.mutation_rate else char
                            # Duyệt từng ký tự của chuỗi sau lai ghép.
                            for char in first)
            # Đánh giá cá thể con (tốn 1 lần fitness) rồi thêm vào thế hệ mới.
            children.append((child, run.evaluate(child)))
        # Thế hệ mới thay thế hoàn toàn thế hệ cũ.
        population = children
        # Ghi snapshot của thế hệ này.
        history.append(_snapshot(run, generation, population))
    # Trả về lịch sử từng thế hệ.
    return history


# Ba phương pháp đối chứng dùng chung một vòng lặp: ngẫu nhiên, leo đồi và vét cạn.
def _baseline(run: _Run, algorithm: str):
    # Lấy cấu hình và bộ sinh ngẫu nhiên ra biến ngắn.
    config, rng = run.config, run.rng
    # Vét cạn: bộ duyệt mọi tổ hợp L ký tự theo thứ tự tập ký tự (000, 001, ...); thuật toán khác thì None.
    enumeration = product(config.alphabet, repeat=len(config.target)) if algorithm == "bruteforce" else None
    # Lời giải hiện tại của leo đồi và điểm của nó (ban đầu chưa có).
    current, current_score = "", -1
    # Lặp đến khi tìm thấy hoặc hết ngân sách.
    while not run.stopped():
        # Nhánh vét cạn (mục tiêu luôn nằm trong không gian duyệt nên chắc chắn gặp trước khi duyệt hết).
        if enumeration is not None:
            # next() trả về tổ hợp kế tiếp dạng tuple ký tự; join thành chuỗi.
            candidate = "".join(next(enumeration))
        # Nhánh leo đồi (khi đã có lời giải hiện tại).
        elif algorithm == "hill" and current:
            # Chọn ngẫu nhiên một vị trí để thay đổi.
            position = rng.randrange(len(current))
            # Chọn ký tự thay thế trong các ký tự KHÁC ký tự đang ở vị trí đó.
            replacement = rng.choice(config.alphabet.replace(current[position], ""))
            # Tạo chuỗi hàng xóm: chỉ khác chuỗi hiện tại đúng một vị trí.
            candidate = current[:position] + replacement + current[position + 1:]
        # Nhánh tìm kiếm ngẫu nhiên, và cũng là bước khởi tạo của leo đồi.
        else:
            # Sinh một chuỗi ngẫu nhiên hoàn toàn mới.
            candidate = run.random_candidate()
        # Đánh giá chuỗi ứng viên (tốn 1 lần fitness).
        score = run.evaluate(candidate)
        # Leo đồi chấp nhận chuỗi mới nếu điểm không giảm (>= giúp đi ngang qua vùng bằng phẳng).
        if algorithm == "hill" and score >= current_score:
            # Cập nhật lời giải hiện tại.
            current, current_score = candidate, score


# Hàm công khai: chạy một thuật toán với một cấu hình, trả về SearchResult.
def run_search(config: SearchConfig, algorithm: str = "ga") -> SearchResult:
    # Kiểm tra cấu hình (báo lỗi nếu sai).
    config.check()
    # Tạo trạng thái mới cho lần chạy này.
    run = _Run(config)
    # Thuật toán chính: GA.
    if algorithm == "ga":
        # Chạy giải thuật di truyền, nhận lịch sử từng thế hệ.
        history = _genetic(run)
    # Còn lại là một trong ba đối chứng.
    else:
        # Đối chứng không có thế hệ nên lịch sử rỗng.
        history = []
        # Chạy phương pháp đối chứng tương ứng.
        _baseline(run, algorithm)
    # Số thế hệ GA đã chạy = số thứ tự thế hệ cuối; đối chứng để None.
    generations = history[-1].generation if history else None
    # Đóng gói kết quả: thuật toán, cấu hình, chuỗi tốt nhất, fitness, số lần đánh giá,
    return SearchResult(algorithm, config, run.best, run.best_fitness, run.evaluations,
                        # số thế hệ, lý do dừng và lịch sử.
                        generations, run.reason, history)


# Chạy thử GA một lần và in bảng từng thế hệ: python genetic_algorithm.py
def main():
    # Đặt stdout sang UTF-8 để in được tiếng Việt và ký tự μ trên console Windows.
    if hasattr(sys.stdout, "reconfigure"):
        # Đổi bảng mã đầu ra.
        sys.stdout.reconfigure(encoding="utf-8")
    # Tạo bộ đọc tham số dòng lệnh.
    parser = argparse.ArgumentParser(description="Chạy thử GA tìm chuỗi mật khẩu mục tiêu và in từng thế hệ.")
    # INPUT 1: mật khẩu mục tiêu.
    parser.add_argument("--target", default="Opti2026", help="mật khẩu mục tiêu (mặc định Opti2026)")
    # INPUT 2: tập ký tự.
    parser.add_argument("--charset", choices=CHARSETS, default="alnum", help="tập ký tự (mặc định alnum, 62 ký tự)")
    # INPUT 3: kích thước quần thể N.
    parser.add_argument("--population", type=int, default=100, help="kích thước quần thể N (mặc định 100)")
    # INPUT 4: xác suất lai ghép.
    parser.add_argument("--crossover", type=float, default=0.85, help="xác suất lai ghép (mặc định 0.85)")
    # INPUT 5: xác suất đột biến μ cho mỗi ký tự.
    parser.add_argument("--mutation", type=float, default=0.04, help="xác suất đột biến μ (mặc định 0.04)")
    # INPUT 6: số thế hệ tối đa.
    parser.add_argument("--generations", type=int, default=500, help="số thế hệ tối đa (mặc định 500)")
    # Đọc tham số người dùng nhập.
    args = parser.parse_args()
    # Tạo cấu hình từ mật khẩu, tập ký tự và kích thước quần thể...
    config = SearchConfig(target=args.target, alphabet=CHARSETS[args.charset], population_size=args.population,
                          # ...xác suất lai ghép, đột biến và số thế hệ tối đa...
                          crossover_rate=args.crossover, mutation_rate=args.mutation, max_generations=args.generations,
                          # ...ngân sách N × (số thế hệ + 1) đủ cho mọi thế hệ, nên GA chỉ dừng khi tìm thấy hoặc hết thế hệ.
                          max_evaluations=args.population * (args.generations + 1))
    # Bắt lỗi cấu hình để in thông báo gọn thay vì traceback.
    try:
        # Chạy GA.
        result = run_search(config)
    # Cấu hình sai (vd: tập ký tự thiếu ký tự của mật khẩu).
    except ValueError as exc:
        # In lỗi theo chuẩn argparse rồi thoát.
        parser.error(str(exc))
    # Độ dài mật khẩu L và số ký tự |A|.
    length, size = len(config.target), len(config.alphabet)
    # In lại input: mật khẩu, độ dài và kích thước không gian tìm kiếm |A|^L.
    print(f"Mật khẩu mục tiêu: {config.target} (L = {length}, tập {size} ký tự, không gian {size}^{length} ≈ {size ** length:.1e} chuỗi)")
    # In các tham số GA đang dùng.
    print(f"Tham số: N = {config.population_size}, lai ghép {config.crossover_rate}, đột biến μ = {config.mutation_rate}, "
          # Các tham số cố định.
          f"tối đa {config.max_generations} thế hệ, tournament k = {config.tournament_size}, elitism {config.elitism}, seed {config.seed}\n")
    # Độ rộng cột chuỗi: đủ chứa mật khẩu và tiêu đề cột.
    width = max(length, len("Chuỗi tốt nhất"))
    # In tiêu đề bảng từng thế hệ (giống các bảng thế hệ trong slide).
    print(f"{'Thế hệ':>6}  {'Chuỗi tốt nhất':<{width}}  {'Fitness':>7}  {'TB quần thể':>11}  {'Số lần đánh giá':>15}")
    # Mỗi thế hệ một dòng.
    for snapshot in result.history:
        # Thế hệ, chuỗi tốt nhất và fitness dạng "số ký tự đúng / L"...
        print(f"{snapshot.generation:>6}  {snapshot.best:<{width}}  {f'{snapshot.best_fitness}/{length}':>7}  "
              # ...fitness trung bình của quần thể và tổng số lần đánh giá.
              f"{snapshot.mean_fitness:>11.2f}  {snapshot.evaluations:>15,}")
    # In output cuối: lý do dừng, chuỗi tốt nhất, fitness, số thế hệ và số lần đánh giá.
    print(f"\nKết quả: {STOP_REASONS[result.stop_reason]} · chuỗi tốt nhất {result.best} · fitness {result.best_fitness}/{length} · "
          # Số thế hệ và tổng số lần đánh giá fitness.
          f"{result.generations} thế hệ · {result.evaluations:,} lần đánh giá")


# Chỉ chạy main() khi file được chạy trực tiếp, không chạy khi experiments.py import file này.
if __name__ == "__main__":
    # Gọi hàm chính.
    main()
