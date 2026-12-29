import unittest
from synthetic_world import build_factorial_design, generate_world, make_encoding

def decode_edges(encoded):
    ei = {v: k for k, v in encoded["entity_map"].items()}
    ri = {v: k for k, v in encoded["relation_map"].items()}
    return {(ei[e["source"]], ri[e["relation"]], ei[e["target"]]) for e in encoded["edges"]}

class SyntheticWorldTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        self.assertEqual(generate_world(12, 77), generate_world(12, 77))
    def test_encoding_preserves_all_relations(self):
        world = generate_world(12, 77); encoded = make_encoding(world, 88)
        latent = {(e["source"], e["relation"], e["target"]) for e in world["edges"]}
        self.assertEqual(decode_edges(encoded), latent)
    def test_encoding_is_bijective(self):
        encoded = make_encoding(generate_world(12, 77), 88)
        self.assertEqual(len(set(encoded["entity_map"].values())), 12)
        self.assertEqual(len(set(encoded["relation_map"].values())), 4)
    def test_factorial_conditions_exist(self):
        data = build_factorial_design(12, 3, 77, 88)
        self.assertEqual(set(data["conditions"]), {"A", "B", "C", "D"})
        for c in data["conditions"].values(): self.assertEqual(len(c["agents"]), 3)
    def test_A_B_share_world(self):
        data = build_factorial_design(12, 2, 77, 88)
        for label in ("A", "B"):
            x, y = data["conditions"][label]["agents"]
            self.assertEqual(x["world"], y["world"])
    def test_C_D_have_independent_worlds(self):
        data = build_factorial_design(12, 2, 77, 88)
        for label in ("C", "D"):
            x, y = data["conditions"][label]["agents"]
            self.assertNotEqual(x["world"], y["world"])
    def test_A_C_share_encoding(self):
        data = build_factorial_design(12, 2, 77, 88)
        for label in ("A", "C"):
            x, y = data["conditions"][label]["agents"]
            self.assertEqual(x["encoding"]["entity_map"], y["encoding"]["entity_map"])
            self.assertEqual(x["encoding"]["relation_map"], y["encoding"]["relation_map"])
    def test_B_D_use_different_encodings(self):
        data = build_factorial_design(12, 2, 77, 88)
        for label in ("B", "D"):
            x, y = data["conditions"][label]["agents"]
            self.assertNotEqual(x["encoding"]["entity_map"], y["encoding"]["entity_map"])
    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValueError): generate_world(3, 1)
        with self.assertRaises(ValueError): build_factorial_design(12, 1, 77, 88)

if __name__ == "__main__": unittest.main()
