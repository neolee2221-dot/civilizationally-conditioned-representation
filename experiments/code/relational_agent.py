#!/usr/bin/env python3
"""Small deterministic TransE-style relational agent for CCRH-001.

This is an exploratory baseline, not a validated model of human cognition or
civilizational knowledge. It uses only the Python standard library.
"""
from __future__ import annotations

import math
import random
from typing import Any


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


class RelationalAgent:
    """Learn entity and relation vectors from encoded (head, relation, tail) triples."""

    def __init__(self, entities: list[str], relations: list[str], dimension: int = 16,
                 learning_rate: float = 0.03, seed: int = 0) -> None:
        if dimension < 2:
            raise ValueError("dimension must be at least 2")
        if not entities or not relations:
            raise ValueError("entities and relations must be non-empty")
        self.entities = list(entities)
        self.relations = list(relations)
        self.dimension = dimension
        self.learning_rate = learning_rate
        rng = random.Random(seed)
        scale = 0.1
        self.entity_vectors = {
            key: [rng.uniform(-scale, scale) for _ in range(dimension)]
            for key in self.entities
        }
        self.relation_vectors = {
            key: [rng.uniform(-scale, scale) for _ in range(dimension)]
            for key in self.relations
        }

    def score(self, head: str, relation: str, tail: str) -> float:
        h, r, t = (self.entity_vectors[head], self.relation_vectors[relation],
                  self.entity_vectors[tail])
        return -sum((h[i] + r[i] - t[i]) ** 2 for i in range(self.dimension))

    def train(self, triples: list[tuple[str, str, str]], epochs: int = 100,
              negatives_per_positive: int = 1, seed: int = 1) -> list[float]:
        if not triples:
            raise ValueError("training triples must be non-empty")
        if epochs < 1 or negatives_per_positive < 1:
            raise ValueError("epochs and negatives_per_positive must be positive")
        rng = random.Random(seed)
        losses: list[float] = []
        for _ in range(epochs):
            examples = [(h, r, t, 1.0) for h, r, t in triples]
            for h, r, t in triples:
                for _ in range(negatives_per_positive):
                    replacement = rng.choice(self.entities)
                    while replacement == t and len(self.entities) > 1:
                        replacement = rng.choice(self.entities)
                    examples.append((h, r, replacement, 0.0))
            rng.shuffle(examples)
            total_loss = 0.0
            for h_key, r_key, t_key, target in examples:
                h = self.entity_vectors[h_key]
                r = self.relation_vectors[r_key]
                t = self.entity_vectors[t_key]
                prediction = _sigmoid(sum(h[i] * r[i] * t[i]
                                          for i in range(self.dimension)))
                eps = 1e-12
                total_loss -= target * math.log(prediction + eps)
                total_loss -= (1.0 - target) * math.log(1.0 - prediction + eps)
                error = prediction - target
                old_h, old_r, old_t = h[:], r[:], t[:]
                rate = self.learning_rate
                for i in range(self.dimension):
                    h[i] -= rate * error * old_r[i] * old_t[i]
                    r[i] -= rate * error * old_h[i] * old_t[i]
                    t[i] -= rate * error * old_h[i] * old_r[i]
            losses.append(total_loss / len(examples))
        return losses

    def representations_in_latent_order(self, entity_map: dict[str, str]) -> list[list[float]]:
        """Return vectors ordered by latent IDs (map: latent ID -> observed symbol)."""
        return [self.entity_vectors[entity_map[latent]]
                for latent in sorted(entity_map)]


def train_from_agent_config(config: dict[str, Any], dimension: int = 16,
                            epochs: int = 100, seed: int = 1) -> RelationalAgent:
    world = config["world"]
    encoding = config["encoding"]
    encoded_entities = list(encoding["entity_map"].values())
    encoded_relations = list(encoding["relation_map"].values())
    triples = [(edge["source"], edge["relation"], edge["target"])
               for edge in encoding["edges"]]
    agent = RelationalAgent(encoded_entities, encoded_relations,
                            dimension=dimension, seed=seed)
    agent.train(triples, epochs=epochs, seed=seed + 1)
    return agent
