"""Information-preserving reification codec for CCRH-001.

This codec transforms typed triples into fact/event nodes with explicit roles.
It does not itself implement or validate a learning model.
"""
from __future__ import annotations

from typing import Any

ROLES = ("source", "relation", "target")


def encode_reified(world: dict[str, Any]) -> dict[str, Any]:
    entities = set(world["entities"])
    relations = set(world["relations"])
    facts = world["edges"]
    events = []
    assignments = []
    for index, fact in enumerate(facts):
        head, relation, tail = fact["source"], fact["relation"], fact["target"]
        if head not in entities or tail not in entities or relation not in relations:
            raise ValueError("fact contains an unknown entity or relation")
        event_id = f"fact_{index:06d}"
        events.append(event_id)
        assignments.extend((
            {"event": event_id, "role": "source", "value": head},
            {"event": event_id, "role": "relation", "value": relation},
            {"event": event_id, "role": "target", "value": tail},
        ))
    return {
        "entities": list(world["entities"]),
        "relations": list(world["relations"]),
        "events": events,
        "assignments": assignments,
    }


def decode_reified(encoded: dict[str, Any]) -> dict[str, Any]:
    entities = set(encoded["entities"])
    relations = set(encoded["relations"])
    events = encoded["events"]
    if len(events) != len(set(events)):
        raise ValueError("event identifiers must be unique")
    grouped: dict[str, dict[str, str]] = {event: {} for event in events}
    for row in encoded["assignments"]:
        event, role, value = row["event"], row["role"], row["value"]
        if event not in grouped:
            raise ValueError("assignment references an unknown event")
        if role not in ROLES:
            raise ValueError("unknown fact role")
        if role in grouped[event]:
            raise ValueError("duplicate role assignment")
        grouped[event][role] = value
    facts = []
    for event in events:
        roles = grouped[event]
        if set(roles) != set(ROLES):
            raise ValueError("each event must have exactly source, relation, target")
        if roles["source"] not in entities or roles["target"] not in entities:
            raise ValueError("fact references an unknown entity")
        if roles["relation"] not in relations:
            raise ValueError("fact references an unknown relation")
        facts.append({
            "source": roles["source"],
            "relation": roles["relation"],
            "target": roles["target"],
        })
    return {
        "entities": list(encoded["entities"]),
        "relations": list(encoded["relations"]),
        "edges": facts,
    }

def to_training_triples(encoded: dict[str, Any]) -> dict[str, Any]:
    """Convert reified facts to a homogeneous role-edge graph.

    Entity, relation-value, and event nodes use disjoint namespaces. The
    returned relation vocabulary contains only structural roles. This is a
    graph representation adapter, not a claim of resource equivalence with
    the original triple-centric encoding.
    """
    # Validate the event-role structure before producing training data.
    decoded = decode_reified(encoded)
    nodes = (
        [f"entity::{value}" for value in encoded["entities"]]
        + [f"relation_value::{value}" for value in encoded["relations"]]
        + [f"event::{value}" for value in encoded["events"]]
    )
    triples = []
    for row in encoded["assignments"]:
        event_node = f"event::{row['event']}"
        value_node = (
            f"relation_value::{row['value']}"
            if row["role"] == "relation"
            else f"entity::{row['value']}"
        )
        if row["role"] == "source":
            triples.append((event_node, "has_source", value_node))
        elif row["role"] == "relation":
            triples.append((event_node, "has_relation", value_node))
        elif row["role"] == "target":
            triples.append((event_node, "has_target", value_node))
    return {
        "nodes": nodes,
        "relations": ["has_source", "has_relation", "has_target"],
        "triples": triples,
        "resource_counts": {
            "latent_facts": len(decoded["edges"]),
            "nodes": len(nodes),
            "edges": len(triples),
            "unique_symbols": len(set(nodes)) + len(ROLES),
        },
    }
