# CCRH-002 — Channel Diagnostic Pilot (2027-01-02)

**Status:** Exploratory diagnostic only; not a confirmatory experiment  
**Workflow run:** https://github.com/neolee2221-dot/civilizationally-conditioned-representation/actions/runs/53261892277  
**Artifact:** `ccrh002-channel-diagnostics` (JSON and CSV; 30-day retention)

## 1. Purpose

This pilot checks whether the current structured (S) and perceptual (P) observation channels support a common short-horizon prediction task at roughly comparable levels. It does not train the proposed experimental agents and does not compare learned representations.

## 2. Configuration

- Training episodes: seeds 1000–1004 (5 complete episodes).
- Test episodes: seeds 2000–2002 (3 complete episodes; disjoint from training).
- Components: 8.
- Episode length: 120 integration steps plus the initial state.
- Warm-up excluded: first 20 forecast origins.
- Forecast horizons: 1, 5, and 10 integration steps.
- Baselines: persistence from the current channel-derived target; training-episode mean as a reference.
- Evaluation unit: held-out episode. The reported means below are descriptive summaries over three test episodes, not inferential estimates.

For S, the current common field is reconstructed from quantized positions and velocities. For P, the current common field is directly observed. The forecast target is the future common field.

## 3. Descriptive results

Mean over the three held-out episodes:

| Horizon | Channel | MSE | MAE | Normalized MSE |
|---:|:---:|---:|---:|---:|
| 1 | S | 0.00004234 | 0.003947 | 0.00020635 |
| 1 | P | 0.00002570 | 0.002624 | 0.00012560 |
| 5 | S | 0.00066151 | 0.013570 | 0.00324254 |
| 5 | P | 0.00064346 | 0.013131 | 0.00315460 |
| 10 | S | 0.00258962 | 0.026495 | 0.01274750 |
| 10 | P | 0.00256893 | 0.026238 | 0.01264495 |

P's descriptive MSE is lower than S's at each tested horizon. The relative reduction in mean MSE is approximately 39.3% at horizon 1, 2.7% at horizon 5, and 0.8% at horizon 10. These percentages are descriptive and based on only three test episodes.

Both channels' persistence baselines strongly outperform the training-mean reference in this slowly evolving environment. This indicates that temporal continuity makes the selected prediction task easy for a persistence baseline; it does not establish that either channel has learned a useful world model.

## 4. Serialized size and scalar counts

Mean per episode over test episodes:

| Channel | Scalar values | Serialized JSON bytes |
|:---:|---:|---:|
| S | 15,488 | 163,084 |
| P | 13,068 | 277,932 |

These are implementation-level accounting measures, not entropy or mutual-information estimates. JSON byte size is affected by textual number formatting and repeated metadata. Scalar counts do not represent equal precision or equal semantic information.

## 5. Interpretation

The pilot does **not** establish information equivalence.

The P-channel directly exposes the current common spatial target field, while S must reconstruct an approximation from quantized entity records. This asymmetry is built into the current design. P's lower one-step error is consistent with its more direct access to the target representation. The small differences at longer horizons do not resolve this confound.

The very low persistence errors also indicate that the environment's current dynamics and forecast horizons may be too easy to discriminate between richer learned representations. The experiment should not move directly to representation comparison on the strength of this pilot.

## 6. Required design revisions before learner comparison

1. Add harder prediction targets or longer horizons while preserving a common evaluator-defined task.
2. Establish channel sufficiency curves across quantization, sensor resolution, noise, and observation history.
3. Use simple baselines with comparable model capacity and training budget, not persistence alone.
4. Separate target construction from the P observation encoding so that P does not receive the target in exactly its evaluator-defined form; alternatively, explicitly treat this as a designed observation advantage and include matched ablations.
5. Evaluate whether S and P can reach a predeclared task-performance band before comparing representations.
6. Expand the number of independent held-out environment seeds before making any statistical claim.

## 7. Conclusion

The diagnostic pipeline and artifact generation work. The current channels support the common short-horizon task, but they are not information-matched, and the task is highly predictable by persistence. The result is a design warning, not evidence for or against CCRH.

No experimental learner has been trained and no representation-convergence or divergence claim is warranted.
