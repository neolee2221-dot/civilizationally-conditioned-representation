#!/usr/bin/env python3
"""Exploratory paired-agent pilot for the shared-world A/B conditions.

Independent-world C/D comparisons are deliberately excluded: entities in
independently generated graphs have no justified one-to-one semantic match.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from relational_agent import train_from_agent_config
from representation_metrics import linear_cka, rsa_spearman
from synthetic_world import build_factorial_design


def _observed_order(agent: Any) -> list[list[float]]:
    return [agent.entity_vectors[key] for key in sorted(agent.entity_vectors)]


def _latent_order(agent: Any, entity_map: dict[str, str]) -> list[list[float]]:
    return agent.representations_in_latent_order(entity_map)


def run_shared_world_pilot(design: dict[str, Any], dimension: int = 16,
                           epochs: int = 100, training_seed: int = 9000) -> list[dict[str, Any]]:
    results = []
    for condition in ("A", "B"):
        configs = design["conditions"][condition]["agents"]
        trained = []
        for index, config in enumerate(configs):
            model = train_from_agent_config(
                config, dimension=dimension, epochs=epochs,
                seed=training_seed + index
            )
            trained.append((config, model))
        for i in range(len(trained)):
            for j in range(i + 1, len(trained)):
                left_config, left_model = trained[i]
                right_config, right_model = trained[j]
                left_map = left_config["encoding"]["entity_map"]
                right_map = right_config["encoding"]["entity_map"]
                left_raw = _observed_order(left_model)
                right_raw = _observed_order(right_model)
                left_mapped = _latent_order(left_model, left_map)
                right_mapped = _latent_order(right_model, right_map)
                results.append({
                    "condition": condition,
                    "agent_1": left_config["agent_id"],
                    "agent_2": right_config["agent_id"],
                    "raw_linear_cka": linear_cka(left_raw, right_raw),
                    "mapped_linear_cka": linear_cka(left_mapped, right_mapped),
                    "raw_rsa_spearman": rsa_spearman(left_raw, right_raw),
                    "mapped_rsa_spearman": rsa_spearman(left_mapped, right_mapped),
                })
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entities", type=int, default=24)
    parser.add_argument("--agents", type=int, default=5)
    parser.add_argument("--dimension", type=int, default=16)
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--world-seed", type=int, default=101)
    parser.add_argument("--encoding-seed", type=int, default=202)
    parser.add_argument("--training-seed", type=int, default=9000)
    parser.add_argument("--output", type=Path, default=Path("ccrh001_ab_pilot.csv"))
    args = parser.parse_args()
    design = build_factorial_design(args.entities, args.agents,
                                    args.world_seed, args.encoding_seed)
    rows = run_shared_world_pilot(design, args.dimension, args.epochs,
                                  args.training_seed)
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} descriptive pairwise comparisons to {args.output}")
    print("Exploratory pilot only; pairwise rows are dependent and are not inferential samples.")


if __name__ == "__main__":
    main()
