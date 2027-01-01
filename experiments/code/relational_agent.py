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


def _sample_negative_tail(head: str, relation: str, candidates: list[str],
                         positive_triples: set[tuple[str, str, str]],
                         rng: random.Random) -> str | None:
    """Choose a type-compatible tail corruption not present among positives."""
    valid = [node for node in candidates
             if (head, relation, node) not in positive_triples]
    return rng.choice(valid) if valid else None


class RelationalAgent:
    """Learn node and relation vectors from encoded (head, relation, tail) triples."""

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
        self.entity_vectors = {
            key: [rng.uniform(-0.1, 0.1) for _ in range(dimension)]
            for key in self.entities
        }
        self.relation_vectors = {
            key: [rng.uniform(-0.1, 0.1) for _ in range(dimension)]
            for key in self.relations
        }

    def score(self, head: str, relation: str, tail: str) -> float:
        """Higher scores indicate more plausible triples under TransE."""
        h, r, t = (self.entity_vectors[head], self.relation_vectors[relation],
                   self.entity_vectors[tail])
        return -sum((h[i] + r[i] - t[i]) ** 2 for i in range(self.dimension))

    def train(self, triples: list[tuple[str, str, str]], epochs: int = 100,
              negatives_per_positive: int = 1, seed: int = 1,
              negative_candidates_by_relation: dict[str, list[str]] | None = None
              ) -> list[float]:
        if not triples:
            raise ValueError("training triples must be non-empty")
        if epochs < 1 or negatives_per_positive < 1:
            raise ValueError("epochs and negatives_per_positive must be positive")
        for head, relation, tail in triples:
            if head not in self.entity_vectors or tail not in self.entity_vectors:
                raise ValueError("triple contains an unknown entity")
            if relation not in self.relation_vectors:
                raise ValueError("triple contains an unknown relation")
        candidate_map = negative_candidates_by_relation or {
            relation: self.entities for relation in self.relations
        }
        for relation, candidates in candidate_map.items():
            if relation not in self.relation_vectors:
                raise ValueError("negative candidate map contains an unknown relation")
            if not candidates or any(node not in self.entity_vectors for node in candidates):
                raise ValueError("negative candidates must be known, non-empty node lists")

        positives = set(triples)
        rng = random.Random(seed)
        losses: list[float] = []
        for _ in range(epochs):
            examples = [(h, rel, t, 1.0) for h, rel, t in triples]
            for head, relation, _ in triples:
                candidates = candidate_map.get(relation, self.entities)
                for _ in range(negatives_per_positive):
                    replacement = _sample_negative_tail(
                        head, relation, candidates, positives, rng
                    )
                    if replacement is not None:
                        examples.append((head, relation, replacement, 0.0))
            rng.shuffle(examples)
            total_loss = 0.0
            for head_key, relation_key, tail_key, target in examples:
                head = self.entity_vectors[head_key]
                relation = self.relation_vectors[relation_key]
                tail = self.entity_vectors[tail_key]
                residual = [head[i] + relation[i] - tail[i]
                            for i in range(self.dimension)]
                prediction = _sigmoid(-sum(value * value for value in residual))
                eps = 1e-12
                total_loss -= target * math.log(prediction + eps)
                total_loss -= (1.0 - target) * math.log(1.0 - prediction + eps)
                error = prediction - target
                for i in range(self.dimension):
                    step = 2.0 * self.learning_rate * error * residual[i]
                    head[i] += step
                    relation[i] += step
                    tail[i] -= step
            losses.append(total_loss / len(examples))
        return losses

    def representations_in_latent_order(self, entity_map: dict[str, str]) -> list[list[float]]:
        """Return entity vectors ordered by latent IDs (latent ID -> observed symbol)."""
        if set(entity_map.values()) != set(self.entity_vectors):
            raise ValueError("entity_map must cover exactly the agent's entity symbols")
        return [self.entity_vectors[entity_map[key]] for key in sorted(entity_map)]


def train_from_graph(nodes: list[str], relations: list[str],
                     triples: list[tuple[str, str, str]], dimension: int = 16,
                     epochs: int = 100, seed: int = 1,
                     negative_candidates_by_relation: dict[str, list[str]] | None = None
                     ) -> RelationalAgent:
    """Train from an explicit graph schema, independent of mapping insertion order.

    Node and relation IDs are sorted before initialization. Use independent
    seeds for independent runs; this function cannot guarantee independence.
    """
    agent = RelationalAgent(sorted(nodes), sorted(relations),
                            dimension=dimension, seed=seed)
    agent.train(triples, epochs=epochs, seed=seed + 1,
                negative_candidates_by_relation=negative_candidates_by_relation)
    return agent


def train_from_agent_config(config: dict[str, Any], dimension: int = 16,
                            epochs: int = 100, seed: int = 1) -> RelationalAgent:
    encoding = config["encoding"]
    nodes = list(encoding["entity_map"].values())
    relations = list(encoding["relation_map"].values())
    triples = [(edge["source"], edge["relation"], edge["target"])
               for edge in encoding["edges"]]
    return train_from_graph(nodes, relations, triples, dimension, epochs, seed)
