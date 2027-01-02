"""Common evaluator-only targets for CCRH-002."""
from __future__ import annotations

import math
from typing import Any

from latent_environment import minimum_image_delta


def common_target_at(positions: list[list[float]],
                     velocities: list[list[float]],
                     grid_size: int = 6, rho: float = 0.12) -> list[float]:
    """Return flattened density, x-momentum and y-momentum spatial fields."""
    if grid_size < 1 or rho <= 0:
        raise ValueError("grid_size and rho must be positive")
    if len(positions) != len(velocities):
        raise ValueError("positions and velocities must have equal length")

    density: list[float] = []
    ux: list[float] = []
    uy: list[float] = []
    for gy in range(grid_size):
        for gx in range(grid_size):
            qx = (gx + 0.5) / grid_size
            qy = (gy + 0.5) / grid_size
            d = mx = my = 0.0
            for p, v in zip(positions, velocities):
                dx = minimum_image_delta(qx, p[0])
                dy = minimum_image_delta(qy, p[1])
                influence = math.exp(-(dx * dx + dy * dy) / (2.0 * rho * rho))
                d += influence
                mx += influence * v[0]
                my += influence * v[1]
            density.append(d)
            ux.append(mx)
            uy.append(my)
    return density + ux + uy


def generate_common_targets(environment: dict[str, Any], grid_size: int = 6,
                            rho: float = 0.12) -> list[list[float]]:
    """Generate evaluator targets for every stored state (including t=0)."""
    return [
        common_target_at(p, v, grid_size=grid_size, rho=rho)
        for p, v in zip(environment["positions"], environment["velocities"])
    ]
