"""Run the public Python files from outside the project, as an editor can do."""

import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


PROJECT = Path(__file__).resolve().parent.parent


class EntrypointTests(unittest.TestCase):
    def run_python(self, arguments, directory, entered=""):
        completed = subprocess.run(
            [sys.executable, *map(str, arguments)], cwd=directory, input=entered,
            text=True, encoding="utf-8", capture_output=True, timeout=30,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        return completed.stdout

    def test_run_search_file_without_flags_asks_for_password_and_saves_result(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = self.run_python(
                [PROJECT / "optipass/genetic_algorithm.py"], temporary, "789\n\n",
            )
            self.assertIn("BƯỚC 1/2", output)
            exports = list(Path(temporary).glob("outputs/demo_*/result.json"))
            self.assertEqual(len(exports), 1)
            result = json.loads(exports[0].read_text(encoding="utf-8"))
            self.assertTrue(result["success"])
            self.assertEqual(result["best"], "789")

    def test_search_file_with_flags_matches_module_without_prompting(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary)
            flags = ["--target", "789", "--charset", "digits", "--generations", "2"]
            output = self.run_python(
                [PROJECT / "optipass/genetic_algorithm.py", *flags, "--output", destination / "direct"],
                temporary,
            )
            self.assertNotIn("BƯỚC 1/2", output)
            self.run_python(
                ["-m", "optipass.genetic_algorithm", *flags, "--output", destination / "module"],
                PROJECT,
            )
            direct = json.loads((destination / "direct/result.json").read_text(encoding="utf-8"))
            module = json.loads((destination / "module/result.json").read_text(encoding="utf-8"))
            self.assertEqual(direct, module)

    def test_experiments_file_runs_and_exports_without_package_import_errors(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary) / "results"
            self.run_python(
                [PROJECT / "optipass/experiments.py", "--target", "789", "--charset", "digits",
                 "--repeats", "1", "--budget", "100", "--output", destination],
                temporary,
            )
            with (destination / "runs.csv").open(encoding="utf-8-sig", newline="") as source:
                rows = list(csv.DictReader(source))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["target"], "789")
            self.assertTrue((destination / "summary.csv").is_file())
            self.assertGreater((destination / "comparison.png").stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
