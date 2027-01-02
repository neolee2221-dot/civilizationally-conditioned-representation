"""Unit tests for the CCRH-002 Stage 0 environment and channels."""
import math
import unittest

from common_targets import common_target_at, generate_common_targets
from latent_environment import generate_environment
from observation_channels import (
    generate_perceptual_channel,
    generate_structured_channel,
)


class CCRH002EnvironmentTests(unittest.TestCase):
    def test_environment_is_deterministic(self):
        a = generate_environment(17, n_entities=5, steps=12)
        b = generate_environment(17, n_entities=5, steps=12)
        self.assertEqual(a, b)

    def test_different_seeds_change_environment(self):
        a = generate_environment(17, n_entities=5, steps=4)
        b = generate_environment(18, n_entities=5, steps=4)
        self.assertNotEqual(a["positions"][0], b["positions"][0])

    def test_state_validity_and_history_length(self):
        env = generate_environment(3, n_entities=6, steps=20)
        self.assertEqual(len(env["positions"]), 21)
        self.assertEqual(len(env["velocities"]), 21)
        for state in env["positions"]:
            for x, y in state:
                self.assertTrue(0.0 <= x < 1.0)
                self.assertTrue(0.0 <= y < 1.0)
                self.assertTrue(math.isfinite(x + y))
        self.assertTrue(all(m > 0 for m in env["masses"]))

    def test_interaction_matrix_is_symmetric_with_zero_diagonal(self):
        env = generate_environment(4, n_entities=8, steps=2)
        w = env["weights"]
        for i in range(8):
            self.assertEqual(w[i][i], 0.0)
            for j in range(8):
                self.assertEqual(w[i][j], w[j][i])
                self.assertTrue(-1.0 <= w[i][j] <= 1.0)

    def test_ring_backbone_is_connected(self):
        env = generate_environment(5, n_entities=8, steps=1)
        w = env["weights"]
        for i in range(8):
            self.assertNotEqual(w[i][(i + 1) % 8], 0.0)

    def test_common_target_shape_and_determinism(self):
        env = generate_environment(6, n_entities=4, steps=3)
        targets = generate_common_targets(env)
        self.assertEqual(len(targets), 4)
        self.assertTrue(all(len(row) == 108 for row in targets))
        self.assertEqual(targets, generate_common_targets(env))

    def test_perceptual_channel_matches_common_target(self):
        env = generate_environment(7, n_entities=4, steps=2)
        p = generate_perceptual_channel(env)
        y = generate_common_targets(env)
        for obs, target in zip(p, y):
            combined = obs["density"] + obs["velocity_x_moment"] + obs["velocity_y_moment"]
            self.assertEqual(combined, target)

    def test_structured_channel_is_deterministic_for_id_seed(self):
        env = generate_environment(8, n_entities=5, steps=2)
        self.assertEqual(generate_structured_channel(env, 91),
                         generate_structured_channel(env, 91))

    def test_ids_are_episode_local_permutations(self):
        env = generate_environment(9, n_entities=7, steps=2)
        a = generate_structured_channel(env, 11)
        b = generate_structured_channel(env, 12)
        ids_a = {x["id"] for x in a[0]["entities"]}
        ids_b = {x["id"] for x in b[0]["entities"]}
        self.assertEqual(ids_a, ids_b)
        self.assertNotEqual(
            [x["id"] for x in a[0]["entities"]],
            [x["id"] for x in b[0]["entities"]])

    def test_structured_records_have_quantized_values_and_valid_edges(self):
        env = generate_environment(10, n_entities=5, steps=2)
        rows = generate_structured_channel(env, 22)
        for frame in rows:
            self.assertEqual(len(frame["entities"]), 5)
            ids = {x["id"] for x in frame["entities"]}
            for entity in frame["entities"]:
                self.assertTrue(all(0 <= q <= 255 for q in entity["position_q8"]))
                self.assertTrue(all(0 <= q <= 255 for q in entity["velocity_q8"]))
            for edge in frame["interactions"]:
                self.assertIn(edge["source"], ids)
                self.assertIn(edge["target"], ids)
                self.assertIn(edge["class"], {"positive", "negative", "weak"})

    def test_validation_rejects_invalid_parameters(self):
        with self.assertRaises(ValueError):
            generate_environment(1, n_entities=2)
        with self.assertRaises(ValueError):
            generate_environment(1, steps=0)

    def test_common_target_rejects_mismatched_state(self):
        with self.assertRaises(ValueError):
            common_target_at([[0.1, 0.2]], [])

if __name__ == "__main__":
    unittest.main()
