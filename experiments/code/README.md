# CCRH-001 experimental code

## Requirements

Python 3.11 or newer. The initial generator and unit tests use only the Python standard library.

## Generate a deterministic factorial design

From this directory:

```bash
python synthetic_world.py --entities 24 --agents 20 --world-seed 101 --encoding-seed 202 --output ccrh001_design.json
```

This creates a JSON design manifest with four conditions (A–D) and 20 agent configurations per condition. It does **not** train neural agents or constitute experimental evidence.

## Run unit tests

```bash
python -m unittest -v
```

## Reproducibility

Record the Python version, command-line arguments, generated JSON manifest, and its SHA-256 checksum with every run. Do not overwrite prior manifests; archive each run under a unique identifier.

## Current limitations

- Agents are configuration records, not trained models.
- The current synthetic worlds are generated from a simple random typed-graph process.
- Encoding transformations are symbolic bijections; they are not validated measures of real-world cultural or civilizational differences.
- No CKA, RSA, neural training, power analysis, or confirmatory statistical analysis is implemented yet.
