"""Keep lesson and enhanced experiment summaries distinguishable."""

import unittest
from dataclasses import replace

from optipass.experiments import run_experiments, summarize
from optipass.genetic_algorithm import CHARSETS, preset_config


class ExperimentTests(unittest.TestCase):
    def test_summaries_do_not_merge_different_ga_operators(self):
        rows = []
        for preset in ("slide", "enhanced"):
            config = replace(preset_config(preset), target="789", alphabet=CHARSETS["digits"],
                             population_size=10, max_generations=2)
            rows.extend(run_experiments(config, 1, ["ga"]))
        summaries = summarize(rows)
        self.assertEqual(len(summaries), 2)
        self.assertEqual({row["crossover_rate"] for row in summaries}, {0, 0.85})
        self.assertEqual({row["elitism"] for row in summaries}, {0, 2})
        self.assertEqual({row["alphabet"] for row in rows}, {CHARSETS["digits"]})

    def test_baseline_rows_have_no_ga_operator_metadata(self):
        config = replace(preset_config(), target="7", alphabet=CHARSETS["digits"], max_evaluations=20)
        rows = run_experiments(config, 1, ["random", "hill", "bruteforce"])
        self.assertEqual(len(summarize(rows)), 3)
        self.assertTrue(all(row["selection_method"] is None and row["elitism"] is None for row in rows))


if __name__ == "__main__":
    unittest.main()
