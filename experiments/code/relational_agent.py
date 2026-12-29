#!/usr/bin/env python3
"""Small deterministic TransE-style relational agent for CCRH-001.

Exploratory baseline only; not a validated model of human cognition or
civilizational knowledge. Uses only the Python standard library.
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


def _sample_negative_tail(
    head: str, relation: str, entities: list[str],
    positive_triples: set[tuple[str, str, str]], rng: random.Random
) -> str | None:
    """Choose a tail corruption that is not a known positive triple."""
    candidates = [
        candidate for candidate in entities
        if (head, relation, candidate) not in positive_triples
    ]
    return rng.choice(candidates) if candidates else None


class RelationalAgent:
    """Learn entity and relation vectors from encoded (head, relation, tail) triples."""

    def __init__(self, entities: list[str], relations: list[str], dimension: int = 16,
                 learning_rate: float = 0.03, seed: int = 0) -> None:
        if dimension < 2:
            raise ValueError("dimension must be at least 2")
        if not entities or not relations:
            raise ValueError("entities and relations must be non-empty")
        if len(set(entities)) != len(entities) or len(set(relations)) != len(relations):
            raise ValueError("entity and relation identifiers must be unique")
        if learning_rate <= 0:
            raise ValueError("learning_rate must be positive")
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
        """Higher scores indicate more plausible triples under TransE."""
        h, r, t = (self.entity_vectors[head], self.relation_vectors[relation],
                  self.entity_vectors[tail])
        return -sum((h[i] + r[i] - t[i]) ** 2 for i in range(self.dimension))

    def train(self, triples: list[tuple[str, str, str]], epochs: int = 100,
              negatives_per_positive: int = 1, seed: int = 1) -> list[float]:
        if not triples:
            raise ValueError("training triples must be non-empty")
        if epochs < 1 or negatives_per_positive < 1:
            raise ValueError("epochs and negatives_per_positive must be positive")
        for h, relation, t in triples:
            if h not in self.entity_vectors or t not in self.entity_vectors:
                raise ValueError("triple contains an unknown entity")
            if relation not in self.relation_vectors:
                raise ValueError("triple contains an unknown relation")

        positive_triples = set(triples)
        rng = random.Random(seed)
        losses: list[float] = []
        for _ in range(epochs):
            examples = [(h, rel, t, 1.0) for h, rel, t in triples]
            for h, rel, _ in triples:
                for _ in range(negatives_per_positive):
                    replacement = _sample_negative_tail(
                        h, rel, self.entities, positive_triples, rng
                    )
                    if replacement is not None:
                        examples.append((h, rel, replacement, 0.0))
            rng.shuffle(examples)
            total_loss = 0.0
            for h_key, rel_key, t_key, target in examples:
                h = self.entity_vectors[h_key]
                rel = self.relation_vectors[rel_key]
                t = self.entity_vectors[t_key]
                residual = [h[i] + rel[i] - t[i] for i in range(self.dimension)]
                score = -sum(value * value for value in residual)
                prediction = _sigmoid(score)
                eps = 1e-12
                total_loss -= target * math.log(prediction + eps)
                total_loss -= (1.0 - target) * math.log(1.0 - prediction + eps)
                error = prediction - target
                rate = self.learning_rate
                # Exact gradient descent for BCE(sigmoid(-||h + r - t||^2)).
                for i in range(self.dimension):
                    step = 2.0 * rate * error * residual[i]
                    h[i] += step
                    rel[i] += step
                    t[i] -= step
            losses.append(total_loss / len(examples))
        return losses

    def representations_in_latent_order(self, entity_map: dict[str, str]) -> list[list[float]]:
        """Return entity vectors ordered by latent IDs (latent ID -> observed symbol)."""
        if set(entity_map.values()) != set(self.entity_vectors):
            raise ValueError("entity_map must cover exactly the agent's entity symbols")
        return [self.entity_vectors[entity_map[latent]] for latent in sorted(entity_map)]


def train_from_agent_config(config: dict[str, Any], dimension: int = 16,
                            epochs: int = 100, seed: int = 1) -> RelationalAgent:
    encoding = config["encoding"]
    encoded_entities = list(encoding["entity_map"].values())
    encoded_relations = list(encoding["relation_map"].values())
    triples = [(edge["source"], edge["relation"], edge["target"])
               for edge in encoding["edges"]]
    agent = RelationalAgent(encoded_entities, encoded_relations,
                            dimension=dimension, seed=seed)
    agent.train(triples, epochs=epochs, seed=seed + 1)
    return agent
