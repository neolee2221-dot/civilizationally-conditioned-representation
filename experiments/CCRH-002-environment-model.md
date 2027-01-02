# CCRH-002 — Latent Environment and Observation Model

**Document type:** Stage 0 technical specification  
**Version:** 0.1.0  
**Date:** 2 January 2027  
**Status:** Proposed baseline; equations and parameter values are frozen only for the first software prototype, not for confirmatory research  
**Parent protocol:** `experiments/CCRH-002-protocol.md`

## 1. Design objective

Define one reproducible latent dynamical environment and two observation channels that expose different structures of evidence:

- **S-channel (structured):** discrete, entity-indexed records and explicit typed interaction records.
- **P-channel (perceptual):** continuous, spatially distributed sensor measurements with no entity identifiers or explicit relation labels.

Both channels are generated from the same latent trajectories in Stage 1. Neither channel is declared more natural, intelligent, or epistemically superior. The labels S and P are technical identifiers only.

This is a synthetic computational testbed. It is not a model of an actual alien mind, a biological organism, or a human civilization.

## 2. Latent environment

### 2.1 State space

The baseline world contains (N=8) interacting components in a two-dimensional periodic square domain:

[
mathcal{D}=[0,1)^2.
]

For component (i), the hidden state at discrete time (t) is:

[
s_i(t)=(x_i(t),v_i(t),m_i),
]

where:
- (x_i(t)in[0,1)^2) is position;
- (v_i(t)inmathbb{R}^2) is velocity;
- (m_i>0) is a fixed inertial parameter.

The complete latent state is (S_t={s_i(t)}_{i=1}^N), together with a fixed symmetric interaction matrix (W).

The evaluator has access to (S_t) and (W). Learners do not receive the complete latent state directly.

### 2.2 Periodic displacement

For positions (x_i,x_j), define the minimum-image displacement componentwise:

[
d_{ij}=x_j-x_i-operatorname{round}(x_j-x_i).
]

Thus each coordinate of (d_{ij}) lies in the minimum-image interval around zero. Let (r_{ij}^2=d_{ij}^{mathsf T}d_{ij}).

### 2.3 Interaction structure

The interaction matrix satisfies:
- (W_{ij}=W_{ji});
- (W_{ii}=0);
- (W_{ij}in[-1,1]).

A fixed sparse interaction graph is generated once per environment seed. For the baseline, include a connected ring backbone and a seed-selected set of additional non-self edges. Assign each included edge a signed weight sampled from a declared bounded distribution; absent edges have weight zero.

The sign of (W_{ij}) controls the direction of the pairwise interaction. The magnitude controls its strength. Exact graph-generation and weight-sampling algorithms must be implemented deterministically and tested against the recorded seed.

### 2.4 Dynamics

Use a smooth bounded pairwise force:

[
F_i(t)=sum_{j
e i} W_{ij},d_{ij}(t)
expleft(-rac{r_{ij}(t)^2}{2sigma^2}ight).
]

The acceleration is:

[
a_i(t)=rac{F_i(t)}{m_i}-gamma v_i(t).
]

Baseline constants:
- time step (Delta t=0.02);
- interaction length scale (sigma=0.18);
- damping (gamma=0.12).

Use semi-implicit Euler integration:

[
v_i(t+Delta t)=v_i(t)+Delta t,a_i(t),
]

[
x_i(t+Delta t)=
operatorname{wrap}_{[0,1)^2}
left(x_i(t)+Delta t,v_i(t+Delta t)ight).
]

The wrap operation is applied componentwise modulo 1. No process noise is used in the baseline dynamics. Optional noise is a later robustness factor, not part of the first deterministic prototype.

### 2.5 Initial conditions and episode

For each environment seed:
- sample initial positions independently and uniformly in ([0,1)^2);
- sample initial velocities from a zero-mean bounded distribution, then apply a fixed documented scale;
- sample positive masses from a bounded interval, for example ([0.8,1.2]);
- generate the interaction graph and weights as above.

The precise pseudorandom generator, draw order, distributions, and seed derivation must be specified in code and tested. Do not rely on implicit global random state.

Prototype episode length: 500 integration steps. The first 50 steps are a warm-up interval and are excluded from the default training/evaluation windows. These are engineering defaults to validate stability, not statistically justified sample sizes.

## 3. Common prediction target

To make the task comparable without requiring the perceptual agent to recover entity identities, define a common evaluator-generated spatial field.

Let (q_k) be the centers of a fixed (6	imes6) regular grid over (mathcal D), with (K=36) sensor locations. Let (ho=0.12). For each location (q_k), define:

[
g_{ik}(t)=
expleft(-rac{delta(q_k,x_i(t))^{mathsf T}
delta(q_k,x_i(t))}{2ho^2}ight),
]

where (delta) is the same periodic minimum-image displacement.

The common target vector (Y_tinmathbb R^{3K}) contains, for every grid location:
- occupancy-like field (D_k(t)=sum_i g_{ik}(t));
- first velocity-moment fields (U^x_k(t)=sum_i g_{ik}(t)v^x_i(t));
- (U^y_k(t)=sum_i g_{ik}(t)v^y_i(t)).

The supervised prediction task is to predict (Y_{t+h}) from an observation history ending at (t), for preregistered forecast horizons. Initial prototype horizons: (hin{1,5,10}) integration steps.

The common target is generated from latent state only by the evaluator. It is not supplied as an input to either learner unless a separately declared autoregressive baseline is being tested.

This target intentionally measures aggregate spatial dynamics. It does not test entity identity recovery. Entity-level tracking and identity-sensitive interventions would require a separate task with carefully matched access to identity information.

## 4. Observation channel S — structured records

At each observation time, the S-channel emits a structured record with:
1. one row per component, containing an episode-local arbitrary identifier, quantized position, and quantized velocity;
2. a list of interaction records for graph edges, containing the two endpoint identifiers and a coarse signed interaction class.

Position coordinates are quantized to 8-bit integers per axis after mapping ([0,1)) to ({0,ldots,255}). Velocity coordinates are quantized using a fixed, published clipping interval and 8-bit linear quantization. The clipping interval must be selected from training-generation bounds only and fixed before evaluation.

Interaction class is determined by a preregistered threshold rule on (W_{ij}): attractive, repulsive, or weak/neutral. The exact thresholds must be fixed in code before the pilot. The S-channel does **not** receive the exact real-valued (W_{ij}) or masses in the baseline.

Identifiers are randomly permuted independently per episode and carry no cross-episode semantic meaning. Entity records are also shuffled independently at each time step, so array position is not a stable identity cue; only the episode-local ID preserves within-episode continuity. The identifier permutation must not determine model initialization.

The structured schema is an explicit experimental representation. It is not described as a universal human ontology.

## 5. Observation channel P — continuous field sensors

At each observation time, the implemented P-channel samples a 6×6 regular grid of sensor locations, using the same Gaussian support scale (rho=0.12) as the evaluator's target grid.

For each of the 36 sensor locations, it computes local density and two local velocity-moment values. The two velocity components are rotated by a fixed angle (0.37 radians); density and flow values are passed through fixed tanh response functions with declared scales. The channel therefore emits 108 nonlinear sensor responses per time step.

The learner receives the ordered sensor array, but no component IDs, edge list, interaction labels, or explicit segmentation into entities. Sensor geometry and response equations are public. Hidden component states and the interaction matrix are not provided.

This is a deliberately simple continuous sensor interface, not a claim about non-human perception. The evaluator's target coordinates are not exposed verbatim: density responses are passed through a tanh nonlinearity, and the two flow components are rotated and nonlinearly transformed. The declared inverse decoder is an exact calibration control at the baseline 6×6 geometry, not a learned decoder. This establishes that the channel can preserve the target information under a known invertible transform; it does not establish general information equivalence between S and P.

Later robustness variants may introduce additional sensor mixing, temporal lag, partial sensor dropout, and calibrated noise. These must be separate, parameterized conditions.

## 6. Important information asymmetry

The S-channel exposes component indexing and coarse interaction topology. The P-channel exposes nonlinear, rotated local field measurements and does not expose identity or topology directly. These channels are not information-equivalent by definition. The initial P prototype also exposed the evaluator target directly; that version is retained only as a superseded diagnostic and has been replaced by the nonlinear sensor implementation described in Section 5.

The Stage 0/Stage 1 implementation must quantify this asymmetry rather than conceal it. Required diagnostics include:
- channel dimensionality and precision;
- bytes and scalar values per observation;
- temporal sampling rate;
- empirical predictability of the common target from each channel;
- performance of simple non-neural baselines;
- sensitivity to quantization, clipping, and sensor resolution.

A comparison of learned representations is interpretable only alongside task-performance and information-access results. If one channel cannot support the common target at a comparable level, the study must report that limitation and revise the task or channel design before making representational claims.

Equal byte count, scalar count, or sample count is not by itself proof of equal information.

## 7. Training/evaluation split and leakage controls

Split by complete environment episodes and seeds, not by randomly splitting adjacent time points from the same trajectory. Adjacent states are temporally dependent.

The evaluator retains:
- full latent states;
- exact interaction matrices and masses;
- channel-generation parameters;
- common target values;
- episode and seed metadata.

Learners receive only their channel observations and the declared common prediction targets during training.

No training input may contain:
- hidden component positions or velocities beyond the channel output;
- exact interaction weights or masses;
- evaluator-only identifiers or latent-to-channel maps;
- future target values;
- held-out episode labels.

All identifier permutations and initialization seeds must be independent. Tests must verify that changing hidden component ordering does not create systematic initialization correspondence.

## 8. Stage 0 validation requirements

Before training the two experimental learners, implement the simulator and observation generators and verify:

1. **Determinism:** same configuration and seed reproduce identical latent trajectories and observations.
2. **State validity:** positions remain in the periodic domain; all values are finite; masses are positive.
3. **Symmetry:** interaction matrix is symmetric with zero diagonal.
4. **Channel integrity:** S records decode to the intended quantized state and coarse edge labels; P fields match the published equations.
5. **No identity leakage:** episode-local ID permutations are independent of latent ordering and initialization.
6. **Split integrity:** no episode appears in more than one data split.
7. **Target consistency:** both channels are paired with exactly the same evaluator-generated target for each episode and time index.
8. **Information diagnostics:** baseline predictors establish whether each channel supports the common prediction task.

## 9. Open decisions before a confirmatory protocol

The following are not yet frozen:
- final distributions and bounds for initial conditions, masses, and edge weights;
- exact graph density and signed-weight thresholds;
- velocity clipping bounds;
- training history length and forecast loss;
- final episode counts and seed schedule;
- model architecture and parameter budget;
- information-budget matching procedure;
- primary representation metric and statistical model.

These choices must be made using pilot diagnostics and documented before confirmatory runs. Do not optimize them on confirmatory outcomes.

## 10. Interpretation boundary

A difference between S and P learners could be caused by identity access, quantization, aggregate sensing, channel dimensionality, or information sufficiency—not by a civilizational difference. The first study estimates the effect of these explicitly defined observation regimes as a bundle. Follow-up ablations must isolate individual channel properties.

If both agents learn similar representations or achieve similar predictions, that is a legitimate result. The environment and metrics must not be tuned to force divergence.

## 11. Current status and next implementation step

The deterministic latent dynamics, common evaluator target generator, S-channel, and revised nonlinear P-channel are implemented in `experiments/code/`. The revised P-channel uses a 6×6 sensor grid, nonlinear response functions, and a rotated flow basis; it does not emit evaluator-target coordinates verbatim. An inverse-transform calibration baseline is implemented to check that the channel preserves sufficient information at baseline settings.

The revised test suite (56 passed, including a record-order identity-leakage test) and channel diagnostic completed successfully in CI. The calibration results are recorded in `experiments/CCRH-002-channel-calibration-2027-01-02.md`. This verifies the baseline inverse sensor transform only; it does not establish general channel sufficiency or information equivalence. The remaining Stage 0 work is to inspect the revised held-out diagnostic, conduct channel-sufficiency and leakage checks, freeze the task/performance matching criteria, and document the statistical plan.

No experimental learner or representation comparison has been implemented. No confirmatory experiment should begin until these checks pass and the remaining open decisions are documented.
