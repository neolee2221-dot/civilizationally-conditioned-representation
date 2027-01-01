"""Learner integration for the event-centric CCRH-001 graph schema."""
from __future__ import annotations

from typing import Any

from relational_agent import RelationalAgent, train_from_graph
from reified_encoding import to_training_triples


def train_reified_agent(encoded: dict[str, Any], dimension: int = 16,
                        epochs: int = 100, seed: int = 1
                        ) -> tuple[RelationalAgent, dict[str, int]]:
    """Train TransE on reified role edges with type-constrained negative tails.

    The candidate sets follow the target-node type of each structural role.
    This prevents relation-value nodes from being used as corruptions for
    entity-valued roles (and vice versa). It does not equalize compute or
    parameter exposure against the triple-centric baseline.
    """
    graph = to_training_triples(encoded)
    entity_nodes = [f"entity::{value}" for value in encoded["entities"]]
    relation_nodes = [
        f"relation_value::{value}" for value in encoded["relations"]
    ]
    candidates = {
        "has_source": entity_nodes,
        "has_relation": relation_nodes,
        "has_target": entity_nodes,
    }
    agent = train_from_graph(
        graph["nodes"], graph["relations"], graph["triples"],
        dimension=dimension, epochs=epochs, seed=seed,
        negative_candidates_by_relation=candidates,
    )
    return agent, graph["resource_counts"]
