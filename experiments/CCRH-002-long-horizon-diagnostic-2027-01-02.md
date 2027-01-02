# CCRH-002 — Extended-horizon diagnostic (2027-01-02)

**Status:** Exploratory baseline diagnostic; not confirmatory  
**CI run:** https://github.com/neolee2221-dot/civilizationally-conditioned-representation/actions/runs/53264842114  
**Code commit:**  f2ac4eeb43865c6929f61c807808997277a334ca  
**Artifact:** ccrh002-channel-diagnostics (JSON and CSV; 30-day retention)

## 1. Configuration

- Training episodes: seeds 1000–1004 (5 episodes).
- Held-out episodes: seeds 2000–2002 (3 episodes).
- Components: 8.
- Episode length: 120 integration steps plus initial state.
- Warm-up excluded: first 20 forecast origins.
- Forecast horizons: 1, 5, 10, 20, 40, and 80 steps.
- Baselines: persistence from the channel-derived current target and training-episode mean.
- Evaluation unit: held-out episode; means below are descriptive across three episodes.

The P-channel is the nonlinear/rotated 6×6 sensor calibration control described in experiments/CCRH-002-channel-calibration-2027-01-02.md. Its inverse transform is exact at baseline settings.

## 2. Results

| Horizon | Channel | Mean MSE | Mean normalized MSE |
|---:|:---:|---:|---:|
| 1 | S | 0.0000423428 | 0.000206348 |
| 1 | P | 0.0000257019 | 0.000125600 |
| 5 | S | 0.000661511 | 0.00324254 |
| 5 | P | 0.000643465 | 0.00315460 |
| 10 | S | 0.00258962 | 0.0127475 |
| 10 | P | 0.00256893 | 0.0126450 |
| 20 | S | 0.0101343 | 0.0502720 |
| 20 | P | 0.0101104 | 0.0501556 |
| 40 | S | 0.0373590 | 0.187547 |
| 40 | P | 0.0373272 | 0.187397 |
| 80 | S | 0.108489 | 0.543726 |
| 80 | P | 0.108438 | 0.543530 |

## 3. Interpretation

- Persistence error rises with forecast horizon, from near-zero normalized error at one step to approximately 0.54 at 80 steps. The longest horizon is therefore more discriminating than the original short-horizon diagnostic, though persistence remains a meaningful baseline.
- S and P results are close because the P channel is a known invertible transform of the common aggregate target at baseline settings. This similarity is expected from the calibration design; it is not independent evidence of representational convergence.
- The differences between S and P are descriptive only. Three held-out episodes are insufficient for inferential claims.
- No learned agent or representation was evaluated.

## 4. Next requirements

1. Introduce an evaluator-defined intervention or prediction target that cannot be solved by copying the current aggregate field.
2. Compare persistence, linear autoregression, and matched-capacity learned predictors.
3. Run channel-sufficiency curves under sensor noise, saturation, and lower sensor resolution.
4. Verify structured-channel identity handling and add explicit leakage tests.
5. Expand independent held-out environment seeds before inferential analysis.

## 5. Conclusion

The extended-horizon diagnostic shows that temporal persistence becomes less accurate as the horizon grows. It does not yet establish that the environment is sufficiently difficult for a learned-representation study. The next gate is a task/baseline audit, including intervention prediction and identity-leakage controls. No claim for or against CCRH follows from these results.
