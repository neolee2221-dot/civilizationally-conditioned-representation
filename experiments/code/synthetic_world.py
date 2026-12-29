#!/usr/bin/env python3
"""Deterministic synthetic relational-world generator for CCRH-001.

This module creates a latent directed, typed relational graph and two
information-preserving symbolic encodings. It is infrastructure only:
it does not train agents or produce evidence for CCRH.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any

RELATIONS = ("causes", "near", "part_of", "precedes")


def generate_world(n_entities: int, seed: int) -> dict[str, Any]:
    if n_entities < 4:
        raise ValueError("n_entities must be at least 4")
    rng = random.Random(seed)
    entities = [f"e{i:03d}" for i in range(n_entities)]
    edges: list[dict[str, str]] = []
    seen: set[tuple[str, str, str]] = set()

    # A deterministic-size sample with typed directed edges.
    target_edges = n_entities * 3
    while len(edges) < target_edges:
        source, target = rng.sample(entities, 2)
        relation = rng.choice(RELATIONS)
        triple = (source, relation, target)
        if triple in seen:
            continue
        seen.add(triple)
        edges.append({
            "source": source,
            "relation": relation,
            "target": target,
        })

    return {
        "seed": seed,
        "entities": entities,
        "relations": list(RELATIONS),
        "edges": edges,
    }


def make_encoding(world: dict[str, Any], seed: int) -> dict[str, Any]:
    """Return a bijective symbol map and encoded edge list."""
    rng = random.Random(seed)
    entity_symbols = [f"node_{i:03d}" for i in range(len(world["entities"]))]
    relation_symbols = [f"rel_{i:02d}" for i in range(len(world["relations"]))]
    rng.shuffle(entity_symbols)
    rng.shuffle(relation_symbols)

    entity_map = dict(zip(world["entities"], entity_symbols))
    relation_map = dict(zip(world["relations"], relation_symbols))
    encoded_edges = [
        {
            "source": entity_map[e["source"]],
            "relation": relation_map[e["relation"]],
            "target": entity_map[e["target"]],
        }
        for e in world["edges"]
    ]
    return {
        "entity_map": entity_map,
        "relation_map": relation_map,
        "edges": encoded_edges,
    }


def build_dataset(n_entities: int, world_seed: int, encoding_seed: int) -> dict[str, Any]:
    world = generate_world(n_entities, world_seed)
    encoding_a = make_encoding(world, encoding_seed)
    encoding_b = make_encoding(world, encoding_seed + 1)
    return {
        "schema_version": "0.1.0",
        "world": world,
        "encodings": {
            "A": encoding_a,
            "B": encoding_b,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entities", type=int, default=24)
    parser.add_argument("--world-seed", type=int, default=101)
    parser.add_argument("--encoding-seed", type=int, default=202)
    parser.add_argument("--output", type=Path, default=Path("ccrh001_sample.json"))
    args = parser.parse_args()

    dataset = build_dataset(args.entities, args.world_seed, args.encoding_seed)
    args.output.write_text(
        json.dumps(dataset, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {args.output} ({len(dataset['world']['edges'])} edges)")


if __name__ == "__main__":
    main()
