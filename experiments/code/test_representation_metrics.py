import unittest

from representation_metrics import linear_cka, rsa_spearman


class RepresentationMetricTests(unittest.TestCase):
    def test_linear_cka_identical_representations_is_one(self):
        x = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [-1.0, 0.5]]
        self.assertAlmostEqual(linear_cka(x, x), 1.0, places=10)

    def test_linear_cka_invariant_to_orthogonal_rotation(self):
        x = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [-1.0, 0.5]]
        rotated = [[-row[1], row[0]] for row in x]
        self.assertAlmostEqual(linear_cka(x, rotated), 1.0, places=10)

    def test_rsa_identical_geometry_is_one(self):
        x = [[0.0, 0.0], [1.0, 0.0], [0.0, 2.0], [2.0, 2.0]]
        self.assertAlmostEqual(rsa_spearman(x, x), 1.0, places=10)

    def test_metrics_reject_mismatched_observation_counts(self):
        with self.assertRaises(ValueError):
            linear_cka([[0.0], [1.0]], [[0.0], [1.0], [2.0]])

    def test_metrics_reject_constant_representations(self):
        with self.assertRaises(ValueError):
            linear_cka([[1.0, 1.0], [1.0, 1.0], [1.0, 1.0]],
                       [[0.0], [1.0], [2.0]])


if __name__ == "__main__":
    unittest.main()
