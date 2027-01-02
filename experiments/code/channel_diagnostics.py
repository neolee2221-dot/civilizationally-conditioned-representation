"""Episode-held-out channel diagnostics for CCRH-002.

Uses transparent persistence and training-mean baselines. This is a channel
sufficiency diagnostic, not a learned-agent comparison.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any

from common_targets import common_target_at, generate_common_targets
from latent_environment import generate_environment
from observation_channels import (
    VELOCITY_CLIP,
    generate_perceptual_channel,
    generate_structured_channel,
)


def _structured_current_target(frame: dict[str, Any], grid_size: int = 6,
                               rho: float = 0.12) -> list[float]:
    positions = [[q / 255.0 for q in row["position_q8"]]
                 for row in frame["entities"]]
    velocities = [[(q / 255.0) * (2.0 * VELOCITY_CLIP) - VELOCITY_CLIP
                   for q in row["velocity_q8"]]
                  for row in frame["entities"]]
    return common_target_at(positions, velocities, grid_size, rho)


def _perceptual_current_target(frame: dict[str, Any]) -> list[float]:
    return (list(frame["density"]) + list(frame["velocity_x_moment"])
            + list(frame["velocity_y_moment"]))


def _mse(actual: list[list[float]], predicted: list[list[float]]) -> float:
    total = 0.0
    count = 0
    for arow, prow in zip(actual, predicted):
        for a, p in zip(arow, prow):
            total += (a - p) ** 2
            count += 1
    return total / count if count else float("nan")


def _mae(actual: list[list[float]], predicted: list[list[float]]) -> float:
    total = 0.0
    count = 0
    for arow, prow in zip(actual, predicted):
        for a, p in zip(arow, prow):
            total += abs(a - p)
            count += 1
    return total / count if count else float("nan")


def _variance(rows: list[list[float]]) -> float:
    values = [v for row in rows for v in row]
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values) / len(values)


def _json_bytes(value: Any) -> int:
    return len(json.dumps(value, separators=(",", ":"), sort_keys=True).encode("utf-8"))


def run_diagnostics(train_seeds: list[int], test_seeds: list[int],
                    steps: int = 120, horizons: tuple[int, ...] = (1, 5, 10),
                    warmup: int = 20, n_entities: int = 8) -> dict[str, Any]:
    if not train_seeds or not test_seeds:
        raise ValueError("train_seeds and test_seeds must be non-empty")
    if set(train_seeds) & set(test_seeds):
        raise ValueError("training and test episode seeds must be disjoint")
    if warmup < 0 or steps <= warmup or any(h < 1 for h in horizons):
        raise ValueError("invalid warmup, steps, or forecast horizon")

    train_targets = []
    for seed in train_seeds:
        env = generate_environment(seed, n_entities=n_entities, steps=steps)
        train_targets.extend(generate_common_targets(env)[warmup:-max(horizons)])

    train_mean = [
        sum(row[j] for row in train_targets) / len(train_targets)
        for j in range(len(train_targets[0]))
    ]

    rows: list[dict[str, Any]] = []
    episode_records: list[dict[str, Any]] = []
    for seed in test_seeds:
        env = generate_environment(seed, n_entities=n_entities, steps=steps)
        targets = generate_common_targets(env)
        s_channel = generate_structured_channel(env, id_seed=seed + 1_000_000)
        p_channel = generate_perceptual_channel(env)

        # Account for one frame per episode; graph metadata is included in S.
        s_bytes = _json_bytes(s_channel)
        p_bytes = _json_bytes(p_channel)
        s_scalars = sum(4 * (len(x["position_q8"]) + len(x["velocity_q8"])) for f in s_channel for x in f["entities"])
        p_scalars = sum(len(f["density"]) + len(f["velocity_x_moment"])
                        + len(f["velocity_y_moment"]) for f in p_channel)

        for horizon in horizons:
            actual: list[list[float]] = []
            s_pred: list[list[float]] = []
            p_pred: list[list[float]] = []
            mean_pred: list[list[float]] = []
            for t in range(warmup, steps + 1 - horizon):
                actual.append(targets[t + horizon])
                s_pred.append(_structured_current_target(s_channel[t]))
                p_pred.append(_perceptual_current_target(p_channel[t]))
                mean_pred.append(train_mean)

            variance = _variance(actual)
            mean_mse = _mse(actual, mean_pred)
            for channel, predicted in (("S", s_pred), ("P", p_pred)):
                mse = _mse(actual, predicted)
                rows.append({
                    "episode_seed": seed,
                    "channel": channel,
                    "horizon_steps": horizon,
                    "n_forecasts": len(actual),
                    "mse": mse,
                    "mae": _mae(actual, predicted),
                    "target_variance": variance,
                    "normalized_mse": mse / variance if variance > 0 else None,
                    "skill_vs_train_mean": 1.0 - mse / mean_mse if mean_mse > 0 else None,
                    "serialized_episode_bytes": s_bytes if channel == "S" else p_bytes,
                    "scalar_values_per_episode": s_scalars if channel == "S" else p_scalars,
                })
        episode_records.append({
            "seed": seed,
            "structured_serialized_bytes": s_bytes,
            "perceptual_serialized_bytes": p_bytes,
            "structured_scalar_values": s_scalars,
            "perceptual_scalar_values": p_scalars,
        })

    return {
        "schema_version": "0.1.0",
        "diagnostic_type": "episode-held-out persistence baseline",
        "train_seeds": train_seeds,
        "test_seeds": test_seeds,
        "steps": steps,
        "warmup": warmup,
        "horizons": list(horizons),
        "n_entities": n_entities,
        "rows": rows,
        "episode_accounting": episode_records,
        "interpretation_warning": (
            "S and P expose different information. P directly exposes the "
            "current common spatial target; S reconstructs an approximation "
            "from quantized entity records. These diagnostics do not establish "
            "information equivalence or compare learned representations."
        ),
    }


def write_outputs(result: dict[str, Any], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "ccrh002_diagnostics.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with (output_dir / "ccrh002_diagnostics.csv").open(
            "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(result["rows"][0]))
        writer.writeheader()
        writer.writerows(result["rows"])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-seeds", default="1000,1001,1002,1003,1004")
    parser.add_argument("--test-seeds", default="2000,2001,2002")
    parser.add_argument("--steps", type=int, default=120)
    parser.add_argument("--warmup", type=int, default=20)
    parser.add_argument("--output-dir", default="ccrh002-diagnostics")
    args = parser.parse_args()
    result = run_diagnostics(
        [int(x) for x in args.train_seeds.split(",")],
        [int(x) for x in args.test_seeds.split(",")],
        steps=args.steps, warmup=args.warmup,
    )
    write_outputs(result, Path(args.output_dir))
    print(json.dumps({
        "train_episodes": len(result["train_seeds"]),
        "test_episodes": len(result["test_seeds"]),
        "rows": len(result["rows"]),
        "output_dir": args.output_dir,
        "warning": result["interpretation_warning"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
