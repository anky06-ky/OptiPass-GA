"""Giải thuật di truyền (GA) tìm chuỗi mật khẩu mục tiêu đã biết trước (mô phỏng, không dò mật khẩu thật).

Bấm Run trong VS Code hoặc chạy: python optipass/genetic_algorithm.py để nhập mật khẩu.
Chạy tự động với cấu hình có sẵn: python -m optipass.genetic_algorithm
"""

# Cho phép ghi kiểu dữ liệu kiểu mới (vd: "int | None") trên mọi bản Python 3.
from __future__ import annotations

# argparse: đọc tham số dòng lệnh khi chạy thử file này.
import argparse
# csv/json: lưu lịch sử và cấu hình để xem lại sau buổi demo.
import csv
import json
# sys: đổi bảng mã đầu ra sang UTF-8 để in được tiếng Việt trên Windows.
import sys
# unicodedata: chuẩn hoá chữ có dấu về dạng dựng sẵn (NFC) để mỗi chữ có dấu là đúng 1 ký tự.
import unicodedata
# dataclass: tạo lớp chứa dữ liệu.
from dataclasses import asdict, dataclass, replace
# datetime và Path: tạo thư mục kết quả riêng cho mỗi lần demo.
from datetime import datetime
# product: sinh tích Descartes, dùng để vét cạn mọi tổ hợp ký tự.
from itertools import product
from pathlib import Path
# Random: bộ sinh số ngẫu nhiên riêng, có seed để chạy lại ra đúng kết quả.
from random import Random
# Các tập ký tự có sẵn của Python: chữ hoa + thường, chữ thường, chữ số, dấu câu.
from string import ascii_letters, ascii_lowercase, digits, punctuation
from typing import Callable


# 67 chữ thường tiếng Việt có dấu: ă, â, đ, ê, ô, ơ, ư và 12 nguyên âm × 5 thanh (huyền, sắc, hỏi, ngã, nặng).
VIETNAMESE_LOWER = "àáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ"
# Các tập ký tự (alphabet A) có thể chọn.
CHARSETS = {
    # 10 chữ số 0–9.
    "digits": digits,
    # 26 chữ thường a–z.
    "lowercase": ascii_lowercase,
    # 62 ký tự: chữ hoa, chữ thường và chữ số.
    "alnum": ascii_letters + digits,
    # 95 ký tự ASCII in được: chữ, số, dấu câu và dấu cách (mặc định).
    "ascii": ascii_letters + digits + punctuation + " ",
    # 229 ký tự: 95 ký tự ASCII ở trên + 134 chữ tiếng Việt có dấu (thường và hoa).
    "vietnamese": ascii_letters + digits + punctuation + " " + VIETNAMESE_LOWER + VIETNAMESE_LOWER.upper(),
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

SELECTIONS = {"roulette": "Bánh xe roulette", "tournament": "Tournament"}
CROSSOVERS = {"one_point": "Lai một điểm", "uniform": "Lai ghép đều"}
PRESETS = {"slide": "Theo slide 12", "enhanced": "Nâng cấp nhẹ", "legacy": "Cấu hình cũ"}


# Tên tập ký tự nhỏ nhất chứa đủ mọi ký tự của chuỗi; không có tập nào thì trả về None.
def smallest_charset(text: str) -> str | None:
    # Các tập ký tự chứa đủ mọi ký tự của chuỗi.
    fitting = [name for name, chars in CHARSETS.items() if set(text) <= set(chars)]
    # Lấy tập ít ký tự nhất để không gian tìm kiếm |A|^L nhỏ nhất.
    return min(fitting, key=lambda name: len(CHARSETS[name]), default=None)


# Chọn tập ký tự cho mật khẩu khi người dùng không chỉ định: giữ tập đang dùng nếu đã đủ, thiếu thì đổi tập.
def charset_for(text: str, alphabet: str) -> str:
    # Tên của tập ký tự đang dùng (ví dụ "ascii").
    current = next(name for name, chars in CHARSETS.items() if chars == alphabet)
    # Đủ ký tự thì giữ nguyên (kết quả cũ không đổi); thiếu thì lấy tập nhỏ nhất đủ (không có thì giữ để check() báo lỗi).
    return current if set(text) <= set(alphabet) else smallest_charset(text) or current


# Cấu hình một lần chạy; frozen=True: không sửa được sau khi tạo, tránh vô tình thay đổi giữa lúc chạy.
@dataclass(frozen=True)
class SearchConfig:
    # Chuỗi mục tiêu t (mật khẩu giả lập) cần tìm; phải nằm trong tập ascii mặc định bên dưới.
    target: str = "Hello World"
    # Tập ký tự A được phép dùng để tạo chuỗi.
    alphabet: str = CHARSETS["ascii"]
    # Seed của bộ sinh ngẫu nhiên, giúp chạy lại ra cùng kết quả.
    seed: int = 42
    # Ngân sách: số lần tối đa được gọi hàm fitness (để so sánh công bằng giữa các thuật toán).
    max_evaluations: int = 20_000
    # Kích thước quần thể N (số cá thể mỗi thế hệ).
    population_size: int = 100
    # Số thế hệ tối đa của GA (không tính quần thể khởi tạo).
    max_generations: int = 800
    # Xác suất đột biến μ cho từng ký tự.
    mutation_rate: float = 0.04
    # Xác suất lai ghép mỗi lần tạo cá thể con.
    crossover_rate: float = 0.85
    # Số cá thể k tham gia mỗi vòng chọn lọc tournament.
    tournament_size: int = 3
    # Số cá thể tốt nhất được giữ nguyên sang thế hệ sau (elitism).
    elitism: int = 2
    selection_method: str = "roulette"
    crossover_method: str = "one_point"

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
            # Tìm tập ký tự nhỏ nhất chứa đủ mật khẩu để gợi ý.
            suggestion = smallest_charset(self.target)
            # Câu gợi ý: tên tập phù hợp, hoặc báo không có tập nào hỗ trợ.
            hint = f"Hãy chọn tập {suggestion}." if suggestion else "Không có tập ký tự nào chứa đủ các ký tự này."
            # Liệt kê các ký tự còn thiếu kèm gợi ý để người dùng chọn tập ký tự khác.
            raise ValueError(f"Tập ký tự chưa chứa: {', '.join(repr(c) for c in sorted(missing))}. {hint}")
        # Phải được phép đánh giá ít nhất 1 lần.
        if self.max_evaluations < 1:
            # Báo lỗi ngân sách.
            raise ValueError("Ngân sách đánh giá phải lớn hơn 0.")
        # Cần ít nhất 2 cá thể để có thể lai ghép.
        if self.population_size < 2:
            # Báo lỗi quần thể quá nhỏ.
            raise ValueError("Quần thể phải có ít nhất 2 cá thể.")
        if self.max_generations < 0:
            raise ValueError("Số thế hệ tối đa không được âm.")
        if self.selection_method not in SELECTIONS or self.crossover_method not in CROSSOVERS:
            raise ValueError("Phương pháp chọn lọc hoặc lai ghép không hợp lệ.")
        if not 0 <= self.elitism < self.population_size:
            raise ValueError("Elitism phải từ 0 đến N − 1 để còn tạo cá thể con.")
        if self.tournament_size < 1:
            raise ValueError("Kích thước tournament phải lớn hơn 0.")
        # Hai tỷ lệ phải là xác suất trong [0, 1].
        if not 0 <= self.mutation_rate <= 1 or not 0 <= self.crossover_rate <= 1:
            # Báo lỗi tỷ lệ ngoài khoảng.
            raise ValueError("Tỷ lệ đột biến và lai ghép phải nằm trong [0, 1].")


def preset_config(name: str = "enhanced") -> SearchConfig:
    """Use slide 12 as the reference and keep the old setup reproducible."""
    if name == "slide":
        return SearchConfig(crossover_rate=0.0, elitism=0)
    if name == "enhanced":
        return SearchConfig()
    if name == "legacy":
        return SearchConfig(target="Opti2026", alphabet=CHARSETS["alnum"],
                            selection_method="tournament", crossover_method="uniform")
    raise ValueError(f"Cấu hình mẫu không hợp lệ: {name}")


# Hàm thích nghi F(s) (hàm mục tiêu cần tối đa hoá): đếm số vị trí có ký tự trùng với mục tiêu.
def fitness(candidate: str, target: str) -> int:
    # zip ghép từng cặp ký tự cùng vị trí; a == b cho True (=1) hoặc False (=0); sum cộng lại thành F(s).
    return sum(a == b for a, b in zip(candidate, target))


@dataclass(frozen=True)
class BreedingExample:
    """One actual evaluated child, captured without additional random draws."""
    parent_a: str
    parent_b: str
    parent_a_fitness: int
    parent_b_fitness: int
    parent_a_probability: float | None
    parent_b_probability: float | None
    crossed: bool
    crossover_point: int | None
    before_mutation: str
    child: str
    mutation_positions: tuple[int, ...]
    child_fitness: int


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
    population: tuple[tuple[str, int], ...] = ()
    reproduction: BreedingExample | None = None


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
def _snapshot(run: _Run, generation: int, population: list, *, capture_details: bool = False,
              reproduction: BreedingExample | None = None) -> Snapshot:
    # Fitness trung bình = tổng điểm / số cá thể.
    mean = sum(score for _, score in population) / len(population)
    # Đóng gói thành Snapshot.
    return Snapshot(generation, run.evaluations, run.best, run.best_fitness, mean,
                    tuple(population) if capture_details else (), reproduction)


def roulette_probabilities(population: list | tuple) -> tuple[float, ...]:
    """Use p_i = f_i / sum(f); select uniformly when every fitness is zero."""
    if not population:
        return ()
    total = sum(score for _, score in population)
    return tuple(score / total if total else 1 / len(population) for _, score in population)


def _roulette(population: list, rng: Random) -> str:
    weights = [score for _, score in population]
    if not any(weights):
        return rng.choice(population)[0]
    return rng.choices(population, weights=weights, k=1)[0][0]


def _one_point(first: str, second: str, rng: Random) -> tuple[str, int | None]:
    """Choose an internal cut; one-gene chromosomes have no valid cut."""
    if len(first) < 2:
        return first, None
    point = rng.randrange(1, len(first))
    return first[:point] + second[point:], point


# Bước 3 – Chọn lọc tournament: bốc ngẫu nhiên k cá thể, trả về chuỗi của cá thể có fitness cao nhất.
def _tournament(population: list, k: int, rng: Random) -> str:
    # Bốc ngẫu nhiên k cá thể khác nhau (không quá số cá thể đang có).
    contestants = rng.sample(population, k=min(k, len(population)))
    # Lấy cá thể có fitness ([1]) cao nhất, chỉ trả về chuỗi ([0]).
    return max(contestants, key=lambda individual: individual[1])[0]


# Giải thuật di truyền: khởi tạo -> lặp (elitism, chọn lọc, lai ghép, đột biến, đánh giá); trả về lịch sử từng thế hệ.
def _genetic(run: _Run, on_generation: Callable[[Snapshot], None] | None = None, *,
             capture_details: bool = False) -> list[Snapshot]:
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
    history = [_snapshot(run, generation, population, capture_details=capture_details)]
    if on_generation is not None:
        on_generation(history[-1])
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
        scores = dict(population) if capture_details else {}
        probabilities = (dict(zip((candidate for candidate, _ in population), roulette_probabilities(population)))
                         if capture_details and config.selection_method == "roulette" else {})
        example = None
        # Bước 6 – Elitism: chép thẳng E cá thể tốt nhất sang thế hệ mới, dùng lại điểm cũ (không tốn ngân sách).
        children = population[:config.elitism]
        # Tạo cá thể con cho đến khi đủ N hoặc phải dừng.
        while len(children) < config.population_size and not run.stopped():
            # Bước 3 – Chọn cha mẹ theo fitness, độc lập và có hoàn lại.
            if config.selection_method == "roulette":
                first, second = _roulette(population, rng), _roulette(population, rng)
            else:
                first = _tournament(population, config.tournament_size, rng)
                second = _tournament(population, config.tournament_size, rng)
            parent_a, parent_b = first, second
            point = None
            crossed = rng.random() < config.crossover_rate
            # Bước 4 – Slide 12 bỏ lai ghép; bản nâng cấp dùng một điểm cắt.
            if crossed:
                if config.crossover_method == "one_point":
                    first, point = _one_point(first, second, rng)
                    crossed = point is not None
                else:
                    first = "".join(a if rng.random() < 0.5 else b for a, b in zip(first, second))
            # Bước 5 – Đột biến: mỗi ký tự có xác suất μ bị thay bằng một ký tự ngẫu nhiên (có thể trùng ký tự cũ).
            child = "".join(rng.choice(config.alphabet) if rng.random() < config.mutation_rate else char
                            # Duyệt từng ký tự của chuỗi sau lai ghép.
                            for char in first)
            # Đánh giá cá thể con (tốn 1 lần fitness) rồi thêm vào thế hệ mới.
            score = run.evaluate(child)
            children.append((child, score))
            if capture_details:
                positions = tuple(index for index, (before, after) in enumerate(zip(first, child)) if before != after)
                if example is None or (not example.mutation_positions and positions):
                    example = BreedingExample(parent_a, parent_b, scores[parent_a], scores[parent_b],
                                              probabilities.get(parent_a), probabilities.get(parent_b),
                                              crossed, point, first, child, positions, score)
        # Thế hệ mới thay thế hoàn toàn thế hệ cũ.
        population = children
        # Ghi snapshot của thế hệ này.
        history.append(_snapshot(run, generation, population, capture_details=capture_details,
                                 reproduction=example))
        if on_generation is not None:
            on_generation(history[-1])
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
def run_search(config: SearchConfig, algorithm: str = "ga", *,
               on_generation: Callable[[Snapshot], None] | None = None,
               capture_details: bool = False) -> SearchResult:
    # Kiểm tra cấu hình (báo lỗi nếu sai).
    config.check()
    # Tạo trạng thái mới cho lần chạy này.
    run = _Run(config)
    # Thuật toán chính: GA.
    if algorithm == "ga":
        # Chạy giải thuật di truyền, nhận lịch sử từng thế hệ.
        history = _genetic(run, on_generation, capture_details=capture_details)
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


# Dấu ^ là ký tự đúng vị trí; dấu . là ký tự sai vị trí.
def match_positions(candidate: str, target: str) -> str:
    return "".join("^" if char == expected else "." for char, expected in zip(candidate, target))


# Tóm tắt bằng tiếng Việt để in trên terminal và lưu vào report.txt.
def format_result(result: SearchResult) -> str:
    config = result.config
    length = len(config.target)
    return (
        f"KẾT QUẢ: {'THÀNH CÔNG' if result.success else 'CHƯA TÌM THẤY'}\n"
        f"Mục tiêu        : {config.target}\n"
        f"Chuỗi tốt nhất  : {result.best}\n"
        f"Đúng vị trí     : {match_positions(result.best, config.target)} (^ đúng, . sai)\n"
        f"Fitness         : {result.best_fitness}/{length}\n"
        f"Tỷ lệ vị trí đúng: {result.best_fitness / length:.1%} · còn sai {length - result.best_fitness} vị trí\n"
        f"Số thế hệ       : {result.generations}\n"
        f"Số lần đánh giá : {result.evaluations:,}\n"
        f"Lý do dừng      : {STOP_REASONS[result.stop_reason]}\n"
        f"Cấu hình        : N={config.population_size}, lai={config.crossover_rate}, μ={config.mutation_rate}, "
        f"chọn={SELECTIONS[config.selection_method]}, {CROSSOVERS[config.crossover_method]}, "
        f"elitism={config.elitism}, seed={config.seed}\n"
        f"Giới hạn        : {config.max_generations} thế hệ, {config.max_evaluations:,} lần đánh giá\n"
        "Lưu ý: tỷ lệ vị trí đúng không phải xác suất tìm được mật khẩu."
    )


# Chỉ dùng thư viện chuẩn; CSV có BOM để Excel đọc đúng tiếng Việt.
def export_result(result: SearchResult, directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "report.txt").write_text(format_result(result) + "\n", encoding="utf-8")
    data = asdict(result)
    data["success"] = result.success
    (directory / "result.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (directory / "history.csv").open("w", newline="", encoding="utf-8-sig") as output:
        writer = csv.DictWriter(output, fieldnames=["generation", "evaluations", "best", "best_fitness", "mean_fitness"])
        writer.writeheader()
        writer.writerows({key: getattr(snapshot, key) for key in writer.fieldnames} for snapshot in result.history)
    return directory


# Chọn ví dụ có sẵn để không cần nhớ nhiều tham số khi thuyết trình.
def select_demo(args):
    presets = {
        "1": ("Opti2026", "alnum"),
        "2": ("789", "digits"),
        "3": ("Hello World", "ascii"),
        "4": ("Opti2026", "alnum"),
    }
    print("\nOPTIPASS GA — CHỌN VÍ DỤ DEMO")
    print("1. Cơ bản: Opti2026, tập chữ và số")
    print("2. Ngắn, dễ theo dõi: 789, tập chữ số")
    print("3. Có dấu cách: Hello World, tập ASCII")
    print("4. Minh họa dừng sớm: Opti2026, giới hạn 3 thế hệ")
    print("Nhấn Enter để chọn 1; nhập q để thoát.")
    while True:
        choice = input("Chọn [1–4]: ").strip().lower() or "1"
        if choice == "q":
            return False
        if choice in presets:
            args.target, args.charset = presets[choice]
            if choice == "4":
                args.generations = 3
            return True
        print("Vui lòng chọn 1, 2, 3, 4 hoặc q.")


def input_password(args):
    """Read a demo target and alphabet without changing the GA operators."""
    print("\nGENETIC ALGORITHM — ĐOÁN MẬT KHẨU")
    print("BƯỚC 1/2: Nhập mật khẩu để chương trình mô phỏng quá trình tìm kiếm.")
    # Chuẩn hoá chữ có dấu về dạng dựng sẵn (NFC) để mỗi chữ có dấu là 1 ký tự.
    args.target = unicodedata.normalize("NFC", input(f"Mật khẩu mục tiêu [Enter = {args.target}]: ") or args.target)
    # Ký tự ngoài mọi tập (vd: chữ Hán, emoji) thì GA không bao giờ sinh ra được, báo lỗi ngay.
    suggested = smallest_charset(args.target)
    # Không có tập nào chứa đủ ký tự của mật khẩu.
    if suggested is None:
        # Báo lỗi để người dùng nhập lại mật khẩu.
        raise ValueError("Mật khẩu có ký tự ngoài mọi tập ký tự; chỉ hỗ trợ ASCII và chữ tiếng Việt có dấu.")
    # Tự chọn tập nhỏ nhất đủ chứa mật khẩu vừa nhập, thay vì giữ tập của ví dụ trước.
    args.charset = suggested
    # In hướng dẫn bước 2: chọn tập ký tự (không phải nhập lại mật khẩu).
    print("\nBƯỚC 2/2: Chọn các ký tự GA được phép dùng để tạo chuỗi đoán.")
    # Nhắc rằng chỉ cần nhấn Enter là đủ.
    print("Chỉ cần nhấn Enter: chương trình tự chọn tập phù hợp với mật khẩu vừa nhập.")
    # Tránh việc người dùng gõ lại mật khẩu ở bước này.
    print("Không cần nhập lại mật khẩu ở bước này.")
    # In danh sách 5 tập ký tự đánh số 1–5.
    print("Nếu muốn tự chọn, nhập một số:")
    # Tập 1: digits.
    print("  1. Chỉ số 0–9")
    # Tập 2: lowercase.
    print("  2. Chỉ chữ thường a–z, không dấu")
    # Tập 3: alnum.
    print("  3. Chữ hoa, chữ thường và số; KHÔNG có dấu cách")
    # Tập 4: ascii.
    print("  4. Chữ, số, dấu câu và dấu cách; không có chữ tiếng Việt có dấu")
    # Tập 5: vietnamese.
    print("  5. Tất cả các ký tự trên và chữ tiếng Việt có dấu")
    # Ghép số 1–5 với tên tập theo đúng thứ tự trong CHARSETS.
    choices = dict(zip(("1", "2", "3", "4", "5"), CHARSETS))
    # Hỏi lại cho đến khi chọn được tập hợp lệ.
    while True:
        # Đọc lựa chọn, bỏ khoảng trắng thừa, đổi về chữ thường.
        choice = input(f"Nhấn Enter để tự chọn ({args.charset}), hoặc nhập số 1–5: ").strip().lower()
        # Số 1–5 đổi sang tên tập; gõ tên cũ (vd: ascii) vẫn được; Enter thì giữ tập tự chọn.
        charset = choices.get(choice, choice) or args.charset
        # Lựa chọn không phải tên tập ký tự nào.
        if charset not in CHARSETS:
            # Nhắc người dùng đang ở bước chọn tập ký tự.
            print("Bạn đang chọn tập ký tự, không phải nhập mật khẩu. Nhấn Enter để tự chọn, hoặc nhập số 1–5.")
        # Tập vừa chọn thiếu ký tự của mật khẩu (walrus := vừa gán vừa kiểm tra).
        elif missing := set(args.target) - set(CHARSETS[charset]):
            # Liệt kê ký tự còn thiếu, ghi rõ "dấu cách" cho dễ đọc.
            names = ", ".join("dấu cách" if char == " " else repr(char) for char in sorted(missing))
            # Báo thiếu và gợi ý nhấn Enter để dùng tập phù hợp.
            print(f"Lựa chọn này thiếu: {names}. Nhấn Enter để dùng tập phù hợp ({args.charset}).")
        # Tập hợp lệ và đủ ký tự.
        else:
            # Lưu tập đã chọn.
            args.charset = charset
            # Báo tập đã chọn và số ký tự |A| rồi bắt đầu chạy.
            print(f"\nĐã chọn tập {charset} ({len(CHARSETS[charset])} ký tự). Bắt đầu chạy GA...\n")
            # Thoát hàm, quay về main() để chạy GA.
            return


# Chạy thử GA một lần và in bảng từng thế hệ: python -m optipass.genetic_algorithm
def main(argv: list[str] | None = None):
    # Đặt đầu ra và thông báo lỗi sang UTF-8 để in đúng tiếng Việt trên Windows.
    if hasattr(sys.stdout, "reconfigure"):
        # Đổi bảng mã đầu ra.
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    # Tạo bộ đọc tham số dòng lệnh.
    parser = argparse.ArgumentParser(description="Chạy thử GA tìm chuỗi mật khẩu mục tiêu và in từng thế hệ.")
    parser.add_argument("--preset", choices=PRESETS, default="enhanced", help="slide, enhanced (mặc định) hoặc legacy")
    # INPUT 1: mật khẩu mục tiêu.
    parser.add_argument("--target", help="mật khẩu mục tiêu (mặc định Hello World; legacy: Opti2026)")
    # INPUT 2: tập ký tự.
    parser.add_argument("--charset", choices=CHARSETS,
                        # Lời giải thích khi gõ --help.
                        help="tập ký tự (mặc định ascii; legacy: alnum; mật khẩu có dấu tự chuyển sang vietnamese)")
    # INPUT 3: kích thước quần thể N.
    parser.add_argument("--population", type=int, default=100, help="kích thước quần thể N (mặc định 100)")
    # INPUT 4: xác suất lai ghép.
    parser.add_argument("--crossover", type=float, help="xác suất lai ghép (slide: 0; enhanced/legacy: 0.85)")
    parser.add_argument("--selection", choices=SELECTIONS, help="chọn lọc (mặc định roulette)")
    parser.add_argument("--crossover-method", choices=CROSSOVERS, help="kiểu lai (mặc định one_point)")
    parser.add_argument("--elitism", type=int, help="số cá thể giữ nguyên (slide: 0; enhanced/legacy: 2)")
    parser.add_argument("--details", action="store_true", help="lưu quần thể và ví dụ sinh con thật vào result.json")
    # INPUT 5: xác suất đột biến μ cho mỗi ký tự.
    parser.add_argument("--mutation", type=float, default=0.04, help="xác suất đột biến μ (mặc định 0.04)")
    # INPUT 6: số thế hệ tối đa.
    parser.add_argument("--generations", type=int, default=500, help="số thế hệ tối đa (mặc định 500)")
    parser.add_argument("--seed", type=int, default=42, help="seed ngẫu nhiên để tái lập kết quả (mặc định 42)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true", help="mở menu chọn ví dụ và tự lưu kết quả")
    mode.add_argument("--interactive", action="store_true", help="nhập mật khẩu rồi xem GA đoán qua từng thế hệ")
    parser.add_argument("--output", type=Path, help="thư mục lưu report.txt, history.csv và result.json")
    # Đọc tham số người dùng nhập.
    args = parser.parse_args(argv)
    base = preset_config(args.preset)
    # Mật khẩu: lấy từ --target hoặc của preset, chuẩn hoá chữ có dấu về dạng NFC.
    args.target = unicodedata.normalize("NFC", base.target if args.target is None else args.target)
    # Không ghi --charset thì dùng tập của preset; mật khẩu có ký tự ngoài tập đó thì tự đổi sang tập đủ chứa.
    args.charset = args.charset or charset_for(args.target, base.alphabet)
    if args.interactive:
        try:
            input_password(args)
        except (EOFError, KeyboardInterrupt):
            print("\nĐã thoát demo.")
            return
        except ValueError as exc:
            parser.error(str(exc))
    if args.demo:
        try:
            if not select_demo(args):
                return
        except (EOFError, KeyboardInterrupt):
            print("\nĐã thoát demo.")
            return
    # Tạo cấu hình từ mật khẩu, tập ký tự và kích thước quần thể...
    config = replace(base, target=args.target, alphabet=CHARSETS[args.charset], population_size=args.population,
                          # ...xác suất lai ghép, đột biến và số thế hệ tối đa...
                          crossover_rate=base.crossover_rate if args.crossover is None else args.crossover,
                          selection_method=args.selection or base.selection_method,
                          crossover_method=args.crossover_method or base.crossover_method,
                          elitism=base.elitism if args.elitism is None else args.elitism,
                          mutation_rate=args.mutation, max_generations=args.generations, seed=args.seed,
                          # ...ngân sách N × (số thế hệ + 1) đủ cho mọi thế hệ, nên GA chỉ dừng khi tìm thấy hoặc hết thế hệ.
                          max_evaluations=args.population * (args.generations + 1))
    # Kiểm tra cấu hình trước khi in input và tiến trình GA.
    try:
        config.check()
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
          # Tham số chọn lọc, elitism và seed.
          f"tối đa {config.max_generations} thế hệ, {SELECTIONS[config.selection_method]}, "
          f"{CROSSOVERS[config.crossover_method]}, elitism {config.elitism}, seed {config.seed}\n")
    # Độ rộng cột chuỗi: đủ chứa mật khẩu và tiêu đề cột.
    width = max(length, len("Chuỗi tốt nhất"))
    # In tiêu đề bảng từng thế hệ (giống các bảng thế hệ trong slide).
    print("Đúng vị trí: ^ = đúng, . = sai. TB quần thể là fitness trung bình; thế hệ 0 là lúc khởi tạo.\n")
    print(f"{'Thế hệ':>6}  {'Chuỗi tốt nhất':<{width}}  {'Đúng vị trí':<{width}}  {'Fitness':>7}  {'TB quần thể':>11}  {'Số lần đánh giá':>15}")
    # Callback in ngay khi GA hoàn thành từng thế hệ.
    def show_generation(snapshot):
        # Thế hệ, chuỗi tốt nhất và fitness dạng "số ký tự đúng / L"...
        print(f"{snapshot.generation:>6}  {snapshot.best:<{width}}  {match_positions(snapshot.best, config.target):<{width}}  {f'{snapshot.best_fitness}/{length}':>7}  "
              # ...fitness trung bình của quần thể và tổng số lần đánh giá.
              f"{snapshot.mean_fitness:>11.2f}  {snapshot.evaluations:>15,}", flush=True)
    result = run_search(config, on_generation=show_generation, capture_details=args.details)
    print("\n" + format_result(result))
    # Menu demo tự tạo thư mục riêng; khi chạy bằng tham số, chỉ lưu nếu có --output.
    destination = args.output
    if (args.demo or args.interactive) and destination is None:
        destination = Path("outputs") / datetime.now().strftime("demo_%Y%m%d_%H%M%S_%f")
    if destination is not None:
        try:
            export_result(result, destination)
        except OSError as exc:
            parser.exit(1, f"Không lưu được kết quả: {exc}\n")
        print(f"\nĐã lưu vào {destination.resolve()} (report.txt, history.csv, result.json)")


# Chỉ chạy main() khi file được chạy trực tiếp, không chạy khi experiments.py import file này.
if __name__ == "__main__":
    # Bấm Run vào file này sẽ hỏi mật khẩu; lệnh -m và các tham số cũ vẫn dùng như trước.
    direct_run = not __package__ and len(sys.argv) == 1
    main(["--interactive"] if direct_run else None)
