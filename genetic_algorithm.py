"""Tìm chuỗi mục tiêu đã biết trước. Không dùng mạng, không kiểm tra mật khẩu thật."""

# Cho phép ghi kiểu dữ liệu kiểu mới (vd: "int | None") và tham chiếu tới lớp chưa định nghĩa xong.
from __future__ import annotations

# dataclass: tạo lớp chứa dữ liệu; field: giá trị mặc định cho list; replace: sao chép đối tượng và đổi vài trường.
from dataclasses import dataclass, field, replace
# product: sinh tích Descartes, dùng để vét cạn mọi tổ hợp ký tự.
from itertools import product
# Random: bộ sinh số ngẫu nhiên riêng, có seed để chạy lại ra đúng kết quả.
from random import Random
# Các tập ký tự có sẵn của Python: chữ hoa + thường, chữ thường, chữ số, dấu câu.
from string import ascii_letters, ascii_lowercase, digits, punctuation
# perf_counter: đồng hồ chính xác cao để đo thời gian chạy.
from time import perf_counter
# Callable: kiểu dữ liệu cho tham số là hàm (callback).
from typing import Callable


# Các tập ký tự (alphabet A) mà người dùng có thể chọn.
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
# Mã thuật toán -> tên tiếng Việt hiển thị trên giao diện.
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
    # Người dùng bấm nút dừng.
    "cancelled": "Đã dừng theo yêu cầu",
    # Vét cạn đã thử hết mọi chuỗi mà không tìm thấy.
    "exhausted": "Đã duyệt hết không gian tìm kiếm",
}


# frozen=True: cấu hình không sửa được sau khi tạo, tránh vô tình thay đổi giữa lúc chạy.
@dataclass(frozen=True)
class SearchConfig:
    # Chuỗi mục tiêu t (mật khẩu giả lập) cần tìm.
    target: str = "Opti2026"
    # Tập ký tự A được phép dùng để tạo chuỗi.
    alphabet: str = CHARSETS["alnum"]
    # Seed của bộ sinh ngẫu nhiên, giúp chạy lại ra cùng kết quả.
    seed: int = 42
    # Ngân sách: số lần tối đa được gọi hàm fitness.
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
    # Kiểu lai ghép: "uniform" (đều) hoặc "one_point" (một điểm).
    crossover: str = "uniform"

    # Kiểm tra tính hợp lệ của cấu hình, trả về bản cấu hình đã chuẩn hoá.
    def validated(self) -> SearchConfig:
        # Bỏ ký tự trùng trong alphabet nhưng giữ nguyên thứ tự xuất hiện.
        config = replace(self, alphabet="".join(dict.fromkeys(self.alphabet)))
        # Chuỗi mục tiêu không được rỗng.
        if not config.target:
            # Báo lỗi bằng tiếng Việt để hiện lên giao diện.
            raise ValueError("Chuỗi mục tiêu không được để trống.")
        # Tập ký tự không được rỗng.
        if not config.alphabet:
            # Báo lỗi tập ký tự rỗng.
            raise ValueError("Tập ký tự không được để trống.")
        # Tìm các ký tự có trong mục tiêu nhưng không có trong alphabet.
        missing = set(config.target) - set(config.alphabet)
        # Nếu thiếu thì không bao giờ tìm ra mục tiêu, nên báo lỗi ngay.
        if missing:
            # Liệt kê các ký tự còn thiếu cho người dùng sửa.
            raise ValueError(f"Tập ký tự chưa chứa: {', '.join(repr(c) for c in sorted(missing))}.")
        # Duyệt các tham số bắt buộc phải là số nguyên.
        for name in ("seed", "max_evaluations", "population_size", "max_generations",
                     "tournament_size", "elitism"):
            # getattr lấy giá trị theo tên; kiểm tra có đúng kiểu int không.
            if not isinstance(getattr(config, name), int):
                # Báo tham số nào sai kiểu.
                raise ValueError(f"{name} phải là số nguyên.")
        # Phải được phép đánh giá ít nhất 1 lần.
        if config.max_evaluations < 1:
            # Báo lỗi ngân sách không hợp lệ.
            raise ValueError("Ngân sách đánh giá phải lớn hơn 0.")
        # Cần ít nhất 2 cá thể để có thể lai ghép.
        if config.population_size < 2:
            # Báo lỗi quần thể quá nhỏ.
            raise ValueError("Quần thể phải có ít nhất 2 cá thể.")
        # Số thế hệ có thể bằng 0 (chỉ khởi tạo) nhưng không được âm.
        if config.max_generations < 0:
            # Báo lỗi số thế hệ âm.
            raise ValueError("Giới hạn thế hệ không được âm.")
        # Tournament k phải từ 1 đến N (không thể chọn nhiều hơn số cá thể đang có).
        if not 1 <= config.tournament_size <= config.population_size:
            # Báo lỗi k ngoài khoảng cho phép.
            raise ValueError("Tournament k phải nằm trong khoảng 1 đến kích thước quần thể.")
        # Elitism phải nhỏ hơn N để còn chỗ cho cá thể con mới.
        if not 0 <= config.elitism < config.population_size:
            # Báo lỗi số cá thể giữ lại không hợp lệ.
            raise ValueError("Số cá thể giữ lại phải từ 0 đến N − 1.")
        # Hai tỷ lệ phải là xác suất trong [0, 1] (so sánh này cũng loại được giá trị NaN).
        if not 0 <= config.mutation_rate <= 1 or not 0 <= config.crossover_rate <= 1:
            # Báo lỗi tỷ lệ ngoài khoảng.
            raise ValueError("Tỷ lệ đột biến và lai ghép phải nằm trong [0, 1].")
        # Chỉ hỗ trợ hai kiểu lai ghép.
        if config.crossover not in ("uniform", "one_point"):
            # Báo lỗi kiểu lai ghép lạ.
            raise ValueError("Kiểu lai ghép không hợp lệ.")
        # Trả về cấu hình đã kiểm tra và đã bỏ ký tự trùng.
        return config


# Hàm thích nghi F(s): đếm số vị trí có ký tự trùng với mục tiêu.
def fitness(candidate: str, target: str) -> int:
    """Đếm số vị trí trùng khớp; mọi chuỗi ứng viên phải có cùng độ dài với mục tiêu."""
    # Hai chuỗi khác độ dài thì không so sánh từng vị trí được.
    if len(candidate) != len(target):
        # Báo lỗi độ dài không khớp.
        raise ValueError("Hai chuỗi phải có cùng độ dài.")
    # zip ghép từng cặp ký tự cùng vị trí; a == b cho True (=1) hoặc False (=0); sum cộng lại thành F(s).
    return sum(a == b for a, b in zip(candidate, target))


# Snapshot: một "ảnh chụp" trạng thái tại một mốc (thế hệ GA hoặc lô đối chứng), dùng để vẽ biểu đồ và xem lại.
@dataclass(frozen=True)
class Snapshot:
    # Số thứ tự thế hệ (GA) hoặc lô (đối chứng).
    iteration: int
    # Tổng số lần đã gọi fitness tính đến mốc này.
    evaluations: int
    # Chuỗi tốt nhất đã gặp.
    best: str
    # Fitness của chuỗi tốt nhất.
    best_fitness: int
    # Fitness trung bình của quần thể (chỉ GA có, đối chứng để None).
    mean_fitness: float | None = None
    # Tỷ lệ chuỗi khác nhau trong quần thể, đo độ đa dạng (chỉ GA có).
    diversity: float | None = None


# SearchResult: kết quả cuối cùng của một lần chạy tìm kiếm.
@dataclass
class SearchResult:
    # Mã thuật toán đã dùng ("ga", "random", "hill", "bruteforce").
    algorithm: str
    # Cấu hình đã dùng (đã kiểm tra hợp lệ).
    config: SearchConfig
    # Chuỗi tốt nhất tìm được.
    best: str
    # Fitness của chuỗi tốt nhất.
    best_fitness: int
    # Tổng số lần đã gọi fitness.
    evaluations: int
    # Số thế hệ (GA) hoặc số lô (đối chứng) đã chạy.
    iterations: int
    # Thời gian chạy tính bằng giây.
    elapsed_seconds: float
    # Lý do dừng (một khoá trong STOP_REASONS).
    stop_reason: str
    # Danh sách snapshot theo thời gian; default_factory tạo list mới cho mỗi kết quả.
    history: list[Snapshot] = field(default_factory=list)

    # Thuộc tính tính toán: thành công khi chuỗi tốt nhất trùng hoàn toàn với mục tiêu.
    @property
    def success(self) -> bool:
        # So sánh trực tiếp chuỗi tốt nhất với chuỗi mục tiêu.
        return self.best == self.config.target


# _Run: trạng thái dùng chung trong một lần chạy (đếm số lần đánh giá, lưu cá thể tốt nhất, lịch sử, lý do dừng).
class _Run:
    """Đếm mọi lần gọi fitness, kể cả lúc khởi tạo và các chuỗi trùng lặp."""

    # Khởi tạo trạng thái ban đầu của một lần chạy.
    def __init__(self, config, on_progress, should_stop):
        # Lưu cấu hình để các bước sau dùng.
        self.config = config
        # Bộ sinh ngẫu nhiên riêng theo seed (không dùng random toàn cục) để tái lập được kết quả.
        self.rng = Random(config.seed)
        # Hàm callback gọi mỗi khi có snapshot mới (giao diện dùng để cập nhật).
        self.on_progress = on_progress
        # Hàm trả True khi người dùng muốn dừng.
        self.should_stop = should_stop
        # Bộ đếm số lần đã gọi fitness.
        self.evaluations = 0
        # Chuỗi tốt nhất đã gặp (ban đầu chưa có).
        self.best = ""
        # Fitness tốt nhất; đặt -1 để chuỗi đầu tiên chắc chắn thay thế được.
        self.best_fitness = -1
        # Số thế hệ / lô đã chạy.
        self.iteration = 0
        # Lý do dừng; chuỗi rỗng nghĩa là chưa dừng.
        self.reason = ""
        # Danh sách các snapshot đã ghi.
        self.history = []

    # Kiểm tra điều kiện dừng; trả True nếu phải dừng và ghi lại lý do.
    def stopped(self) -> bool:
        # Ưu tiên 1: đã tìm thấy đích (fitness = độ dài L).
        if self.best_fitness == len(self.config.target):
            # Ghi lý do: tìm thấy.
            self.reason = "found"
        # Ưu tiên 2: người dùng yêu cầu dừng.
        elif self.should_stop():
            # Ghi lý do: bị huỷ.
            self.reason = "cancelled"
        # Ưu tiên 3: đã dùng hết ngân sách đánh giá.
        elif self.evaluations >= self.config.max_evaluations:
            # Ghi lý do: hết ngân sách.
            self.reason = "budget"
        # Có lý do (chuỗi khác rỗng) nghĩa là phải dừng.
        return bool(self.reason)

    # Tính fitness cho một chuỗi, tăng bộ đếm và cập nhật chuỗi tốt nhất.
    def evaluate(self, candidate: str) -> int:
        # Gọi hàm fitness F(s) so với mục tiêu.
        score = fitness(candidate, self.config.target)
        # Mỗi lần gọi fitness tốn 1 đơn vị ngân sách.
        self.evaluations += 1
        # Nếu chuỗi này tốt hơn chuỗi tốt nhất hiện có...
        if score > self.best_fitness:
            # ...thì lưu lại chuỗi và điểm của nó.
            self.best, self.best_fitness = candidate, score
        # Trả điểm để thuật toán dùng tiếp.
        return score

    # Sinh một chuỗi ngẫu nhiên có độ dài L từ alphabet.
    def random_candidate(self) -> str:
        # choices chọn có hoàn lại k = L ký tự; join ghép thành chuỗi.
        return "".join(self.rng.choices(self.config.alphabet, k=len(self.config.target)))

    # Ghi lại một snapshot; nếu có quần thể thì tính thêm fitness trung bình và độ đa dạng.
    def snapshot(self, population=None):
        # Mặc định không có số liệu quần thể (trường hợp đối chứng).
        mean = diversity = None
        # Chỉ GA truyền quần thể vào (danh sách các cặp (chuỗi, điểm)).
        if population:
            # Fitness trung bình = tổng điểm / số cá thể.
            mean = sum(score for _, score in population) / len(population)
            # Độ đa dạng = số chuỗi khác nhau / số cá thể (1 = không trùng chuỗi nào).
            diversity = len({s for s, _ in population}) / len(population)
        # Tạo snapshot; max(0, ...) để fitness không bị -1 khi chưa đánh giá chuỗi nào.
        snapshot = Snapshot(self.iteration, self.evaluations, self.best,
                            max(0, self.best_fitness), mean, diversity)
        # Lưu vào lịch sử để xem lại và xuất CSV.
        self.history.append(snapshot)
        # Nếu có callback (giao diện) thì gửi snapshot ra ngoài.
        if self.on_progress:
            # Gửi snapshot để giao diện vẽ cập nhật.
            self.on_progress(snapshot)


# Giải thuật di truyền (GA): khởi tạo -> lặp (elitism, chọn lọc, lai ghép, đột biến, đánh giá).
def _genetic(run: _Run):
    # Lấy cấu hình và bộ sinh ngẫu nhiên ra biến ngắn cho gọn.
    config, rng = run.config, run.rng
    # Quần thể là danh sách các cặp (chuỗi, fitness).
    population = []
    # Bước 1 – Khởi tạo: tạo N cá thể ngẫu nhiên.
    for _ in range(config.population_size):
        # Dừng sớm nếu đã tìm thấy đích, hết ngân sách hoặc bị huỷ ngay khi khởi tạo.
        if run.stopped():
            # Thoát vòng lặp khởi tạo.
            break
        # Sinh một chuỗi ngẫu nhiên.
        candidate = run.random_candidate()
        # Bước 2 – Đánh giá: tính fitness rồi thêm cặp (chuỗi, điểm) vào quần thể.
        population.append((candidate, run.evaluate(candidate)))
    # Ghi snapshot của quần thể ban đầu (thế hệ 0).
    run.snapshot(population)
    # Vòng lặp tiến hoá: chạy đến khi gặp một điều kiện dừng.
    while not run.stopped():
        # Kiểm tra giới hạn số thế hệ trước khi tạo thế hệ mới.
        if run.iteration >= config.max_generations:
            # Ghi lý do dừng: đạt giới hạn thế hệ.
            run.reason = "generations"
            # Thoát vòng lặp tiến hoá.
            break
        # Bắt đầu một thế hệ mới.
        run.iteration += 1
        # Điểm của cá thể tinh hoa được dùng lại; chỉ cá thể con mới đánh giá mới tốn ngân sách.
        # Sắp xếp quần thể theo fitness giảm dần (cá thể tốt nhất lên đầu).
        population.sort(key=lambda individual: individual[1], reverse=True)
        # Bước 6 – Elitism: chép thẳng E cá thể tốt nhất sang thế hệ mới.
        children = population[:config.elitism]
        # Tạo cá thể con cho đến khi đủ N hoặc phải dừng.
        while len(children) < config.population_size and not run.stopped():
            # Bước 3 – Chọn lọc tournament: chọn ra một cha/mẹ.
            def select():
                # Bốc ngẫu nhiên k cá thể khác nhau từ quần thể hiện tại.
                contestants = rng.sample(population, k=min(config.tournament_size, len(population)))
                # Lấy cá thể có fitness cao nhất trong k cá thể đó, chỉ trả về chuỗi ([0]).
                return max(contestants, key=lambda individual: individual[1])[0]

            # Chọn hai cha mẹ bằng hai vòng tournament độc lập.
            first, second = select(), select()
            # Bước 4 – Lai ghép: chỉ thực hiện với xác suất crossover_rate (0,85).
            if rng.random() < config.crossover_rate:
                # Lai ghép một điểm (cần chuỗi dài hơn 1 ký tự mới có chỗ cắt).
                if config.crossover == "one_point" and len(first) > 1:
                    # Chọn điểm cắt ngẫu nhiên trong khoảng [1, L-1].
                    cut = rng.randrange(1, len(first))
                    # Con = phần đầu của cha + phần sau của mẹ.
                    first = first[:cut] + second[cut:]
                # Lai ghép đều.
                elif config.crossover == "uniform":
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
        # Ghi snapshot của thế hệ này (fitness tốt nhất, trung bình, độ đa dạng).
        run.snapshot(population)


# Ba phương pháp đối chứng: ngẫu nhiên, leo đồi và vét cạn (dùng chung một vòng lặp).
def _baseline(run: _Run, algorithm: str):
    # Lấy cấu hình và bộ sinh ngẫu nhiên ra biến ngắn.
    config, rng = run.config, run.rng
    # Với vét cạn: tạo bộ duyệt mọi tổ hợp L ký tự theo thứ tự alphabet; thuật toán khác thì None.
    enumeration = product(config.alphabet, repeat=len(config.target)) if algorithm == "bruteforce" else None
    # Lời giải hiện tại của leo đồi và điểm của nó (ban đầu chưa có).
    current, current_score = "", -1
    # Bảng tra trước: với mỗi ký tự, danh sách các ký tự KHÁC nó (để leo đồi luôn đổi sang ký tự mới).
    alternatives = {char: config.alphabet.replace(char, "") for char in config.alphabet}
    # Lặp đến khi tìm thấy, hết ngân sách hoặc bị huỷ.
    while not run.stopped():
        # Nhánh vét cạn.
        if enumeration is not None:
            # Lấy tổ hợp kế tiếp.
            try:
                # next() trả về tuple ký tự; join thành chuỗi.
                candidate = "".join(next(enumeration))
            # Hết tổ hợp để thử.
            except StopIteration:
                # Ghi lý do: đã duyệt hết không gian tìm kiếm.
                run.reason = "exhausted"
                # Thoát vòng lặp.
                break
        # Nhánh leo đồi (khi đã có lời giải hiện tại).
        elif algorithm == "hill" and current:
            # Chọn ngẫu nhiên một vị trí để thay đổi.
            position = rng.randrange(len(current))
            # Lấy danh sách ký tự khác với ký tự đang ở vị trí đó.
            choices = alternatives[current[position]]
            # Chọn ngẫu nhiên ký tự thay thế (alphabet chỉ có 1 ký tự thì giữ nguyên).
            replacement = rng.choice(choices) if choices else current[position]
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
        # Cứ mỗi N lần đánh giá thì gom thành một "lô" để vẽ biểu đồ.
        if run.evaluations % config.population_size == 0:
            # Tăng số lô.
            run.iteration += 1
            # Ghi snapshot (không có số liệu quần thể).
            run.snapshot()
    # Khi dừng, nếu lô cuối chưa đủ N lần thì vẫn ghi thêm một snapshot cuối cho khớp tổng số đánh giá.
    if not run.history or run.history[-1].evaluations != run.evaluations:
        # Tăng số lô cho lô cuối chưa đầy.
        run.iteration += 1
        # Ghi snapshot cuối.
        run.snapshot()


# Hàm công khai: chạy một thuật toán với một cấu hình, trả về SearchResult.
def run_search(
    # Cấu hình tìm kiếm (sẽ được kiểm tra hợp lệ).
    config: SearchConfig,
    # Thuật toán cần chạy, mặc định là GA.
    algorithm: str = "ga",
    # Callback nhận từng snapshot (giao diện dùng); None nếu không cần.
    on_progress: Callable[[Snapshot], None] | None = None,
    # Hàm kiểm tra người dùng có bấm dừng không; None nếu không cần.
    should_stop: Callable[[], bool] | None = None,
) -> SearchResult:
    """Chạy có thể tái lập nhờ bộ sinh ngẫu nhiên riêng; callback của giao diện nhận các mốc theo dõi."""
    # Kiểm tra và chuẩn hoá cấu hình (báo lỗi nếu sai).
    config = config.validated()
    # Thuật toán phải nằm trong danh sách hỗ trợ.
    if algorithm not in ALGORITHMS:
        # Báo lỗi thuật toán không tồn tại.
        raise ValueError("Thuật toán không hợp lệ.")
    # Bắt đầu đo thời gian.
    started = perf_counter()
    # Tạo trạng thái chạy; nếu không có should_stop thì dùng hàm luôn trả False (không bao giờ huỷ).
    run = _Run(config, on_progress, should_stop or (lambda: False))
    # Chọn thuật toán: GA.
    if algorithm == "ga":
        # Chạy giải thuật di truyền.
        _genetic(run)
    # Còn lại là một trong ba đối chứng.
    else:
        # Chạy phương pháp đối chứng tương ứng.
        _baseline(run, algorithm)
    # Đóng gói kết quả: thuật toán, cấu hình, chuỗi tốt nhất, fitness (không âm),
    return SearchResult(algorithm, config, run.best, max(0, run.best_fitness),
                        # số lần đánh giá, số thế hệ/lô, thời gian chạy (giây),
                        run.evaluations, run.iteration, perf_counter() - started,
                        # lý do dừng và toàn bộ lịch sử snapshot.
                        run.reason, run.history)
