# CCRH-001 implementation audit: initialization-order confound

**Date:** 1 January 2027  
**Status:** Confirmed code-level flaw; prior pilot is not interpretable as evidence of learned convergence.

## Executive finding

Inspection of `synthetic_world.py`, `relational_agent.py`, and `experiment_runner.py` identified an initialization-order confound in the A/B pilot.

The generator constructs `entity_map` by iterating over latent entities in their canonical order and stores mapped symbols in that insertion order. `train_from_agent_config()` then passes `list(entity_map.values())` directly to `RelationalAgent`. The agent initializes vectors by iterating over that list. The same pattern applies to relation symbols. The training runner also uses the same training seed for corresponding A/B agent indices.

Consequently, the same pseudorandom vector sequence is assigned to the same latent entity/relation positions in A and B, even though the observed symbol strings differ. The latent correspondence is therefore implicitly carried into initialization. After applying the known latent map, exact or near-exact mapped alignment is expected by construction, rather than being an independent discovery by learning.

## Consequences for the earlier pilot

The previously reported A/B values (raw and mapped CKA/RSA) must be treated as a diagnostic of the implementation and symbol-ordering pipeline only. In particular:

- The drop in raw similarity is consistent with comparing vectors under different symbol-sorted row orders.
- The mapped similarity cannot be interpreted as evidence that training recovered a shared relational structure, because the initialization order already encoded the latent correspondence.
- The pilot does not test whether distinct representational organizations produce different learned representations.
- No causal or confirmatory claim about CCRH follows from these numbers.

The earlier CSV and pilot report should remain in the repository for transparent provenance, but must be clearly marked as confounded and superseded for scientific interpretation.

## Required correction

1. Decouple initialization order from latent entity order and from the hidden semantic mapping.
2. Make initialization randomness explicit and record per-agent initialization seeds.
3. Add a test that detects whether changing the hidden latent-to-symbol permutation changes the assignment of initial vectors in a way that leaks latent identity.
4. Keep a pure relabeling condition as a software/measurement control, not as the substantive epistemic-framing manipulation.
5. Implement and test the proposed triple-centric versus reified-event-centric transformation separately, including exact round-trip decoding.
6. Match or explicitly model differences in graph size, training examples, optimizer updates, and parameter exposure.
7. Use held-out latent probes, run-level replication, and a preregistered analysis before any confirmatory claim.

## Important distinction

A corrected initialization procedure alone will not turn arbitrary symbol renaming into a meaningful epistemic manipulation. It only removes one confound. The substantive redesign specified in `CCRH-001-redesign-spec.md` remains a separate implementation task.

## Reproducibility and transparency

The original pilot settings, output, and commit history are retained. This audit does not delete or overwrite the earlier results. Future reports must cite this limitation whenever referring to the original A/B pilot.
