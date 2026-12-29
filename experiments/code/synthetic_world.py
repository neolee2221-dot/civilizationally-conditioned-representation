#!/usr/bin/env python3
"""Deterministic 2x2 factorial synthetic-world generator for CCRH-001."""
from __future__ import annotations
import argparse, json, random
from pathlib import Path
from typing import Any

RELATIONS = ("causes", "near", "part_of", "precedes")

def generate_world(n_entities: int, seed: int) -> dict[str, Any]:
    if n_entities < 4:
        raise ValueError("n_entities must be at least 4")
    rng = random.Random(seed)
    entities = [f"e{i:03d}" for i in range(n_entities)]
    edges, seen = [], set()
    while len(edges) < n_entities * 3:
        source, target = rng.sample(entities, 2)
        relation = rng.choice(RELATIONS)
        triple = (source, relation, target)
        if triple not in seen:
            seen.add(triple)
            edges.append(dict(source=source, relation=relation, target=target))
    return dict(seed=seed, entities=entities, relations=list(RELATIONS), edges=edges)

def make_encoding(world: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = random.Random(seed)
    entity_symbols = [f"node_{i:03d}" for i in range(len(world["entities"]))]
    relation_symbols = [f"rel_{i:02d}" for i in range(len(world["relations"]))]
    rng.shuffle(entity_symbols); rng.shuffle(relation_symbols)
    em = dict(zip(world["entities"], entity_symbols))
    rm = dict(zip(world["relations"], relation_symbols))
    edges = [dict(source=em[e["source"]], relation=rm[e["relation"]], target=em[e["target"]]) for e in world["edges"]]
    return dict(entity_map=em, relation_map=rm, edges=edges)

def build_factorial_design(n_entities: int = 24, n_agents: int = 2, world_seed: int = 101, encoding_seed: int = 202) -> dict[str, Any]:
    if n_agents < 2:
        raise ValueError("n_agents must be at least 2")
    conditions = {}
    for label, (shared_world, shared_encoding) in {
        "A": (True, True), "B": (True, False),
        "C": (False, True), "D": (False, False)
    }.items():
        agents = []
        common_world = generate_world(n_entities, world_seed) if shared_world else None
        for i in range(n_agents):
            world = common_world if shared_world else generate_world(n_entities, world_seed + 1000 + i)
            map_seed = encoding_seed if shared_encoding else encoding_seed + 1000 + i
            agents.append(dict(agent_id=f"{label}-{i+1}", world=world, encoding=make_encoding(world, map_seed)))
        conditions[label] = dict(shared_world=shared_world, shared_encoding=shared_encoding, agents=agents)
    return dict(schema_version="0.2.0", design="2x2 factorial", n_entities=n_entities, n_agents_per_condition=n_agents, conditions=conditions)

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entities", type=int, default=24)
    parser.add_argument("--agents", type=int, default=2)
    parser.add_argument("--world-seed", type=int, default=101)
    parser.add_argument("--encoding-seed", type=int, default=202)
    parser.add_argument("--output", type=Path, default=Path("ccrh001_design.json"))
    args = parser.parse_args()
    data = build_factorial_design(args.entities, args.agents, args.world_seed, args.encoding_seed)
    args.output.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}: 4 conditions, {args.agents} agents per condition")

if __name__ == "__main__":
    main()
