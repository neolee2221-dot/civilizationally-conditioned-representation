# CCRH-001 exploratory A/B pilot — numerical audit

**Date:** 1 January 2027  
**Run:** GitHub Actions run 53081257742  
**Commit tested:** `3a54eb95a26b6aa1a8fe7ff36efa538a9775452c`  
**Configuration:** 24 entities; 5 agents per condition; 16 dimensions; 100 epochs; world seed 101; encoding seed 202; training seed 9000.

## 1. Descriptive results

There are 10 pairwise comparisons within each condition. Pairwise rows are dependent because each agent appears in four comparisons. The means below are descriptive summaries, not inferential estimates.

| Metric | A: shared encoding | B: different bijective encodings |
|---|---:|---:|
| Raw linear CKA (mean) | 0.9811 | 0.1244 |
| Mapped linear CKA (mean) | 0.9811 | 0.9811 |
| Raw RSA Spearman (mean) | 0.9736 | 0.0128 |
| Mapped RSA Spearman (mean) | 0.9736 | 0.9736 |

For every corresponding agent pair, the mapped B metrics equal the A metrics to the precision printed in the CSV. Raw B metrics vary substantially and are low.

## 2. What the result does and does not show

The pilot shows that arbitrary bijective symbol relabeling can sharply reduce similarity when rows are compared in raw symbol-sorted order, while similarity is restored when the known latent-identity correspondence is applied.

This is primarily a **permutation / correspondence demonstration**. It is not evidence that a different epistemic framework changes what the learner has learned.

The implementation explains the exact mapped match:

- `make_encoding` builds each entity map in the original latent entity order.
- `train_from_agent_config` initializes entity vectors in the insertion order of `entity_map.values()`, which follows that latent order.
- The same training seeds are paired across A and B.
- The B encoding changes symbol names, but preserves the underlying triples and their ordering.
- The mapped evaluation restores latent entity order.

Consequently, the training process is effectively the same computation under a bijective renaming of dictionary keys. The mapped equality is therefore expected from the current construction and should not be interpreted as an independent discovery.

The raw comparison has a different limitation: sorting arbitrary observed symbols does not establish semantic correspondence. Raw B values mostly quantify the mismatch induced by comparing different arbitrary symbol orders. They are not a clean measure of representational divergence.

## 3. Methodological conclusion

**H1 is not tested by this pilot in its intended substantive sense.** The current manipulation changes arbitrary labels, not epistemic framing, ontology, feature construction, explanatory schema, or learning-relevant conventions.

The pilot is still useful as a software and measurement sanity check:

1. the model can train under the generated encodings;
2. raw and mapped comparisons can be computed;
3. known bijections can restore the intended observation correspondence;
4. arbitrary label order can produce misleadingly low raw similarity.

It does not establish a civilizational effect, a general AI convergence effect, or a causal effect of epistemic provenance.

## 4. Required redesign before confirmatory work

1. **Keep label permutation as a negative/control condition.** It should verify invariance under a pure bijective renaming and the correctness of correspondence handling.
2. **Introduce a substantive encoding manipulation.** Change a learning-relevant representational convention while preserving the recoverable information and task target. Candidate manipulations include relation-centric versus entity-centric serialization, alternative factorization of compound relations, or different compositional feature schemas. The exact transformation must be formally specified and proven information-preserving.
3. **Separate initialization from encoding.** Define how initialization is matched across conditions without leaking latent identities into the learner. Include both controlled matched-initialization and independent-initialization sensitivity conditions.
4. **Use held-out probes.** Compare representations on a common latent probe set after a preregistered mapping procedure, not merely by sorting observed symbol strings.
5. **Add positive and negative controls.** Include identical-data controls, pure-permutation controls, shuffled-map controls, and tests that mapped metrics behave as expected.
6. **Freeze the estimand and analysis.** Specify the unit of replication (independent training run), primary metric aggregation, uncertainty procedure, smallest effect of interest, and power/precision analysis before confirmatory runs.

## 5. Next implementation target

Implement automated invariance tests for bijective relabeling and shuffled-correspondence negative controls. Then redesign the B condition around a formally defined, information-preserving representational transformation. Do not increase the number of seeds or describe the next run as confirmatory until the manipulation and estimand are valid.

## 6. Reproducibility

The exact CSV is printed in the GitHub Actions log for run 53081257742 and uploaded as the `ccrh001-ab-pilot` artifact. The workflow completed successfully after the GitHub Actions steps were upgraded to Node.js 24-compatible major versions.

Run: https://github.com/neolee2221-dot/civilizationally-conditioned-representation/actions/runs/53081257742
