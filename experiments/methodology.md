# Proposed Experimental Methodology

## Objective

Estimate whether shared civilizational and epistemic origins contribute measurable explanatory power to representational alignment among AI systems, beyond external-world exposure, direct data overlap, architecture, objectives, scale, and measurement effects.

## Phase 1 — Literature and construct review

1. Review work on representation convergence, multimodal representation learning, epistemic communities, cultural evolution, dataset provenance, and representation similarity metrics.
2. Define civilizational and epistemic overlap as measurable constructs.
3. Develop a coding protocol for corpus provenance and epistemic conventions.
4. Assess inter-rater reliability if human coding is used.
5. Publish the protocol before confirmatory analysis.

## Phase 2 — Observational study

### Model selection

Select models with documented differences in:
- architecture and model family;
- training modalities;
- language and geographic/cultural distribution;
- known data sources and provenance;
- objectives and post-training procedures;
- model scale.

Avoid claiming that training sets are independent unless provenance supports that claim.

### Common evaluation stimuli

Use a shared evaluation set with domain-stratified stimuli. Include:
- mathematical and scientific concepts;
- physical and spatial relations;
- everyday objects and events;
- social and culturally situated concepts;
- controlled synthetic concepts.

Avoid relying exclusively on English-language or culturally narrow benchmarks.

### Measurements

Use multiple measures, potentially including:
- CKA;
- RSA;
- local neighborhood agreement;
- cross-model linear transfer;
- domain-specific relational consistency.

Specify representation layers, preprocessing, normalization, sample sizes, and uncertainty procedures in advance.

## Phase 3 — Controlled intervention

Train or adapt comparable models under matched conditions. Manipulate selected epistemic variables, such as:
- alternative taxonomies for the same underlying entities;
- different explanatory or pedagogical framings;
- alternative symbolic conventions with explicit mappings;
- different validation and evidence-selection curricula.

Keep architecture, compute, task difficulty, exposure volume, and evaluation stimuli as constant as feasible. Verify that the manipulation changes epistemic framing rather than unintentionally changing the underlying task or information content.

Use multiple random seeds and report all runs.

## Phase 4 — Synthetic environments

Construct environments with known generative rules. Give different agents:
- the same environment with different conceptual vocabularies;
- different observation channels over the same latent state;
- matched data volumes and learning objectives.

This allows controlled separation of environmental regularities and representational conventions.

## Analysis plan

- Preregister primary outcomes, hypotheses, exclusions, and statistical models.
- Account for repeated models and pairwise dependence.
- Report effect sizes and uncertainty intervals.
- Conduct sensitivity analysis for corpus-overlap proxies.
- Compare global and local similarity.
- Include negative controls and ablations.
- Distinguish exploratory findings from confirmatory results.

## Reproducibility

Release code, configurations, random seeds, evaluation stimuli, data provenance statements, and analysis scripts where licenses and privacy constraints permit. Record model versions and retrieval dates. Do not redistribute restricted training data.

## Current status

No experiments have been run for this project. This document is a proposed methodology, not a report of results.
