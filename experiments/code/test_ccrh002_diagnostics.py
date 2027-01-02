"""Tests for episode-held-out CCRH-002 diagnostics."""
import unittest

from channel_diagnostics import run_diagnostics


class CCRH002DiagnosticsTests(unittest.TestCase):
    def test_train_and_test_seeds_must_be_disjoint(self):
        with self.assertRaises(ValueError):
            run_diagnostics([1, 2], [2, 3], steps=12, warmup=2, horizons=(1,))

    def test_diagnostics_are_reproducible_and_episode_held_out(self):
        a = run_diagnostics([101, 102], [201], steps=12, warmup=2,
                            horizons=(1, 2), n_entities=4)
        b = run_diagnostics([101, 102], [201], steps=12, warmup=2,
                            horizons=(1, 2), n_entities=4)
        self.assertEqual(a, b)
        self.assertEqual(a["train_seeds"], [101, 102])
        self.assertEqual(a["test_seeds"], [201])
        self.assertEqual(len(a["rows"]), 4)
        self.assertEqual({r["channel"] for r in a["rows"]}, {"S", "P"})

    def test_diagnostic_explicitly_warns_against_equivalence_claim(self):
        result = run_diagnostics([101], [201], steps=10, warmup=1,
                                 horizons=(1,), n_entities=3)
        self.assertIn("do not establish information equivalence",
                      result["interpretation_warning"])


if __name__ == "__main__":
    unittest.main()
