"""Deterministic latent dynamical environment for CCRH-002.

The simulator is an abstract synthetic testbed, not a model of biological or
extraterrestrial cognition. Only the evaluator should access complete states.
"""
from __future__ import annotations

import math
import random
from typing import Any


DEFAULTS = {
    "n_entities": 8,
    "steps": 500,
    "dt": 0.02,
    "sigma": 0.18,
    "damping": 0.12,
    "extra_edge_probability": 0.25,
    "velocity_scale": 0.12,
    "mass_low": 0.8,
    "mass_high": 1.2,
    "weight_low": 0.25,
    "weight_high": 1.0,
}


def minimum_image_delta(a: float, b: float) -> float:
    """Return periodic displacement from coordinate a to coordinate b."""
    return (b - a) - math.floor((b - a) + 0.5)


def _wrap(value: float) -> float:
    return value % 1.0


def generate_environment(seed: int, n_entities: int = 8, steps: int = 500,
                         dt: float = 0.02, sigma: float = 0.18,
                         damping: float = 0.12,
                         extra_edge_probability: float = 0.25) -> dict[str, Any]:
    """Generate one complete deterministic episode, including evaluator state."""
    if n_entities < 3:
        raise ValueError("n_entities must be at least 3 for a ring backbone")
    if steps < 1 or dt <= 0 or sigma <= 0 or damping < 0:
        raise ValueError("invalid simulation parameters")
    if not 0.0 <= extra_edge_probability <= 1.0:
        raise ValueError("extra_edge_probability must be in [0, 1]")

    rng = random.Random(seed)
    masses = [rng.uniform(0.8, 1.2) for _ in range(n_entities)]
    positions = [[rng.random(), rng.random()] for _ in range(n_entities)]
    velocities = [[rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)]
                  for _ in range(n_entities)]

    weights = [[0.0 for _ in range(n_entities)] for _ in range(n_entities)]

    def signed_weight() -> float:
        magnitude = rng.uniform(0.25, 1.0)
        return magnitude if rng.random() < 0.5 else -magnitude

    # A connected ring backbone; for n=3 each undirected edge is assigned once.
    for i in range(n_entities):
        j = (i + 1) % n_entities
        if weights[i][j] == 0.0:
            w = signed_weight()
            weights[i][j] = weights[j][i] = w

    for i in range(n_entities):
        for j in range(i + 1, n_entities):
            if weights[i][j] == 0.0 and rng.random() < extra_edge_probability:
                w = signed_weight()
                weights[i][j] = weights[j][i] = w

    position_history = [ [p[:] for p in positions] ]
    velocity_history = [ [v[:] for v in velocities] ]

    for _ in range(steps):
        accelerations = [[0.0, 0.0] for _ in range(n_entities)]
        for i in range(n_entities):
            fx = fy = 0.0
            for j in range(n_entities):
                if i == j or weights[i][j] == 0.0:
                    continue
                dx = minimum_image_delta(positions[i][0], positions[j][0])
                dy = minimum_image_delta(positions[i][1], positions[j][1])
                r2 = dx * dx + dy * dy
                scale = weights[i][j] * math.exp(-r2 / (2.0 * sigma * sigma))
                fx += scale * dx
                fy += scale * dy
            accelerations[i][0] = fx / masses[i] - damping * velocities[i][0]
            accelerations[i][1] = fy / masses[i] - damping * velocities[i][1]

        new_velocities = [
            [velocities[i][axis] + dt * accelerations[i][axis] for axis in range(2)]
            for i in range(n_entities)
        ]
        new_positions = [
            [_wrap(positions[i][axis] + dt * new_velocities[i][axis]) for axis in range(2)]
            for i in range(n_entities)
        ]
        positions, velocities = new_positions, new_velocities
        position_history.append([p[:] for p in positions])
        velocity_history.append([v[:] for v in velocities])

    return {
        "seed": int(seed),
        "config": {
            "n_entities": n_entities, "steps": steps, "dt": dt,
            "sigma": sigma, "damping": damping,
            "extra_edge_probability": extra_edge_probability,
            "velocity_scale": 0.12, "mass_bounds": [0.8, 1.2],
            "weight_magnitude_bounds": [0.25, 1.0],
            "integrator": "semi-implicit-euler",
        },
        "masses": masses,
        "weights": weights,
        "positions": position_history,
        "velocities": velocity_history,
    }
