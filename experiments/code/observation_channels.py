"""Structured (S) and continuous-field (P) observation channels."""
from __future__ import annotations

import random
from typing import Any

from common_targets import common_target_at

VELOCITY_CLIP = 2.0
WEAK_WEIGHT_THRESHOLD = 0.15


def _quantize_unit(value: float) -> int:
    return max(0, min(255, int(round(value * 255.0))))


def _quantize_velocity(value: float, clip: float = VELOCITY_CLIP) -> int:
    clipped = max(-clip, min(clip, value))
    return max(0, min(255, int(round((clipped + clip) * 255.0 / (2.0 * clip)))))


def _interaction_class(weight: float) -> str:
    if weight > WEAK_WEIGHT_THRESHOLD:
        return "positive"
    if weight < -WEAK_WEIGHT_THRESHOLD:
        return "negative"
    return "weak"


def generate_structured_channel(environment: dict[str, Any],
                                id_seed: int) -> list[dict[str, Any]]:
    """Emit entity-indexed quantized records with episode-local random IDs."""
    n = environment["config"]["n_entities"]
    rng = random.Random(id_seed)
    labels = [f"unit_{i:02d}" for i in range(n)]
    rng.shuffle(labels)
    weights = environment["weights"]
    edge_records = [
        {"source": labels[i], "target": labels[j],
         "class": _interaction_class(weights[i][j])}
        for i in range(n) for j in range(i + 1, n)
        if weights[i][j] != 0.0
    ]

    observations = []
    for t, (positions, velocities) in enumerate(
            zip(environment["positions"], environment["velocities"])):
        entities = [
            {"id": labels[i],
             "position_q8": [_quantize_unit(positions[i][0]),
                             _quantize_unit(positions[i][1])],
             "velocity_q8": [_quantize_velocity(velocities[i][0]),
                             _quantize_velocity(velocities[i][1])]}
            for i in range(n)
        ]
        observations.append({"time_index": t, "entities": entities,
                             "interactions": edge_records})
    return observations


def generate_perceptual_channel(environment: dict[str, Any],
                                grid_size: int = 6,
                                rho: float = 0.12) -> list[dict[str, Any]]:
    """Emit continuous spatial fields without entity IDs or relation labels."""
    result = []
    for t, (positions, velocities) in enumerate(
            zip(environment["positions"], environment["velocities"])):
        values = common_target_at(positions, velocities, grid_size, rho)
        k = grid_size * grid_size
        result.append({
            "time_index": t,
            "grid_size": grid_size,
            "density": values[:k],
            "velocity_x_moment": values[k:2 * k],
            "velocity_y_moment": values[2 * k:],
        })
    return result
