import random
import unittest

from relational_agent import (
    RelationalAgent, _sample_negative_tail, train_from_agent_config, train_from_graph
)
from synthetic_world import build_factorial_design


class RelationalAgentTests(unittest.TestCase):
    def test_training_returns_finite_loss_history(self):
        entities = ["a", "b", "c", "d"]
        relations = ["r1", "r2"]
        triples = [("a", "r1", "b"), ("b", "r2", "c"),
                   ("c", "r1", "d"), ("d", "r2", "a")]
        agent = RelationalAgent(entities, relations, dimension=8, seed=10)
        losses = agent.train(triples, epochs=5, seed=11)
        self.assertEqual(len(losses), 5)
        self.assertTrue(all(loss >= 0 for loss in losses))
        self.assertTrue(all(value == value for loss in losses for value in [loss]))

    def test_training_is_reproducible(self):
        entities = ["a", "b", "c", "d"]
        relations = ["r1", "r2"]
        triples = [("a", "r1", "b"), ("b", "r2", "c"),
                   ("c", "r1", "d"), ("d", "r2", "a")]
        first = RelationalAgent(entities, relations, dimension=8, seed=10)
        second = RelationalAgent(entities, relations, dimension=8, seed=10)
        first.train(triples, epochs=4, seed=11)
        second.train(triples, epochs=4, seed=11)
        self.assertEqual(first.entity_vectors, second.entity_vectors)

    def test_graph_initialization_is_independent_of_input_order(self):
        triples = [("z", "r", "x"), ("x", "r", "y")]
        first = train_from_graph(["z", "x", "y"], ["r"], triples,
                                 dimension=4, epochs=2, seed=17)
        second = train_from_graph(["y", "z", "x"], ["r"], triples,
                                  dimension=4, epochs=2, seed=17)
        self.assertEqual(first.entity_vectors, second.entity_vectors)

    def test_agent_trains_from_factorial_manifest(self):
        design = build_factorial_design(8, 2, 77, 88)
        config = design["conditions"]["A"]["agents"][0]
        agent = train_from_agent_config(config, dimension=8, epochs=3, seed=9)
        self.assertEqual(len(agent.entity_vectors), 8)
        self.assertEqual(len(agent.relation_vectors), 4)

    def test_negative_sampler_never_returns_known_positive(self):
        entities = ["a", "b", "c"]
        positives = {("a", "r", "b"), ("a", "r", "c")}
        sampled = _sample_negative_tail("a", "r", entities, positives, random.Random(3))
        self.assertEqual(sampled, "a")
        self.assertNotIn(("a", "r", sampled), positives)

    def test_negative_sampler_returns_none_when_no_corruption_exists(self):
        entities = ["a", "b"]
        positives = {("a", "r", "a"), ("a", "r", "b")}
        self.assertIsNone(
            _sample_negative_tail("a", "r", entities, positives, random.Random(3))
        )

    def test_invalid_parameters_rejected(self):
        with self.assertRaises(ValueError):
            RelationalAgent(["a"], ["r"], dimension=1)
        agent = RelationalAgent(["a", "b"], ["r"])
        with self.assertRaises(ValueError):
            agent.train([], epochs=2)


if __name__ == "__main__":
    unittest.main()
