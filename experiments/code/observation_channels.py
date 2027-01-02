"""Structured and nonlinear continuous-sensor observation channels for CCRH-002."""
from __future__ import annotations

import math
import random
from typing import Any

from common_targets import common_target_at

VELOCITY_CLIP = 2.0
WEAK_WEIGHT_THRESHOLD = 0.15
SENSOR_GRID_SIZE = 6
SENSOR_RHO = 0.12
SENSOR_ANGLE = 0.37
DENSITY_SCALE = 2.0
FLOW_SCALE = 0.5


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
        # Record order is not a stable identity channel. Only the episode-local
        # IDs preserve within-episode continuity, as declared by the protocol.
        frame_rng = random.Random(id_seed + 10_000 + t)
        frame_rng.shuffle(entities)
        observations.append({"time_index": t, "entities": entities,
                             "interactions": edge_records})
    return observations


def _sensor_centres() -> list[tuple[float, float]]:
    """Public 6x6 sensor geometry; values are transformed before exposure."""
    points = []
    for gy in range(SENSOR_GRID_SIZE):
        for gx in range(SENSOR_GRID_SIZE):
            x = (gx + 0.5) / SENSOR_GRID_SIZE
            points.append((x, (gy + 0.5) / SENSOR_GRID_SIZE))
    return points


def generate_perceptual_channel(environment: dict[str, Any]) -> list[dict[str, Any]]:
    """Emit nonlinear, rotated sensor responses rather than evaluator-target coordinates."""
    result = []
    centres = _sensor_centres()
    c, s = math.cos(SENSOR_ANGLE), math.sin(SENSOR_ANGLE)
    for t, (positions, velocities) in enumerate(
            zip(environment["positions"], environment["velocities"])):
        # Sensor resolution and kernel differ from the evaluator's 6x6 target.
        raw = common_target_at(positions, velocities, SENSOR_GRID_SIZE, SENSOR_RHO)
        k = SENSOR_GRID_SIZE * SENSOR_GRID_SIZE
        density, ux, uy = raw[:k], raw[k:2 * k], raw[2 * k:]
        flow_a = [ux[i] * c + uy[i] * s for i in range(k)]
        flow_b = [-ux[i] * s + uy[i] * c for i in range(k)]
        result.append({
            "time_index": t,
            "sensor_grid_size": SENSOR_GRID_SIZE,
            "density_response": [math.tanh(v / DENSITY_SCALE) for v in density],
            "flow_a_response": [math.tanh(v / FLOW_SCALE) for v in flow_a],
            "flow_b_response": [math.tanh(v / FLOW_SCALE) for v in flow_b],
        })
    return result


def reconstruct_perceptual_target(frame: dict[str, Any],
                                  target_grid_size: int = 6) -> list[float]:
    """Simple nearest-sensor reconstruction baseline for the evaluator target grid.

    The reconstruction is intentionally lossy: it inverts sensor response
    nonlinearities, then assigns each evaluator grid point its nearest sensor.
    It is a diagnostic baseline, not a learned decoder.
    """
    if target_grid_size < 1:
        raise ValueError("target_grid_size must be positive")
    k = SENSOR_GRID_SIZE * SENSOR_GRID_SIZE
    arrays = [frame["density_response"], frame["flow_a_response"],
              frame["flow_b_response"]]
    if any(len(values) != k for values in arrays):
        raise ValueError("perceptual frame has an invalid sensor count")

    def safe_atanh(value: float) -> float:
        return math.atanh(max(-0.999999, min(0.999999, value)))

    density = [safe_atanh(v) * DENSITY_SCALE
               for v in frame["density_response"]]
    flow_a = [safe_atanh(v) * FLOW_SCALE
              for v in frame["flow_a_response"]]
    flow_b = [safe_atanh(v) * FLOW_SCALE
              for v in frame["flow_b_response"]]
    c, s = math.cos(SENSOR_ANGLE), math.sin(SENSOR_ANGLE)
    ux = [flow_a[i] * c - flow_b[i] * s for i in range(k)]
    uy = [flow_a[i] * s + flow_b[i] * c for i in range(k)]

    sensors = _sensor_centres()
    out_d, out_x, out_y = [], [], []
    for gy in range(target_grid_size):
        for gx in range(target_grid_size):
            qx, qy = (gx + 0.5) / target_grid_size, (gy + 0.5) / target_grid_size
            nearest = min(
                range(k),
                key=lambda i: (
                    ((sensors[i][0] - qx + 0.5) % 1.0 - 0.5) ** 2
                    + ((sensors[i][1] - qy + 0.5) % 1.0 - 0.5) ** 2
                ),
            )
            out_d.append(density[nearest])
            out_x.append(ux[nearest])
            out_y.append(uy[nearest])
    return out_d + out_x + out_y
