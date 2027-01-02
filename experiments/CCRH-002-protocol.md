# CCRH-002 — Alternative Epistemic and Sensorimotor Conditions

**Document type:** Experimental concept and protocol specification  
**Version:** 0.1.0  
**Date:** 2 January 2027  
**Status:** Stage 0 prototype implemented; revised channel diagnostic pending CI; no learner or representation-comparison results  
**Repository:** https://github.com/neolee2221-dot/civilizationally-conditioned-representation

## 1. Purpose and scope

CCRH-002 is a separate research track from CCRH-001. It asks whether agents exposed to the same underlying environment, but through substantially different observation channels and concept-forming conditions, develop different internal representations while learning to predict the same environment.

The informal phrase *alien agent* may be used in discussion, but it is not a scientific description of the system. The experiment will model an **alternative epistemic agent**. It will not simulate an actual extraterrestrial intelligence, establish how non-human life would think, or provide evidence about any real civilization beyond Earth.

CCRH-002 is intended to test a narrower computational question: how much representational alignment is induced by shared environmental dynamics, and how much can vary with the structure of an agent's access to those dynamics?

## 2. Research question

When two agents learn from the same latent environment under different observation and learning interfaces, do they develop measurably different internal representations, despite being evaluated on common predictive and intervention tasks?

A secondary question is whether any representational differences remain after controlling for task performance, information access, model capacity, optimization budget, and evaluation procedure.

## 3. Core design principle

The agents must not be given different names for the same human-defined concepts and then described as fundamentally different intelligences. The manipulation must change the **form and organization of evidence available during learning**, not merely vocabulary.

The first study will vary observation channel while keeping the underlying environment fixed. Architecture, objective, action access, and training budget should be held as similar as technically possible. Any unavoidable differences must be measured and reported.

The experiment must not presuppose divergence. Convergence under different observation channels is a valid and informative possible result.

## 4. Staged research design

### Stage 0 — Formal environment and channel specification

Specify and test:
- a deterministic, seed-controlled latent environment;
- its state variables, transition rules, and observable consequences;
- two observation channels derived from the same latent trajectories;
- a common held-out evaluation interface;
- resource and information-budget accounting.

No learning result should be interpreted until both channels are shown to expose sufficient information for the common tasks.

### Stage 1 — Shared-world, different-observation pilot

Both agents encounter the same latent trajectories and environment dynamics.

**Agent S — structured symbolic channel**
- Receives explicit, discrete records generated from the latent state.
- Records may contain entity-like slots, typed attributes, event records, and explicit relational fields.
- These fields are an experimental interface, not a claim that all human cognition uses this ontology.

**Agent P — continuous sensorimotor channel**
- Receives multivariate time-series or field-like sensor measurements derived from the same latent state.
- The channel may include nonlinear mixing, temporal integration or lag, partial observability, and controlled noise.
- It receives no supplied entity identifiers, relation names, or semantic category labels.
- Its sensor transform and noise parameters are public as experimental specifications, but latent semantic mappings are withheld from the learner during training.

The two channels must be calibrated so that differences are not simply caused by one agent receiving less usable information. Calibration will use held-out predictive sufficiency tests, not an assumption that equal numbers of records or scalar values imply equal information.

### Stage 2 — Replication and robustness

Repeat Stage 1 across independent environment seeds, channel seeds, and training seeds. Include:
- multiple channel parameterizations;
- multiple levels of noise and partial observability;
- matched and deliberately mismatched information-budget conditions;
- positive and negative measurement controls.

Pilot data must remain separate from confirmatory data.

### Stage 3 — Architecture and objective factors

Only after the observation-channel effect is characterized should architecture, learning objective, memory mechanism, or active exploration be varied. These should be explicit experimental factors, not bundled into the initial comparison.

### Stage 4 — Different environment dynamics

A later study may expose agents to independently generated environments with different transition laws, then test transfer to a shared environment or common intervention suite. This stage has a distinct estimand and should not be conflated with Stage 1.

## 5. Candidate latent environment

The initial simulator should be deliberately small, transparent, and reproducible. A candidate is a continuous dynamical environment with interacting components and hidden state variables.

The simulator specification must define:
- latent state vector and units;
- transition equations and parameter ranges;
- initial-state distribution;
- interaction and event rules;
- observation times and episode termination;
- intervention operations;
- deterministic generation from recorded seeds.

The simulator must contain nontrivial temporal and interaction structure so that prediction from isolated snapshots is insufficient. Exact equations and parameter values are not yet frozen; they are a Stage 0 deliverable. No particular physical interpretation (for example, atoms, organisms, or planets) should be built into the scientific claims.

## 6. Agent and training controls

Initial preference: use the same broad learner family and comparable parameter count for both channels, with channel-specific input adapters only where required. This reduces, but does not eliminate, architectural confounding.

Hold constant or explicitly account for:
- training episodes and environment trajectories;
- number of observed time steps and channel sampling rate;
- predictive targets and forecast horizons;
- optimizer, update count, and stopping rule;
- parameter count and initialization procedure;
- access to actions, interventions, and reward signals;
- total information and compute budgets.

Do not assume equal sample counts, equal epochs, or equal scalar input counts imply equal information or compute. Report all relevant resource measures. Use independent initialization seeds and ensure that hidden latent identity does not determine initialization order or random-number assignment.

For the first pilot, prefer passive observation and prediction. Active control or exploration should be introduced as a separate factor because it changes the data-generating process.

## 7. Information and leakage controls

The latent simulator state is available to the evaluator, not directly to either learner.

Training data must not contain:
- common latent entity IDs unless those IDs are genuinely part of that channel;
- the evaluator's latent-to-observation mapping;
- held-out labels or intervention outcomes;
- deterministic ordering that reveals latent correspondence.

The symbolic channel may expose discrete records by design. The sensor channel must not be secretly pre-segmented into the same entities and relations under different names.

Both channels must be generated from the same underlying trajectories in Stage 1. Store generation seeds, channel parameters, observation logs, and data hashes.

## 8. Evaluation

### Primary task outcomes

Evaluate both agents on the same held-out latent environment tasks:
- multi-step state or event prediction;
- prediction under controlled interventions;
- generalization to unseen initial conditions and parameter combinations;
- uncertainty calibration where the task permits a calibrated probability forecast.

### Representation outcomes

Representation comparison is secondary to task performance and must use predeclared methods.

Candidate measures:
- predictive probes of held-out latent variables;
- local neighborhood and relational-structure agreement;
- representational similarity with scale-calibrated procedures;
- cross-agent probe transfer under a mapping learned only from a designated calibration split;
- stability across seeds and channel perturbations.

Do not use hidden simulator variables as training targets unless that is explicitly the task. Evaluation probes may read latent variables, but must remain inaccessible during training.

Raw representation similarity is not a direct measure of shared understanding. Any alignment procedure must be declared before confirmatory analysis and tested against permutation and other negative controls.

## 9. Hypotheses

- **H1 — Observation-channel effect:** under a shared latent environment and comparable task performance, different observation channels produce a measurable difference in at least one preregistered representation outcome.
- **H2 — Environmental constraint:** despite channel differences, both agents retain measurable agreement on some predictive or relational regularities required by the common tasks.
- **H3 — Performance–representation dissociation:** agents may achieve comparable predictive performance while their internal representations remain substantially different.
- **H0:** after accounting for information access, capacity, optimization, and measurement, observation-channel differences produce no effect exceeding the preregistered smallest effect of interest.

These hypotheses are alternatives to test, not expected outcomes. In particular, convergence under different channels would count against a strong version of H1, not as a failed experiment.

## 10. Statistical design

The independent training run, nested within environment and channel seeds, is the replication unit. Pairwise comparisons between agents must not be treated as independent observations when the same run appears in multiple pairs.

Before confirmatory data collection:
1. define the primary estimand and one primary representation outcome;
2. define task-performance non-inferiority or matching criteria;
3. specify exclusions and missing-run handling;
4. estimate pilot variance without reusing pilot data as confirmatory evidence;
5. define the smallest effect of interest;
6. perform power or precision analysis;
7. freeze the code, seeds, and statistical analysis plan.

Report effect sizes, uncertainty intervals, all runs, failures, and sensitivity analyses. Do not select the most favorable metric after seeing results.

## 11. Interpretation boundaries

A robust Stage 1 effect would support only a claim about the tested observation channels, learner, simulator, and tasks. It would not show that:
- an agent has acquired a distinct civilization or culture;
- a synthetic agent is genuinely alien or conscious;
- actual extraterrestrial intelligence would represent the world differently;
- civilizational provenance causes representational divergence in foundation models;
- representational divergence implies different predictive competence or access to truth.

A null result would also be informative: it may indicate that shared environmental constraints and task demands dominate the tested channel differences, within the sensitivity of the design.

## 12. Stage 0 decision gate

Do not implement the learner comparison until the following are specified and reviewed:
- [ ] exact latent state and transition equations;
- [ ] environment parameter ranges and seed procedure;
- [ ] symbolic observation schema;
- [ ] continuous sensor observation equations;
- [ ] evidence that both channels support the common tasks;
- [ ] information, sample, and compute accounting plan;
- [ ] no-leakage and initialization tests;
- [ ] held-out task and intervention suite;
- [ ] primary outcome and analysis plan.

## 13. Relationship to CCRH-001

CCRH-001 examines information-preserving representational organization in a synthetic relational-learning setting. Its original A/B pilot was invalidated by an initialization-order confound and must not be cited as evidence for or against its hypotheses.

CCRH-002 asks a different question: how different observation channels and evidence structures shape learning from a shared dynamic environment. It must not be used to retroactively validate CCRH-001, and the two studies should retain separate protocols, code paths, pilot datasets, and claims.

## 14. Current status

The deterministic latent simulator, common evaluator target generator, and both observation channels are implemented under `experiments/code/`. The first diagnostic (five training episodes; three held-out episodes) is retained as an exploratory record, but its P-channel exposed the evaluator's target field directly and was therefore not a fair channel comparison. Its numerical results must not be used to claim information equivalence or channel superiority.

A corrective implementation now makes P a nonlinear, rotated sensor channel on a 6×6 support grid. Its declared inverse-transform decoder is an exact calibration control at baseline settings; this tests that the transformed channel preserves the evaluator target information without exposing target coordinates verbatim. It does not establish general information equivalence between S and P. The revised unit tests (56 passed, including a record-order identity-leakage test) and CI diagnostic completed successfully. Baseline calibration is recorded in `experiments/CCRH-002-channel-calibration-2027-01-02.md`; extended-horizon persistence diagnostics are recorded in `experiments/CCRH-002-long-horizon-diagnostic-2027-01-02.md`. The original direct-target diagnostic remains an audit trail, not current evidence. The S-channel now shuffles entity records independently at each time step so record-array position cannot serve as a stable identity cue; only episode-local IDs preserve within-episode continuity.

No experimental learner has been trained. No learned representations have been compared. A proposed global interaction-gain intervention task is specified in `experiments/CCRH-002-intervention-task.md`; it has not yet been implemented. Stage 0 remains incomplete until intervention stability and task diagnostics, channel-sufficiency curves, explicit leakage checks, and remaining protocol decisions are completed.
