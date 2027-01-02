# CCRH-002 — Shared intervention task specification

**Document type:** Proposed Stage 0 task extension  
**Version:** 0.1.0  
**Date:** 2 January 2027  
**Status:** Design proposal; not implemented or validated  
**Parent protocol:** `experiments/CCRH-002-protocol.md`

## 1. Purpose

The current aggregate-field forecast task is dominated by temporal persistence at short horizons. This document specifies a controlled intervention task intended to test whether agents can predict how the same latent environment responds to a known change in its dynamics.

The intervention is global and does not select individual components. This avoids giving the structured channel an identity-targeting action that the perceptual channel could not receive on equivalent terms.

## 2. Intervention

At a designated intervention step (t_0), multiply the pairwise interaction force by a scalar gain (g) for a fixed pulse duration (L):

[
a_i(t)=g(t)rac{F_i(t)}{m_i}-gamma v_i(t),
]

where (g(t)=g) for (t_0 le t < t_0+L), and (g(t)=1) otherwise.

Proposed pilot levels:
- control: (g=1.0) (no intervention);
- reduced interaction: (g=0.5);
- increased interaction: (g=1.5);
- pulse duration: (L=5) integration steps.

These are candidate engineering values, not frozen confirmatory parameters. Before freezing them, test numerical stability and ensure that intervention effects exceed numerical noise without causing pathological trajectories.

## 3. Information given to agents

Both agents receive the same intervention command as an explicit control input:
- gain (g);
- intervention start relative to the forecast origin;
- pulse duration (L).

The command contains no entity identifier, hidden state, interaction edge, or evaluator-only variable. The intervention is applied globally to all components.

The S-agent receives its structured observation history; the P-agent receives its sensor observation history. Both receive the same control schedule in the same numeric representation.

## 4. Paired counterfactual generation

For each environment seed and initial state, generate matched trajectories:
1. control trajectory with (g=1.0);
2. intervention trajectory with the selected non-unit gain.

All initial positions, velocities, masses, interaction weights, integration parameters, and random seeds are identical within a pair. Only the declared intervention schedule differs.

Intervention assignment must be independent of environment seed and channel identity. Store the paired trajectory identifiers and intervention schedule in evaluator metadata; do not expose hidden latent identifiers to either learner.

## 5. Prediction targets

Retain the common evaluator-defined aggregate target (Y_t). Evaluate two complementary targets:

- **Intervened-state forecast:** predict (Y_{t_0+h}) under the supplied intervention.
- **Intervention effect:** predict (Delta Y_h=Y^{(g)}_{t_0+h}-Y^{(1)}_{t_0+h}) for the paired counterfactual trajectories.

The intervention-effect target is the primary candidate because it isolates the change attributable to the intervention from the uncontrolled trajectory. Forecast horizons should include short and longer intervals after the intervention pulse.

The intervention target must remain evaluator-generated and unavailable as a learner input.

## 6. Baselines and negative controls

At minimum compare:
- persistence / no-change baseline;
- linear autoregressive baseline with the intervention command;
- matched baseline that receives observations but ignores the intervention command;
- intervention-command shuffle negative control;
- paired control trajectory with no intervention.

The no-intervention and command-shuffle controls help detect leakage and whether apparent prediction skill actually uses the intervention information.

## 7. Split and replication

Split by environment seed, not by time points or individual intervention rows. Keep all paired counterfactual trajectories for one environment seed within the same split.

The independent replication unit is the environment seed with its paired intervention conditions. Report per-seed outcomes and uncertainty intervals; do not treat multiple horizons or paired rows from the same seed as independent replications.

## 8. Decision gates

Before implementation:
- [ ] confirm that the intervention pulse produces stable trajectories;
- [ ] confirm that the intervention effect is measurable relative to numerical precision;
- [ ] verify identical intervention-command delivery to S and P;
- [ ] verify paired initial states and all non-intervention parameters are identical;
- [ ] specify the primary horizon and smallest effect of interest;
- [ ] define train/validation/test seed partitions;
- [ ] implement and test command-shuffle and no-intervention controls.

Before representation comparison:
- [ ] demonstrate that both channels support the intervention task within a predeclared performance band;
- [ ] compare matched-capacity predictors;
- [ ] verify that task performance is not driven solely by persistence;
- [ ] freeze the representation metric and statistical analysis plan.

## 9. Interpretation boundary

A difference between S- and P-agent performance or representations would apply only to the specified synthetic dynamics, global interaction-gain intervention, observation channels, learner family, and task. It would not establish a difference between human and non-human cognition, nor a civilizational cause.

The intervention design is a proposed task extension. No intervention experiment has yet been run, and no result should be inferred from this specification.
