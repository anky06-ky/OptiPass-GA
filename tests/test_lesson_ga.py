"""Check the lesson operators, truthful traces, and historical reproduction."""

import csv
import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from random import Random
from unittest.mock import Mock

from optipass.genetic_algorithm import (
    CHARSETS, SearchConfig, _one_point, _roulette, export_result, fitness,
    preset_config, roulette_probabilities, run_search,
)
from optipass.gui import describe_reproduction


class LessonGATests(unittest.TestCase):
    def test_roulette_matches_slide_22_weights_and_zero_fitness_fallback(self):
        population = [("01011", 22), ("11001", 50), ("00111", 14), ("01100", 24)]
        probabilities = roulette_probabilities(population)
        for actual, expected in zip(probabilities, (22/110, 50/110, 14/110, 24/110)):
            self.assertAlmostEqual(actual, expected)
        self.assertAlmostEqual(sum(probabilities), 1)
        zeros = [("a", 0), ("b", 0)]
        self.assertEqual(roulette_probabilities(zeros), (0.5, 0.5))
        rng = Random(42)
        self.assertEqual({_roulette(zeros, rng) for _ in range(20)}, {"a", "b"})
        self.assertTrue(all(_roulette([("a", 0), ("b", 5)], rng) == "b" for _ in range(20)))

    def test_one_point_matches_slide_18_and_has_no_cut_for_a_single_gene(self):
        rng = Mock()
        rng.randrange.return_value = 2
        self.assertEqual(_one_point("11000", "10011", rng), ("11011", 2))
        rng.randrange.assert_called_once_with(1, 5)
        rng.reset_mock()
        self.assertEqual(_one_point("a", "b", rng), ("a", None))
        rng.randrange.assert_not_called()

    def test_slide_reference_has_no_crossover_or_elitism(self):
        config = replace(preset_config("slide"), max_generations=4, population_size=10)
        result = run_search(config, capture_details=True)
        self.assertEqual(config.target, "Hello World")
        self.assertEqual(config.alphabet, CHARSETS["ascii"])
        self.assertEqual(config.elitism, 0)
        for row in result.history[1:]:
            self.assertFalse(row.reproduction.crossed)
            self.assertEqual(row.reproduction.parent_a, row.reproduction.before_mutation)
            self.assertEqual(row.evaluations, 10 * (row.generation + 1))

    def test_traces_preserve_rng_and_match_evaluated_children(self):
        config = replace(SearchConfig(), population_size=12, max_generations=5,
                         crossover_rate=1, mutation_rate=1)
        compact = run_search(config)
        detailed = run_search(config, capture_details=True)
        self.assertEqual((compact.best, compact.evaluations, compact.stop_reason),
                         (detailed.best, detailed.evaluations, detailed.stop_reason))
        self.assertEqual(compact.history, [replace(row, population=(), reproduction=None) for row in detailed.history])
        self.assertIn("KHỞI TẠO", describe_reproduction(detailed.history[0]))
        for previous, row in zip(detailed.history, detailed.history[1:]):
            example = row.reproduction
            self.assertIn((example.parent_a, example.parent_a_fitness), previous.population)
            self.assertIn((example.parent_b, example.parent_b_fitness), previous.population)
            self.assertAlmostEqual(example.parent_a_probability,
                                   example.parent_a_fitness / sum(score for _, score in previous.population))
            cut = example.crossover_point
            self.assertTrue(1 <= cut < len(config.target))
            self.assertEqual(example.before_mutation, example.parent_a[:cut] + example.parent_b[cut:])
            self.assertEqual(example.mutation_positions,
                             tuple(i for i, pair in enumerate(zip(example.before_mutation, example.child)) if pair[0] != pair[1]))
            self.assertEqual(example.child_fitness, fitness(example.child, config.target))
            self.assertIn((example.child, example.child_fitness), row.population)
            self.assertIn(repr(example.child), describe_reproduction(row))

    def test_enhanced_elitism_keeps_the_best_in_the_next_population(self):
        config = replace(SearchConfig(), population_size=12, max_generations=5)
        result = run_search(config, capture_details=True)
        for previous, current in zip(result.history, result.history[1:]):
            self.assertIn(max(previous.population, key=lambda item: item[1]), current.population)

    def test_single_gene_and_partial_generation_respect_budget(self):
        config = SearchConfig(target="a", alphabet="ab", population_size=4, elitism=0, crossover_rate=1)
        result = run_search(config, capture_details=True)
        self.assertTrue(result.success)
        limited = run_search(replace(SearchConfig(), max_evaluations=103), capture_details=True)
        self.assertEqual(limited.evaluations, 103)
        self.assertEqual(limited.stop_reason, "budget")
        self.assertEqual(len(limited.history[-1].population), 5)

    def test_legacy_preset_still_reproduces_the_original_result(self):
        result = run_search(preset_config("legacy"), capture_details=True)
        self.assertEqual((result.best, result.generations, result.evaluations), ("Opti2026", 12, 1270))

    def test_invalid_operator_settings_are_rejected(self):
        for changes in ({"elitism": -1}, {"elitism": 100}, {"tournament_size": 0},
                        {"selection_method": "unknown"}, {"crossover_method": "unknown"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                replace(SearchConfig(), **changes).check()

    def test_detailed_json_and_summary_csv_export_together(self):
        result = run_search(replace(SearchConfig(), max_generations=2), capture_details=True)
        with tempfile.TemporaryDirectory() as temporary:
            export_result(result, Path(temporary))
            data = json.loads((Path(temporary) / "result.json").read_text(encoding="utf-8"))
            self.assertEqual(data["config"]["selection_method"], "roulette")
            self.assertEqual(data["history"][1]["reproduction"]["child"], result.history[1].reproduction.child)
            with (Path(temporary) / "history.csv").open(encoding="utf-8-sig", newline="") as source:
                rows = list(csv.DictReader(source))
            self.assertEqual(len(rows), len(result.history))
            self.assertEqual(len(rows[0]), 5)


if __name__ == "__main__":
    unittest.main()
