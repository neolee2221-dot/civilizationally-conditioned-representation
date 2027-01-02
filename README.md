# Civilizationally Conditioned Representation Hypothesis (CCRH)

**Working title:** *The Civilizationally Conditioned Representation Hypothesis: Shared Epistemic Origins as a Potential Driver of Representational Convergence in Artificial Intelligence*

**Author:** MinerBTC (working pseudonym)  
**Affiliation:** Independent Researcher  
**Status:** Preliminary conceptual research project — not peer reviewed  
**Version:** 0.1.0  
**Date:** 2026-12-29

[English](README.md) · [Русский](translations/ru/README.md) · [O‘zbekcha](translations/uz/README.md)

## Overview

This repository develops a research hypothesis: representational similarities among contemporary AI systems may be influenced not only by shared regularities in the external world, but also by shared civilizational and epistemic origins.

Contemporary AI systems are developed within an interconnected human knowledge ecosystem. Potential common influences include scientific traditions, educational corpora, mathematical and symbolic conventions, validation practices, engineering methods, model architectures, and human-defined objectives.

The project asks:

> To what extent does representational convergence among AI systems reflect shared properties of the external world, and to what extent does it reflect the shared human epistemic environment through which those systems are built and trained?

CCRH is proposed as a **complementary, testable framework**, not as a refutation of the Platonic Representation Hypothesis.

## Research status and caution

This repository currently contains a preliminary conceptual formulation. It does **not** report completed experiments, establish causal effects, or claim that the hypothesis has been empirically validated.

The term *civilizational* refers here to historically accumulated and socially transmitted knowledge systems and practices. It does not imply that all human cultures, languages, or communities share identical worldviews.

## Repository structure

- `paper/` — English and Russian working manuscripts.
- `theory/` — hypothesis, conceptual model, and predictions.
- `experiments/` — proposed methodology and research protocols, including CCRH-001 (representational organization) and CCRH-002 (alternative observation and epistemic conditions).
- `translations/` — automatically generated Russian and Uzbek (Latin) documentation mirrors.
- `references.bib` — selected bibliography.
- `social/` — public communication drafts, to be prepared after manuscript review.

## Core distinctions

The project distinguishes at least four possible sources of representational similarity:

1. **World-structure effects:** systems observe or model the same external regularities.
2. **Epistemic/civilizational effects:** systems inherit overlapping human knowledge, concepts, conventions, and validation practices.
3. **Computational effects:** systems share architectures, optimization methods, objectives, or training procedures.
4. **Measurement effects:** similarity metrics and evaluation design introduce or amplify apparent alignment.

These factors may interact. The empirical task is to estimate their contributions rather than assume one explanation in advance.

## Planned work

1. Conduct a systematic literature review and establish precise terminology.
2. Refine the hypothesis and identify related prior work.
3. Operationalize epistemic overlap and representational convergence.
4. Design controlled experiments and preregister confirmatory analyses.
5. Run reproducible experiments and report null or negative results.
6. Revise the manuscript before any formal preprint submission.

## Experimental tracks

- **CCRH-001:** controlled study of information-preserving representational organization. Its initial A/B pilot is invalidated by an initialization-order confound; software integration has passed tests, but resource-matched comparative and confirmatory evaluation remain outstanding. See `experiments/CCRH-001-protocol.md`.
- **CCRH-002:** design-stage study of agents learning from a shared dynamic environment through different observation channels. The protocol and a candidate mathematical environment/channel specification are documented in `experiments/CCRH-002-protocol.md` and `experiments/CCRH-002-environment-model.md`. A first deterministic simulator and two observation-channel prototypes are implemented under `experiments/code/`. An exploratory persistence-baseline diagnostic has run on five training and three held-out episodes; it found the task highly predictable and confirmed unresolved channel information asymmetry. No experimental learner or representation comparison has been run. See `experiments/CCRH-002-channel-diagnostics-2027-01-02.md`. It is not a simulation of actual extraterrestrial intelligence.

## Contributions and authorship

MinerBTC is the working author name supplied for this project. It may be replaced by the author's legal name before formal submission. No institutional affiliation is claimed.

## License

The manuscript and documentation are intended to be shared under **Creative Commons Attribution 4.0 International (CC BY 4.0)**. Any code added later should receive a separate, explicitly stated software license.

## Citation

A formal citation record will be finalized when a stable manuscript version is archived. See `CITATION.cff`.

## Contact

Use GitHub Issues for scholarly feedback, corrections, and reproducibility questions.
