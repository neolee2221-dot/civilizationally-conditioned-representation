# CCRH-001 — Shared World, Different Epistemic Origins

**Protocol version:** 0.2.0  
**Status:** Initial A/B pilot invalidated for scientific interpretation by an initialization-order confound; redesign in progress; confirmatory protocol not preregistered  
**Date:** 29 December 2026  
**Repository:** https://github.com/neolee2221-dot/civilizationally-conditioned-representation

## 1. Research question

When agents learn from the same underlying environment, does changing the epistemic framing and representational conventions of the information they receive produce measurable differences in their learned representations?

A secondary question is whether shared environmental structure or shared representational conventions better predict alignment under controlled conditions.

This is a small synthetic proof-of-concept. It cannot, by itself, establish claims about all contemporary foundation models or human civilization.

## 2. Hypotheses

- **H1 — Epistemic framing effect:** with the latent environment held constant, agents trained through different but information-equivalent representational schemes will show lower representational alignment than agents trained through the same scheme, on at least some preregistered representation measures.
- **H2 — World-structure effect:** agents exposed to the same latent relational structure will show greater alignment on invariant relational probes than agents exposed to independently generated structures, when the representation schemes are held constant.
- **H3 — Interaction:** the effect of epistemic framing may depend on whether agents share the same underlying environment.
- **H0 / null:** after controlling for architecture, training volume, random seed, and information content, changing the representational scheme produces no meaningful difference under the primary outcome.

The hypotheses are not assumed to be true. Null and contrary results must be reported.

## 3. Factorial design

Use a 2 × 2 design:

| Condition | Latent world | Epistemic encoding |
|---|---|---|
| A | Shared | Shared |
| B | Shared | Different |
| C | Independently generated | Shared |
| D | Independently generated | Different |

### Factor 1: latent world

- **Shared:** agents receive observations generated from the same synthetic relational world.
- **Independent:** agents receive observations generated from separate worlds sampled from the same declared generator and matched on basic size and difficulty statistics.

The independent-world condition must not simply be a random relabeling of the shared world. The generator, seeds, and graph statistics must be recorded.

### Factor 2: epistemic encoding

- **Shared:** agents receive the same encoding conventions, vocabulary, ordering, and explanatory schema.
- **Different:** agents receive distinct, bijectively mappable encodings of the same information.

The encoding transformation must preserve information. It may alter labels, coordinate conventions, taxonomy, ordering, or symbolic vocabulary, but it must not silently remove facts or change task difficulty.

A mapping between every encoding and the latent concepts must be retained for evaluation.

## 4. Agents and training controls

For the first implementation, use a small, transparent neural agent or relational representation learner rather than a large commercial language model.

Hold constant across conditions:

- architecture and parameter count;
- optimizer and learning-rate schedule;
- training steps and batch size;
- number of observations and information content;
- task definitions and reward/loss function;
- preprocessing and stopping criteria.

Use multiple independent random seeds per condition. A proposed pilot is 20 seeds per condition, subject to a power analysis and compute feasibility. Seeds are independent training runs, not independent civilizations or real-world samples.

Record software versions, hardware, configurations, and exact dataset-generation seeds.

## 5. Synthetic environment

Create a finite world with entities and relations. A minimal first version may contain:

- entities with hidden stable identifiers;
- several relation types, such as spatial, causal, hierarchical, and temporal;
- observable attributes;
- a set of prediction and relational-reasoning tasks.

Generate a latent relational graph and observations from a documented process. The world generator should allow exact reproduction from a seed.

For the epistemic-encoding manipulation, create at least two bijective encodings. For example, change arbitrary symbols, category labels, coordinate orientation, or ordering while preserving the underlying relational facts. Avoid culturally loaded labels in the first pilot: the initial test is about representational conventions, not a validated measure of human civilization.

## 6. Outcomes and metrics

### Primary outcome

Representational alignment on a held-out set of matched latent concepts, after applying only transformations justified by the known encoding map.

**Exploratory pilot metrics:** linear CKA and RSA (Spearman correlation of pairwise Euclidean distances) are implemented. The current A/B pilot reports both metrics under raw symbol ordering and known latent-identity mapping. These are exploratory diagnostics only. For confirmatory analysis, linear CKA is the provisional primary metric and RSA a secondary metric; the exact aggregation, normalization, observation set, and statistical model must be frozen in a versioned preregistration before confirmatory runs.

### Secondary outcomes

- local neighborhood agreement;
- relation-prediction consistency;
- cross-agent linear probe transfer;
- performance on held-out tasks;
- robustness under relabeling and coordinate transformations.

Report both raw and appropriately calibrated similarity results. Include local and global measures. Do not interpret representational similarity as proof of identical understanding.

### Important distinction

Measure two things separately:

1. **Raw-coordinate similarity:** whether internal vectors align without remapping.
2. **Semantically mapped similarity:** whether representations align after applying the known bijection between encoding schemes.

If raw similarity decreases but mapped similarity remains high, the encoding changed coordinate conventions without necessarily changing the learned relational structure. This distinction is central to interpreting the experiment.

## 7. Evaluation protocol

- Use held-out entities and relation combinations not seen during training.
- Evaluate all agents on a common latent probe set through the appropriate encoding map.
- Keep evaluation examples and their labels inaccessible during training.
- Include negative controls with shuffled concept mappings.
- Include a positive control where two agents receive identical data and identical initialization, to test the measurement pipeline.
- Include independent-initialization controls to avoid mistaking seed-specific similarity for a condition effect.

## 8. Analysis plan

Fit a factorial model with:

- latent-world condition;
- epistemic-encoding condition;
- their interaction;
- preregistered controls and random effects for seed/run structure.

The exact statistical model must account for pairwise dependence: a model appearing in multiple pairs makes those pairwise observations non-independent.

Report effect sizes, uncertainty intervals, all exclusions, and sensitivity to metric choice. Avoid treating each pairwise comparison as an independent sample.

Before confirmatory runs:

1. conduct a small pilot to verify that the environment and metrics work;
2. estimate variance from pilot runs;
3. define the smallest effect size of interest;
4. perform a power or precision analysis;
5. freeze the protocol and analysis code.

Pilot data must be labeled exploratory and not reused as confirmatory evidence unless the protocol explicitly allows it.

## 9. Interpretation rules

| Result pattern | Cautious interpretation |
|---|---|
| Raw alignment lower in B than A, mapped alignment similar | Encoding changes coordinate-level representation; relational structure may be preserved |
| Both raw and mapped alignment lower in B than A | Evidence consistent with an epistemic-encoding effect in this synthetic task |
| A and B similar, but shared-world conditions exceed independent-world conditions | Environmental structure may dominate under this setup |
| No robust differences | The manipulation may have no effect, may be too weak, or the chosen metrics may not detect it |
| Results vary strongly by metric or seed | Evidence is inconclusive; improve measurement and power |

No result from this synthetic task alone establishes a general law about AI systems or human civilization.

## 10. Threats to validity

- Encoding transformations may inadvertently change difficulty or information content.
- CKA and RSA may be sensitive to representation dimension, sample size, and preprocessing.
- Synthetic relational worlds may not capture the complexity of natural language or human scientific knowledge.
- A symbolic encoding manipulation is not equivalent to a distinct civilization or culture.
- Training objectives can encourage convergence even under different encodings.
- Model architecture and optimizer may impose strong inductive biases.
- The known mapping used in evaluation may favor the experimenter's chosen ontology.

## 11. Reproducibility checklist

- [ ] World generator and seed documented.
- [ ] Encoding transformations and inverse maps published.
- [ ] Model architecture and parameter count recorded.
- [ ] Training configurations frozen.
- [ ] Pilot and confirmatory runs separated.
- [ ] Primary metric and layer preregistered.
- [ ] Power/precision analysis completed.
- [ ] Negative and positive controls included.
- [ ] All seeds, failures, and exclusions reported.
- [ ] Code and generated data released where possible.

## 12. Current status

**Software validation and one exploratory A/B pilot completed; no confirmatory evidence.**

The following components are implemented (but the original A/B pilot has a confirmed initialization-order confound):
- deterministic synthetic relational-world generator and bijective encoding maps;
- small TransE-style relational learning baseline;
- linear CKA and RSA metrics;
- A/B pilot runner with raw-symbol and latent-identity-mapped comparisons;
- unit tests and GitHub Actions execution.

The GitHub Actions run on commit `35bd7563ca3ca77d1ab0549c23a148aa6ad20421` completed successfully. It ran 21 unit tests, generated a design manifest with 4 conditions and 5 agents per condition, trained the A/B pilot, produced 20 descriptive pairwise comparisons (10 within A and 10 within B), and uploaded the manifest and CSV as the `ccrh001-ab-pilot` artifact. The artifact is retained by GitHub Actions for 30 days. Pairwise rows are dependent and must not be treated as independent inferential samples.

The pilot uses 24 entities, 5 agents per condition, 16-dimensional embeddings, 100 epochs, world seed 101, encoding seed 202, and training seed 9000. The CSV contains exploratory diagnostics only. The exploratory CSV reported A raw CKA = 0.9811 and raw RSA = 0.9736; B raw CKA = 0.1244 and raw RSA = 0.0128. These values are retained as historical diagnostics only. A subsequent code audit found that `train_from_agent_config()` initializes vectors in the insertion order of the latent-to-symbol map, while the A/B runner reuses corresponding initialization seeds. This leaks latent identity into initialization. Therefore mapped A/B similarity is expected by construction and cannot be interpreted as evidence that learning recovered shared structure. The raw values also mix symbol-sorting effects with representation differences. See `experiments/CCRH-001-implementation-audit-2027-01-01.md`. The original pilot is invalidated for scientific interpretation and must not be used as evidence for or against H1.

No confirmatory runs have been conducted. The proposed 20 seeds per condition remains tentative and is not a finalized sample-size decision. A power/precision analysis, smallest effect of interest, confirmatory observation set, metric aggregation, and statistical model must be fixed before confirmatory data collection.

This document remains a protocol draft, not a completed preregistration. The symbolic encoding manipulation is not a validated proxy for civilizational difference.


## 13. Redesign gate (1 January 2027)

The current arbitrary-symbol permutation is retained only as a measurement/negative control. A candidate information-preserving alternative, triple-centric versus reified-relation/event-centric encoding, is specified in `experiments/CCRH-001-redesign-spec.md`. Its reversible codec and an exploratory learner integration are now implemented and software-tested. This is not yet a validated experimental comparison. It introduces graph-size and training-budget confounds; no confirmatory runs may begin until the resource-matching, held-out-probe, and preregistration gates in that specification are satisfied.
\n\n## 14. Implementation audit update (1 January 2027)\n\nA code-level audit identified latent-identity leakage through initialization ordering in the original A/B pilot. The pilot is retained for transparency but invalidated as scientific evidence. The detailed finding and corrective requirements are recorded in `experiments/CCRH-001-implementation-audit-2027-01-01.md`. The redesign specification remains a proposal; no corrected substantive experiment or confirmatory run has yet been completed.\n

## 15. Learner integration status (1 January 2027)

The reified event-centric graph can now be passed through a dedicated adapter to the TransE-style baseline. The learner accepts explicit graph schemas, sorts observed identifiers before initialization, and applies role-specific negative-tail candidate sets for reified edges. GitHub Actions run [53083631022](https://github.com/neolee2221-dot/civilizationally-conditioned-representation/actions/runs/53083631022) passed 34 unit tests and completed the exploratory legacy A/B pilot; validation run [53083630976](https://github.com/neolee2221-dot/civilizationally-conditioned-representation/actions/runs/53083630976) also passed.

This is a software integration milestone, not an experiment supporting H1. The reified and triple-centric schemas have not yet been compared under resource-matched conditions or on a frozen common held-out probe set. The historical A/B pilot remains invalidated due to initialization-order leakage. No confirmatory evidence exists.
