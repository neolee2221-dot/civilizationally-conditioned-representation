# Conceptual Model

## 1. Overview

CCRH treats representational alignment as a possible joint outcome of external-world, epistemic, computational, objective-related, data, and measurement factors.

Let (A_{ij}) denote the measured alignment between models (i) and (j):

[
A_{ij}=f(R_{ij},C_{ij},E_{ij},T_{ij},O_{ij},S_i,S_j,M_{ij},D_{ij})
]

This is a conceptual map, not an identified causal model or fitted equation.

## 2. Candidate variables

| Symbol | Construct | Possible operationalization | Main caveat |
|---|---|---|---|
| (A_{ij}) | Representational alignment | CKA, RSA, local neighborhood agreement | Metric-dependent |
| (R_{ij}) | Shared external-world exposure | Matched stimuli, environment logs, sensor distributions | Hard to separate from data |
| (C_{ij}) | Civilizational knowledge overlap | Source provenance, corpus lineage, citation/topic overlap | Civilizational scope is difficult to quantify |
| (E_{ij}) | Epistemic-practice overlap | Shared measurement standards, taxonomies, validation protocols | May be latent and correlated with C |
| (T_{ij}) | Computational similarity | Architecture, tokenizer, optimizer, training recipe | Many dimensions |
| (O_{ij}) | Objective similarity | Loss functions, tasks, reward and instruction objectives | Often incompletely disclosed |
| (S_i,S_j) | Scale | Parameters, compute, data volume, training steps | Parameters alone are insufficient |
| (M_{ij}) | Measurement conditions | Layer selection, normalization, stimuli, metric implementation | Can induce artifacts |
| (D_{ij}) | Direct data overlap | Document-level or sample-level overlap, where auditable | Exact training corpora often unavailable |

## 3. Causal caution

A correlation between epistemic overlap and alignment does not establish causation. Potential confounders include language, model family, architecture, objective, scale, data quality, and evaluation design.

A causal study should manipulate one or more epistemic factors while holding other conditions constant, use multiple random seeds, and preregister primary outcomes.

## 4. Candidate empirical model

For repeated pairwise observations, a possible starting point is:

[
A_{ij} = \beta_0 + \beta_R R_{ij}+\beta_C C_{ij}+\beta_E E_{ij}
+\beta_T T_{ij}+\beta_O O_{ij}+\beta_D D_{ij}
+\gamma X_{ij}+u_{ij}
]

This expression is illustrative. A suitable model must account for dyadic dependence, repeated models, domain and layer effects, measurement error, and possible interactions. It should be selected only after the data-generating design is specified.

## 5. Required reporting

- Operational definitions and provenance for every predictor.
- Reliability and validity evidence for epistemic-overlap measures.
- Uncertainty intervals and sensitivity analyses.
- Negative controls and alternative metrics.
- Explicit treatment of missing or undisclosed training information.
- No causal language for observational associations alone.
