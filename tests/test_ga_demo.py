"""Regression checks for generation streaming and password input."""

import unicodedata
import unittest
from argparse import Namespace
from dataclasses import replace
from unittest.mock import patch

from optipass.genetic_algorithm import CHARSETS, SearchConfig, charset_for, input_password, run_search


class GADemoTests(unittest.TestCase):
    def test_observer_preserves_search_and_receives_every_generation(self):
        config = SearchConfig()
        reference = run_search(config)
        observed = []
        result = run_search(config, on_generation=observed.append)
        self.assertEqual(result, reference)
        self.assertEqual(observed, result.history)
        self.assertTrue(result.success)
        self.assertEqual(observed[0].generation, 0)
        self.assertEqual(observed[-1].best, config.target)

    def test_observer_is_called_before_the_next_generation(self):
        class StopAtInitialization(Exception):
            pass

        def observe(snapshot):
            self.assertEqual(snapshot.generation, 0)
            self.assertEqual(snapshot.evaluations, 100)
            raise StopAtInitialization

        with self.assertRaises(StopAtInitialization):
            run_search(SearchConfig(), on_generation=observe)

    def test_streaming_respects_budget_and_generation_limits(self):
        for config, reason in [
            (replace(SearchConfig(), max_evaluations=1), "budget"),
            (replace(SearchConfig(), max_generations=0), "generations"),
        ]:
            with self.subTest(reason=reason):
                observed = []
                result = run_search(config, on_generation=observed.append)
                self.assertEqual(result.stop_reason, reason)
                self.assertFalse(result.success)
                self.assertLessEqual(result.evaluations, config.max_evaluations)
                self.assertEqual(observed, result.history)
                self.assertEqual(len(observed), 1)

    def test_password_input_preserves_spaces_and_rejects_incompatible_alphabet(self):
        args = Namespace(target="Opti2026", charset="alnum")
        with patch("builtins.input", side_effect=[" Hello World ", "digits", "ascii"]), \
                patch("builtins.print"):
            input_password(args)
        self.assertEqual(args.target, " Hello World ")
        self.assertEqual(args.charset, "ascii")
        self.assertFalse(set(args.target) - set(CHARSETS[args.charset]))

    def test_vietnamese_password_uses_vietnamese_charset_and_is_found(self):
        # Gõ kiểu Unicode tổ hợp (NFD) vẫn được chuẩn hoá về 1 ký tự cho mỗi chữ có dấu.
        args = Namespace(target="Opti2026", charset="alnum")
        with patch("builtins.input", side_effect=[unicodedata.normalize("NFD", "Trần An Kỳ"), ""]), \
                patch("builtins.print"):
            input_password(args)
        self.assertEqual(args.target, "Trần An Kỳ")
        self.assertEqual(args.charset, "vietnamese")
        self.assertEqual(len(set(CHARSETS["vietnamese"])), len(CHARSETS["vietnamese"]))
        self.assertEqual(len(CHARSETS["vietnamese"]), 229)
        # Mật khẩu không dấu giữ nguyên tập cũ, nên các số liệu đã báo cáo không đổi.
        self.assertEqual(charset_for("Hello World", CHARSETS["ascii"]), "ascii")
        self.assertEqual(charset_for("Hello World", CHARSETS["alnum"]), "ascii")
        with self.assertRaisesRegex(ValueError, "vietnamese"):
            SearchConfig(target="Trần An Kỳ").check()
        config = replace(SearchConfig(), target="Kỳ Hải", alphabet=CHARSETS["vietnamese"],
                         max_generations=2000, max_evaluations=100 * 2001)
        self.assertTrue(run_search(config).success)


if __name__ == "__main__":
    unittest.main()
