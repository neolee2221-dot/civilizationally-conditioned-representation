# CCRH-002 — Sensor-channel calibration diagnostic (2027-01-02)

**Status:** Exploratory calibration control; not a confirmatory experiment  
**Code commit:** `9fe32376dc88dbd82d9c2fd78abf56c6d3c36815`  
**CI run:** https://github.com/neolee2221-dot/civilizationally-conditioned-representation/actions/runs/53264664540  
**Artifact:** `ccrh002-channel-diagnostics` (JSON and CSV; 30-day retention)

## 1. Purpose

This run verifies that the revised nonlinear P-channel can support the common evaluator-defined prediction target after decoding its declared sensor response transform. It is a calibration control, not a test of representational convergence or divergence.

The earlier P-channel emitted the evaluator target in its original coordinates. That implementation was not a valid channel contrast and its diagnostic report remains only as an audit trail. The current P-channel instead exposes density through a tanh response and velocity moments through a rotated, tanh-transformed flow basis. At baseline settings, the inverse transform recovers the target on the same 6×6 spatial support.

## 2. Configuration

- Training episodes: seeds 1000–1004 (5 episodes).
- Held-out episodes: seeds 2000–2002 (3 episodes; disjoint from training).
- Components: 8.
- Episode length: 120 integration steps plus the initial state.
- Warm-up excluded: first 20 forecast origins.
- Forecast horizons: 1, 5, and 10 integration steps.
- Baselines: persistence from the channel-derived current target; training-episode mean reference.
- Evaluation unit: held-out episode.
- CI: 55 unit tests passed; channel diagnostic, artifact upload, and workflow completed successfully.

## 3. Descriptive results

Mean MSE and normalized MSE over three held-out episodes:

| Horizon | Channel | Mean MSE | Mean normalized MSE |
|---:|:---:|---:|---:|
| 1 | S | 0.0000423428 | 0.000206348 |
| 1 | P | 0.0000257019 | 0.000125600 |
| 5 | S | 0.000661511 | 0.00324254 |
| 5 | P | 0.000643465 | 0.00315460 |
| 10 | S | 0.00258962 | 0.0127475 |
| 10 | P | 0.00256893 | 0.0126450 |

P's persistence MSE is descriptively lower than S's by approximately 39.3% at horizon 1, 2.7% at horizon 5, and 0.8% at horizon 10. These estimates are based on only three held-out episodes and are not inferential.

## 4. Interpretation

1. **Calibration passed:** the P-channel's nonlinear and rotated sensor responses can be inverted at baseline settings, so its reconstructed current target supports the common short-horizon task.
2. **This is not information-equivalence evidence:** the P-channel was deliberately constructed as an invertible transform of the evaluator's aggregate target field. The calibration result is therefore expected by construction. It does not show that arbitrary sensor channels or the S and P observation regimes carry equivalent information.
3. **The task remains too easy:** persistence produces very low errors at all tested horizons. Temporal continuity dominates this diagnostic, limiting its ability to discriminate learned world models.
4. **No learner representations were compared:** these values are channel-level persistence diagnostics only.

## 5. Next design requirements

Before training experimental agents:

- Add harder targets or longer horizons while keeping the common evaluator task fixed.
- Run sensor sufficiency curves over resolution, response saturation, noise, and temporal history.
- Run structured-channel ablations over quantization and identity/topology access.
- Compare matched-capacity learned predictors, not only persistence.
- Define a performance-matching band before representation comparisons.
- Add explicit leakage tests and expand held-out environment seeds.
- Keep this calibration control separate from any confirmatory experiment.

## 6. Conclusion

The revised P-channel calibration control passes its software and reconstruction checks. The experiment is **not ready for learned representation comparison**: the task is highly predictable, the current P transform is invertible by construction, and S/P information access has not been independently matched. No claim for or against CCRH follows from this diagnostic.
