# CCRH-001 redesign specification: information-preserving representational schemes

**Status:** Reversible reification codec and exploratory learner integration implemented; resource-matched evaluation and confirmatory design pending  
**Date:** 1 January 2027

## 1. Purpose

Replace the current B-condition manipulation (arbitrary bijective symbol renaming) with a learning-relevant representational transformation. The current permutation condition remains as a measurement negative control. It is not treated as an epistemic-framing manipulation.

The target question is narrower than the full CCRH: when the same latent relational facts are encoded through different information-preserving representational organizations, does a controlled learner develop measurably different representations or transfer behavior?

## 2. Proposed manipulation

Compare two encodings of the same finite typed relational graph.

### Scheme T: triple-centric

Each fact is represented directly as a typed triple:

`(head, relation, tail)`

Example: `(e17, causes, e04)`.

### Scheme R: reified-relation / event-centric

Each fact receives a stable fact/event identifier `f_k`. It is represented by three role assignments:

- `(f_k, has_source, e17)`
- `(f_k, has_relation, causes)`
- `(f_k, has_target, e04)`

Relation types become values in a relation-vocabulary namespace (or explicit relation nodes), not edge predicates. The transformation is reversible if each event has exactly one source, one relation value, and one target, and duplicate facts are handled with stable unique event IDs.

This is a change in representational organization, not a mere renaming of symbols. It is a candidate operationalization of schema/framing differences, not a proxy already validated for human civilizational epistemologies.

## 3. Information-preservation proof obligation

Before training, implement a decoder for Scheme R and verify for every generated world:

1. every original triple decodes to exactly one original fact;
2. no extra fact is introduced;
3. no original fact is lost;
4. the decoded fact multiset equals the original fact multiset;
5. duplicate triples, if allowed by the generator in future, remain distinguishable through event IDs.

The same latent world and same train/held-out split must be used in both schemes. Event IDs must not reveal entity identity or relation semantics.

## 4. Confounds and controls

The reified scheme has more nodes and triples than the triple-centric scheme. Therefore a naïve comparison would confound representational organization with training volume, graph size, parameter exposure, and optimization steps.

The implementation must explicitly choose and report a resource-matching strategy. At minimum run sensitivity analyses under:
- equal number of latent facts presented;
- equal number of optimizer updates / training examples;
- matched observation budget where feasible.

Do not claim exact equality of information-processing cost unless it is demonstrated. Record graph node count, edge count, unique symbols, training examples, updates, and parameter count for each condition.

Use the same learner family and objective where technically defensible. If the two schemas require different model heads or objectives, treat architecture/objective as additional factors rather than silently changing them.

## 5. Evaluation

Evaluation must use a common held-out latent probe set. Do not compare rows by sorting arbitrary symbol strings.

Predefine:
- entity-level probes;
- relation/fact prediction probes;
- held-out compositional combinations;
- decoding and task-performance metrics.

Report separately:
1. raw coordinate similarity;
2. similarity after the known, predeclared semantic correspondence;
3. predictive transfer between agents;
4. task performance and calibration.

A semantic map may align entity identities, but must not be optimized on the evaluation outcomes. Report sensitivity to map choice and probe construction.

## 6. Replication and statistics

The independent training run is the replication unit. Pairwise agent comparisons are not independent observations because each agent appears in multiple pairs.

Use independent run-level summaries or a hierarchical model that accounts for repeated agents and pair structure. Freeze the primary estimand, metric, aggregation, uncertainty method, and smallest effect of interest before confirmatory data collection. Determine sample size through power/precision analysis, not by adopting 20 seeds by default.

Separate pilot data from confirmatory data. The current pilot cannot be reused as confirmatory evidence.

## 7. Required software tests

- round-trip encode/decode equality for generated worlds;
- rejection of malformed reified facts (missing/duplicate roles);
- invariance of decoded world under arbitrary event-ID permutation;
- negative control: deliberately corrupted role mapping must fail round-trip;
- held-out split identity across schemes;
- deterministic reproducibility by seed;
- metric tests on known synthetic representations;
- resource accounting tests.

## 8. Decision gate

Do not launch confirmatory experiments until:
- round-trip equivalence tests pass;
- the resource-matching strategy is explicit;
- the learner and objective are comparable or differences are modeled;
- the held-out probe set is frozen;
- primary estimand and statistical analysis are preregistered;
- pilot and confirmatory seeds are separated.

## 9. Interpretation boundary

Even a robust effect would establish only that this particular information-preserving representational organization affects this particular learner on this synthetic task. It would not establish that civilizations have distinct epistemologies, that culture causes foundation-model representational divergence, or that CCRH is generally true. Those claims require separate operational definitions and studies with culturally and linguistically grounded data.


## 10. Implementation progress (1 January 2027)

The repository now contains `experiments/code/reified_encoding.py`, with `encode_reified()` and `decode_reified()`. The codec preserves the entity and relation vocabularies and represents each fact as an event with explicit source, relation, and target roles. It rejects unknown events, unknown roles/values, duplicate event IDs, duplicate role assignments, and incomplete events.

The test suite in `experiments/code/test_reified_encoding.py` covers exact world round-trip, event-order permutation, event-ID renaming, missing and duplicate roles, unknown events, and unknown fact values.

This is only the data-transformation layer. It does not yet demonstrate that a learner can train comparably on both schemas. The resource-matching, common held-out probe, learner integration, and preregistration gates remain open. The new event-ID renaming invariance test was committed separately; its CI result must be checked before treating the change as validated.


## 11. Reified graph adapter and resource accounting

The codec now exposes `to_training_triples(encoded)`. It maps entity values, relation values, and fact/event identifiers into disjoint node namespaces, then represents each fact with three typed role edges (`source`, `relation`, `target`). The adapter returns counts for latent facts, graph nodes, graph edges, and unique symbols.

This enables an explicit inventory of the representational expansion: for each latent fact, the reified graph currently creates one event node and three role edges, in addition to retaining entity and relation-value nodes. These counts make the resource difference visible; they do not establish equal computational cost or equal optimization exposure.

A unit test checks the adapter's node namespaces, edge count, and reported resource totals. CI for the adapter change is pending at the time of this edit. Learner integration, held-out evaluation, and resource-matched sensitivity analysis remain unimplemented.


## 12. Learner integration update (1 January 2027)

The baseline learner now exposes `train_from_graph(nodes, relations, triples, ...)`, allowing either schema to be supplied explicitly. Node and relation identifiers are sorted before vector initialization, preventing the earlier insertion-order mechanism from silently assigning the same pseudorandom vector sequence to corresponding latent entities across differently encoded maps. Independent experimental runs still require independent seeds.

A new `reified_learner.py` connects the reified adapter to the TransE-style learner. It uses role-constrained negative-tail candidates:
- `has_source` and `has_target`: entity nodes only;
- `has_relation`: relation-value nodes only.

The adapter vocabulary was corrected to use the same role-predicate names that its generated triples actually contain. Tests now exercise a complete training smoke test on the reified graph and check that graph initialization is invariant to the order in which node IDs are supplied.

**Verification:** GitHub Actions run [53083631022](https://github.com/neolee2221-dot/civilizationally-conditioned-representation/actions/runs/53083631022) completed successfully on commit `ecd1fb911827fa34347e68b5df031f86d4153ddc`. The test job ran 34 unit tests successfully, generated the design manifest, ran the historical exploratory A/B pilot, and uploaded its artifact. The separate validation run [53083630976](https://github.com/neolee2221-dot/civilizationally-conditioned-representation/actions/runs/53083630976) also completed successfully.

This verifies software integration only. It does not establish fair comparison between schemas: the reified graph still expands each latent fact into three role edges and introduces event and relation-value nodes. Equal epochs are not equal compute or parameter exposure. No held-out comparative evaluation, resource matching, power analysis, or confirmatory run has been completed. The earlier A/B pilot remains invalidated.
