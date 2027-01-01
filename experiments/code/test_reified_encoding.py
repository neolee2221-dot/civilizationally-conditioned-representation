import copy
import unittest

from reified_encoding import decode_reified, encode_reified, to_training_triples
from reified_learner import train_reified_agent
from synthetic_world import generate_world


class ReifiedEncodingTests(unittest.TestCase):
    def test_round_trip_preserves_world(self):
        world = generate_world(12, 101)
        decoded = decode_reified(encode_reified(world))
        self.assertEqual(decoded["entities"], world["entities"])
        self.assertEqual(decoded["relations"], world["relations"])
        self.assertEqual(decoded["edges"], world["edges"])

    def test_event_order_permutation_preserves_facts(self):
        encoded = encode_reified(generate_world(12, 101))
        encoded["events"].reverse()
        decoded = decode_reified(encoded)
        original = generate_world(12, 101)
        self.assertCountEqual(
            [tuple(x.values()) for x in decoded["edges"]],
            [tuple(x.values()) for x in original["edges"]]
        )

    def test_event_identifier_renaming_preserves_world(self):
        encoded = encode_reified(generate_world(12, 101))
        mapping = {
            event: f"opaque_{index:06d}"
            for index, event in enumerate(reversed(encoded["events"]))
        }
        renamed = copy.deepcopy(encoded)
        renamed["events"] = [mapping[event] for event in encoded["events"]]
        for row in renamed["assignments"]:
            row["event"] = mapping[row["event"]]
        self.assertEqual(decode_reified(renamed), decode_reified(encoded))

    def test_training_adapter_uses_disjoint_namespaces_and_reports_resources(self):
        world = generate_world(12, 101)
        encoded = encode_reified(world)
        graph = to_training_triples(encoded)
        self.assertEqual(len(graph["triples"]), 3 * len(world["edges"]))
        self.assertEqual(graph["resource_counts"]["latent_facts"], len(world["edges"]))
        self.assertEqual(graph["resource_counts"]["edges"], len(graph["triples"]))
        self.assertEqual(len(graph["nodes"]), len(set(graph["nodes"])))
        self.assertTrue(all(
            node.startswith(("entity::", "relation_value::", "event::"))
            for node in graph["nodes"]
        ))
        self.assertEqual(
            set(graph["relations"]), {"has_source", "has_relation", "has_target"}
        )

    def test_reified_graph_trains_with_type_constrained_roles(self):
        encoded = encode_reified(generate_world(8, 19))
        agent, counts = train_reified_agent(encoded, dimension=4, epochs=3, seed=23)
        self.assertEqual(len(agent.entity_vectors), counts["nodes"])
        self.assertEqual(
            set(agent.relation_vectors), {"has_source", "has_relation", "has_target"}
        )
        self.assertEqual(counts["edges"], 3 * counts["latent_facts"])

    def test_missing_role_is_rejected(self):
        encoded = encode_reified(generate_world(12, 101))
        encoded["assignments"].pop()
        with self.assertRaises(ValueError):
            decode_reified(encoded)

    def test_duplicate_role_is_rejected(self):
        encoded = encode_reified(generate_world(12, 101))
        encoded["assignments"].append(copy.deepcopy(encoded["assignments"][0]))
        with self.assertRaises(ValueError):
            decode_reified(encoded)

    def test_unknown_event_is_rejected(self):
        encoded = encode_reified(generate_world(12, 101))
        encoded["assignments"][0]["event"] = "missing_event"
        with self.assertRaises(ValueError):
            decode_reified(encoded)

    def test_unknown_fact_value_is_rejected(self):
        encoded = encode_reified(generate_world(12, 101))
        encoded["assignments"][0]["value"] = "not_a_known_entity"
        with self.assertRaises(ValueError):
            decode_reified(encoded)


if __name__ == "__main__":
    unittest.main()
