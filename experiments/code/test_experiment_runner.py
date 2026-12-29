import unittest

from synthetic_world import build_factorial_design
from experiment_runner import run_shared_world_pilot


class ExperimentRunnerTests(unittest.TestCase):
    def test_shared_world_pilot_reports_raw_and_mapped_metrics(self):
        design = build_factorial_design(
            n_entities=8, n_agents=2, world_seed=31, encoding_seed=41
        )
        rows = run_shared_world_pilot(
            design, dimension=4, epochs=3, training_seed=51
        )
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertIn(row["condition"], ("A", "B"))
            for key in ("raw_linear_cka", "mapped_linear_cka",
                        "raw_rsa_spearman", "mapped_rsa_spearman"):
                self.assertTrue(-1.000001 <= row[key] <= 1.000001)


if __name__ == "__main__":
    unittest.main()
