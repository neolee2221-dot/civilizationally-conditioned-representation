import unittest

from synthetic_world import build_dataset, generate_world, make_encoding


def decode_edges(encoded, encoding):
    entity_inverse = {v: k for k, v in encoding["entity_map"].items()}
    relation_inverse = {v: k for k, v in encoding["relation_map"].items()}
    return {
        (
            entity_inverse[e["source"]],
            relation_inverse[e["relation"]],
            entity_inverse[e["target"]],
        )
        for e in encoded["edges"]
    }


class SyntheticWorldTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        self.assertEqual(generate_world(12, 77), generate_world(12, 77))

    def test_encoding_preserves_all_relations(self):
        data = build_dataset(12, 77, 88)
        latent = {
            (e["source"], e["relation"], e["target"])
            for e in data["world"]["edges"]
        }
        for name, encoding in data["encodings"].items():
            with self.subTest(encoding=name):
                self.assertEqual(decode_edges(encoding, encoding), latent)

    def test_encodings_are_bijective_and_distinct(self):
        data = build_dataset(12, 77, 88)
        a, b = data["encodings"]["A"], data["encodings"]["B"]
        self.assertEqual(len(set(a["entity_map"].values())), 12)
        self.assertEqual(len(set(a["relation_map"].values())), 4)
        self.assertNotEqual(a["entity_map"], b["entity_map"])

    def test_small_world_rejected(self):
        with self.assertRaises(ValueError):
            generate_world(3, 1)


if __name__ == "__main__":
    unittest.main()
