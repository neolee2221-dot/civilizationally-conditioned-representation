import copy
import unittest

from reified_encoding import decode_reified, encode_reified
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
