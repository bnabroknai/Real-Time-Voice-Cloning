import unittest
from unittest.mock import patch, MagicMock
from utils.profiler import Profiler
from collections import OrderedDict

class TestProfiler(unittest.TestCase):
    def test_profiler_init(self):
        with patch("utils.profiler.timer", return_value=100.0):
            profiler = Profiler(summarize_every=10, disabled=True)
            self.assertEqual(profiler.last_tick, 100.0)
            self.assertIsInstance(profiler.logs, OrderedDict)
            self.assertEqual(profiler.summarize_every, 10)
            self.assertTrue(profiler.disabled)

    def test_profiler_disabled(self):
        with patch("utils.profiler.timer", return_value=100.0) as mock_timer:
            profiler = Profiler(disabled=True)
            mock_timer.return_value = 110.0
            profiler.tick("test")
            self.assertEqual(len(profiler.logs), 0)
            self.assertEqual(profiler.last_tick, 100.0)

    def test_profiler_tick_logging(self):
        with patch("utils.profiler.timer") as mock_timer:
            mock_timer.return_value = 100.0
            profiler = Profiler(summarize_every=5)

            mock_timer.return_value = 101.0
            profiler.tick("task1")
            self.assertIn("task1", profiler.logs)
            self.assertEqual(profiler.logs["task1"], [1.0])
            self.assertEqual(profiler.last_tick, 101.0)

            mock_timer.return_value = 103.0
            profiler.tick("task1")
            self.assertEqual(profiler.logs["task1"], [1.0, 2.0])
            self.assertEqual(profiler.last_tick, 103.0)

    def test_profiler_summarize_trigger(self):
        profiler = Profiler(summarize_every=2)
        profiler.summarize = MagicMock()
        profiler.purge_logs = MagicMock()

        profiler.tick("task1")
        self.assertFalse(profiler.summarize.called)

        profiler.tick("task1")
        self.assertFalse(profiler.summarize.called)

        profiler.tick("task1")
        profiler.summarize.assert_called_once()
        profiler.purge_logs.assert_called_once()

    def test_profiler_purge_logs(self):
        profiler = Profiler()
        profiler.logs["task1"] = [1.0, 2.0]
        profiler.logs["task2"] = [3.0]

        profiler.purge_logs()
        self.assertEqual(len(profiler.logs["task1"]), 0)
        self.assertEqual(len(profiler.logs["task2"]), 0)

    def test_profiler_summarize_output(self):
        profiler = Profiler(summarize_every=2)
        profiler.logs["task1"] = [0.1, 0.2] # mean 0.15, std 0.05

        with patch("builtins.print") as mock_print:
            profiler.summarize()

            # Check if print was called with expected content
            # We don't need to match the exact string if we trust np.mean and np.std,
            # but we should check the structure.
            calls = [call[0][0] for call in mock_print.call_args_list]

            self.assertTrue(any("Average execution time over 2 steps:" in s for s in calls))
            self.assertTrue(any("task1 (2/2):" in s for s in calls))
            # 0.15s = 150ms, 0.05s = 50ms
            self.assertTrue(any("150ms" in s for s in calls))
            self.assertTrue(any("50ms" in s for s in calls))

if __name__ == "__main__":
    unittest.main()
