"""Check desktop configuration and worker completion/cancellation without Tk."""

import unittest
import unicodedata
from queue import Queue
from threading import Event, Thread

from optipass.gui import AUTO_CHARSET, DEFAULTS, OptiPassApp, make_config
from optipass.genetic_algorithm import CHARSETS, VIETNAMESE_LOWER, run_search


class DesktopGATests(unittest.TestCase):
    def test_auto_charset_accepts_all_vietnamese_uppercase_and_combining_accents(self):
        for target in ["TRẦN AN KỲ", "ĐỖ THỊ ÁNH", " Trần An Kỳ ",
                       VIETNAMESE_LOWER + VIETNAMESE_LOWER.upper()]:
            for form in ("NFC", "NFD"):
                with self.subTest(target=target, form=form):
                    config = make_config({**DEFAULTS, "target": unicodedata.normalize(form, target)})
                    self.assertEqual(config.target, target)
                    self.assertEqual(config.alphabet, CHARSETS["vietnamese"])
                    config.check()

    def test_auto_charset_tracks_target_and_keeps_manual_choices(self):
        self.assertEqual(DEFAULTS["charset"], AUTO_CHARSET)
        for target, name in [("789", "digits"), ("abc", "lowercase"),
                             ("Abc123", "alnum"), ("Tran An Ky", "ascii")]:
            with self.subTest(target=target):
                config = make_config({**DEFAULTS, "target": target})
                self.assertEqual(config.alphabet, CHARSETS[name])
        manual = make_config({**DEFAULTS, "target": "789", "charset": "vietnamese"})
        self.assertEqual(manual.alphabet, CHARSETS["vietnamese"])
        with self.assertRaisesRegex(ValueError, "vietnamese"):
            make_config({**DEFAULTS, "target": "Ầ", "charset": "ascii"})
        with self.assertRaisesRegex(ValueError, "chưa hỗ trợ"):
            make_config({**DEFAULTS, "target": "🔑"})

    def test_form_keeps_target_spaces_and_accepts_decimal_comma(self):
        config = make_config({**DEFAULTS, "target": " Hello World ", "charset": "ascii", "mutation": "0,04"})
        self.assertEqual(config.target, " Hello World ")
        self.assertEqual(config.mutation_rate, 0.04)
        self.assertEqual(config.max_evaluations, 50100)

    def test_form_rejects_invalid_inputs_and_population_without_children(self):
        for changes in [
            {"target": ""}, {"population": "2"}, {"population": "abc"},
            {"mutation": "nan"}, {"crossover": "1.2"}, {"generations": "-1"},
            {"target": "Hello World", "charset": "alnum"},
        ]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                make_config({**DEFAULTS, **changes})

    def worker(self):
        app = OptiPassApp.__new__(OptiPassApp)
        app.events = Queue()
        app.cancel = Event()
        return app

    def test_worker_streams_generations_then_the_original_ga_result(self):
        app = self.worker()
        config = make_config(DEFAULTS)
        app.search(config, 0)
        events = []
        while not app.events.empty():
            events.append(app.events.get_nowait())
        self.assertEqual(events[0][0], "generation")
        self.assertEqual(events[-1][0], "finished")
        result = events[-1][1]
        self.assertTrue(result.success)
        self.assertEqual(result, run_search(config, capture_details=True))
        self.assertEqual(result.config.selection_method, "roulette")
        self.assertTrue(result.history[0].population)
        self.assertEqual([payload for kind, payload in events if kind == "generation"], result.history)

    def test_slide_form_disables_crossover_and_allows_population_two_without_elites(self):
        config = make_config({**DEFAULTS, "preset": "slide", "crossover": "0", "elitism": "0", "population": "2"})
        self.assertEqual(config.target, "Hello World")
        self.assertEqual(config.crossover_rate, 0)
        self.assertEqual(config.elitism, 0)
        self.assertEqual(config.selection_method, "roulette")

    def test_cancelled_worker_reports_cancellation_without_finished_result(self):
        app = self.worker()
        app.cancel.set()
        app.search(make_config(DEFAULTS), 0)
        self.assertEqual(app.events.get_nowait(), ("cancelled", None))
        self.assertTrue(app.events.empty())

    def test_stop_interrupts_display_wait_and_worker_can_run_again(self):
        app = self.worker()
        config = make_config(DEFAULTS)
        worker = Thread(target=app.search, args=(config, 30), daemon=True)
        worker.start()
        kind, snapshot = app.events.get(timeout=2)
        self.assertEqual(kind, "generation")
        self.assertEqual(snapshot.generation, 0)
        app.cancel.set()
        worker.join(timeout=2)
        self.assertFalse(worker.is_alive())
        self.assertEqual(app.events.get_nowait(), ("cancelled", None))
        app.cancel.clear()
        app.search(config, 0)
        events = []
        while not app.events.empty():
            events.append(app.events.get_nowait())
        self.assertEqual(events[-1][0], "finished")
        self.assertTrue(events[-1][1].success)


if __name__ == "__main__":
    unittest.main()
