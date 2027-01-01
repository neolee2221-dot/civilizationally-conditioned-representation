import unittest

from relational_agent import train_from_agent_config
from synthetic_world import build_factorial_design


class EncodingInvarianceTests(unittest.TestCase):
    def test_bijective_relabeling_preserves_mapped_learned_vectors(self):
        design = build_factorial_design(
            n_entities=12, n_agents=2, world_seed=101, encoding_seed=202
        )
        config_a = design["conditions"]["A"]["agents"][0]
        config_b = design["conditions"]["B"]["agents"][0]

        model_a = train_from_agent_config(
            config_a, dimension=8, epochs=12, seed=9000
        )
        model_b = train_from_agent_config(
            config_b, dimension=8, epochs=12, seed=9000
        )

        mapped_a = model_a.representations_in_latent_order(
            config_a["encoding"]["entity_map"]
        )
        mapped_b = model_b.representations_in_latent_order(
            config_b["encoding"]["entity_map"]
        )
        self.assertEqual(mapped_a, mapped_b)

    def test_shuffled_correspondence_does_not_pass_invariance_check(self):
        design = build_factorial_design(
            n_entities=12, n_agents=2, world_seed=101, encoding_seed=202
        )
        config_a = design["conditions"]["A"]["agents"][0]
        config_b = design["conditions"]["B"]["agents"][0]
        model_b = train_from_agent_config(
            config_b, dimension=8, epochs=12, seed=9000
        )

        correct_map = config_b["encoding"]["entity_map"]
        latent_ids = sorted(correct_map)
        symbols = [correct_map[key] for key in latent_ids]
        shuffled_map = dict(correct_map)
        shuffled_symbols = symbols[1:] + symbols[:1]
        for latent_id, symbol in zip(latent_ids, shuffled_symbols):
            shuffled_map[latent_id] = symbol

        correct = model_b.representations_in_latent_order(correct_map)
        incorrect = model_b.representations_in_latent_order(shuffled_map)
        self.assertNotEqual(correct, incorrect)

    def test_pure_relabeling_changes_observed_symbol_names(self):
        design = build_factorial_design(
            n_entities=12, n_agents=2, world_seed=101, encoding_seed=202
        )
        config_a = design["conditions"]["A"]["agents"][0]
        config_b = design["conditions"]["B"]["agents"][0]
        self.assertNotEqual(
            set(config_a["encoding"]["entity_map"].values()),
            set(config_b["encoding"]["entity_map"].values())
        )


if __name__ == "__main__":
    unittest.main()
