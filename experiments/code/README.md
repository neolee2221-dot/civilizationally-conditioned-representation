# CCRH-001 experimental code

## Requirements

Python 3.11 or newer. The generator, exploratory relational baseline, and unit tests use only the Python standard library.

## Generate a deterministic factorial design

From this directory:

```bash
python synthetic_world.py --entities 24 --agents 20 --world-seed 101 --encoding-seed 202 --output ccrh001_design.json
```

This creates a JSON design manifest with four conditions (A–D) and 20 agent configurations per condition.

## Train one exploratory relational agent

The current baseline is a small TransE-style embedding model. It learns entity and relation vectors from encoded relational triples:

```python
from synthetic_world import build_factorial_design
from relational_agent import train_from_agent_config

design = build_factorial_design(n_entities=24, n_agents=2)
config = design["conditions"]["A"]["agents"][0]
agent = train_from_agent_config(config, dimension=16, epochs=100, seed=7)
```

The learned vectors are exploratory representations. `representation_metrics.py` provides dependency-free linear CKA and RSA (Spearman correlation of representational dissimilarity matrices). Both require rows to refer to the same observations in the same justified order. These metrics do not perform semantic matching. The baseline does not establish a causal effect of epistemic encoding, and it is not a model of human cognition or civilization.

## Representation metrics\n\n\`linear_cka(x, y)\` compares centered linear Gram matrices. \`rsa_spearman(x, y)\` compares rank order of pairwise Euclidean distances. Use only when observation correspondence is defensible; do not compare unrelated entity IDs across independently generated worlds as if they were matched concepts.\n\n## Run the exploratory A/B pilot\n\n\`\`\`bash\npython experiment_runner.py --entities 24 --agents 5 --dimension 16 --epochs 100 --output ccrh001_ab_pilot.csv\n\`\`\`\n\nThe runner trains paired agents in shared-world conditions A and B, then reports raw-symbol-order and latent-mapped CKA/RSA comparisons. It intentionally does not compare entity vectors across independent-world conditions C/D because those worlds currently have no defensible entity correspondence. Pairwise comparisons are dependent; the CSV is descriptive pilot output, not inferential evidence.\n\n## Run unit tests

```bash
python -m unittest -v
```

## Reproducibility

Record the Python version, command-line arguments, generated JSON manifest, model dimension, epoch count, training seed, and SHA-256 checksum with every run. Do not overwrite prior manifests; archive each run under a unique identifier.

## Current limitations

- The relational agent is a minimal baseline with a simple negative-sampling objective.
- The current synthetic worlds are generated from a simple random typed-graph process.
- Encoding transformations are symbolic bijections; they are not validated measures of real-world cultural or civilizational differences.
- CKA, RSA, calibrated similarity, power analysis, and confirmatory statistical analysis are not implemented yet.
- The current implementation is exploratory and must not be presented as experimental confirmation of CCRH.


## Reified event-centric representation (redesign prototype)

`reified_encoding.py` implements a reversible data codec:
- `encode_reified(world)` converts each fact into an event with source, relation, and target role assignments.
- `decode_reified(encoded)` validates and reconstructs the original entities, relation vocabulary, and fact list.
- `to_training_triples(encoded)` converts the reified representation into a homogeneous role-edge graph with disjoint namespaces for entity nodes, relation-value nodes, and event nodes. It also returns explicit resource counts.

Run the codec tests with:

```bash
python -m unittest -v test_reified_encoding
```

The codec and graph adapter are validated as data transformations only. They are not yet integrated into a matched learning experiment. The reified graph expands each latent fact into three role edges and an event node; this resource difference must be measured and addressed before interpreting any learner comparison.


## Reified learner integration (prototype)

`reified_learner.py` connects the event-centric adapter to the TransE baseline. It uses role-specific negative-tail candidate sets: source/target roles are corrupted only with entity nodes, while the relation role is corrupted only with relation-value nodes. The learner now accepts explicit graph schemas through `train_from_graph()`; observed node and relation IDs are sorted before initialization so dictionary insertion order cannot silently carry latent identity into vector assignment.

This is an integration smoke test, not a fair comparison with triple-centric training. The reified schema has more nodes and three times as many role edges per latent fact. Equal epochs therefore do not imply equal compute, examples, parameter count, or information exposure. A resource-matched split protocol and common held-out probe evaluation are still required. Use independent initialization/training seeds across independent runs.

## CCRH-002 Stage 0 environment prototype

The following modules implement the first deterministic environment and observation-channel prototype:

- `latent_environment.py` — periodic 2D interacting-component dynamics with seeded initial conditions and a symmetric weighted interaction graph.
- `common_targets.py` — evaluator-generated spatial density and velocity-moment targets.
- `observation_channels.py` — S-channel quantized entity/event records and P-channel continuous spatial-field observations.
- `test_ccrh002_environment.py` — determinism, state validity, graph symmetry, channel consistency, and episode-local identifier tests.

Run the full suite from this directory:

```bash
python -m unittest -v
```

Important limitation: the current P-channel exposes the same three spatial fields used to define the common prediction target at the current time. This is a transparent baseline sensor design, but it creates a direct autoregressive input route for the P-agent. The S-agent can derive an approximation from quantized component records. Therefore, task difficulty and information asymmetry must be benchmarked before representation comparisons. This design is not evidence of equal information content, and it may need revision after baseline diagnostics.

The prototype is not yet an agent-learning experiment. It does not establish representational divergence or convergence, and it is not a model of an extraterrestrial intelligence.

## CCRH-002 channel diagnostics

`channel_diagnostics.py` evaluates simple persistence baselines on complete held-out episodes. It compares:
- S: reconstruct the current common spatial field from quantized entity records;
- P: use the current continuous spatial field directly;
- a training-episode mean predictor as a reference baseline.

Training and test episode seeds must be disjoint. The script reports MSE, MAE, target variance, normalized MSE, skill relative to the training-mean baseline, serialized JSON bytes, and scalar-value counts for each channel and forecast horizon.

Run:

```bash
python channel_diagnostics.py --train-seeds 1000,1001,1002,1003,1004 --test-seeds 2000,2001,2002 --steps 120 --warmup 20 --output-dir ccrh002-diagnostics
```

The outputs are diagnostic only. In particular, P directly exposes the current common target field, whereas S reconstructs an approximation from quantized records. The results must not be described as an information-equivalent channel comparison or as evidence about learned-agent representations. CI archives the JSON and CSV outputs as a workflow artifact.
