import unittest

from relational_agent import RelationalAgent
from synthetic_world import build_factorial_design


class EncodingInvarianceTests(unittest.TestCase):
    def test_relabeling_does_not_leak_latent_identity_into_initialization(self):
        design = build_factorial_design(
            n_entities=12, n_agents=2, world_seed=101, encoding_seed=202
        )
        config_a = design["conditions"]["A"]["agents"][0]
        config_b = design["conditions"]["B"]["agents"][0]
        map_a = config_a["encoding"]["entity_map"]
        map_b = config_b["encoding"]["entity_map"]

        model_a = RelationalAgent(
            sorted(map_a.values()), sorted(config_a["encoding"]["relation_map"].values()),
            dimension=8, seed=9000
        )
        model_b = RelationalAgent(
            sorted(map_b.values()), sorted(config_b["encoding"]["relation_map"].values()),
            dimension=8, seed=9000
        )
        mapped_a = [model_a.entity_vectors[map_a[key]] for key in sorted(map_a)]
        mapped_b = [model_b.entity_vectors[map_b[key]] for key in sorted(map_b)]
        self.assertNotEqual(mapped_a, mapped_b)

    def test_shuffled_correspondence_changes_observation_order(self):
        design = build_factorial_design(
            n_entities=12, n_agents=2, world_seed=101, encoding_seed=202
        )
        config = design["conditions"]["B"]["agents"][0]
        mapping = config["encoding"]["entity_map"]
        model = RelationalAgent(
            sorted(mapping.values()), sorted(config["encoding"]["relation_map"].values()),
            dimension=8, seed=9000
        )
        latent_ids = sorted(mapping)
        symbols = [mapping[key] for key in latent_ids]
        shuffled = dict(mapping)
        for key, symbol in zip(latent_ids, symbols[1:] + symbols[:1]):
            shuffled[key] = symbol
        correct = [model.entity_vectors[mapping[key]] for key in latent_ids]
        incorrect = [model.entity_vectors[shuffled[key]] for key in latent_ids]
        self.assertNotEqual(correct, incorrect)

    def test_pure_relabeling_changes_observed_symbol_names(self):
        design = build_factorial_design(
            n_entities=12, n_agents=2, world_seed=101, encoding_seed=202
        )
        config_a = design["conditions"]["A"]["agents"][0]
        config_b = design["conditions"]["B"]["agents"][0]
        self.assertNotEqual(
            config_a["encoding"]["entity_map"],
            config_b["encoding"]["entity_map"]
        )


if __name__ == "__main__":
    unittest.main()
