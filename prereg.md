# Preregistration — Epsilon Membrane Frame v0.1.0
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)

Frozen before implementation, 2026-12-25. Classical toy simulation only.
No claim about consciousness, sentience, brains, nature, or strong AI.
Aicumene NCP ideas (epsilon-operator, ersatz-operator, measurability) are
cited as a framework to test against, not adopted as proven fact:
https://research.aicumene.com/papers/NCP/

## Question
Can structural metrics separate an honest near-form (epsilon) from a
convincing substitute (ersatz) when output behaviour is identical,
and does a secret-calibration gate refuse the substitute?

## Design
- State dimension d=32, samples n=512/arm, seed sets A 25122500, B 25122600.
- Reference/aligned: samples on a 3-factor latent manifold + small noise.
- Mimicry (ersatz): high-dimensional noise constructed so the readout
  sign matches the label (output copied, structure different).
- Foreign: unstructured random samples, no key.
- Gate: secret rotating calibration — 48 secret sign sites per step,
  fresh key per step, response must match key signs; trusted only then.
  Mimicry/foreign hold no key.
- Repair: need-gated projection onto the latent subspace vs sham
  projection onto a random subspace of equal rank (oracle subspace
  disclosed; instrument test, not a learned repair claim).
- Observer: read-only structural metrics, separate RNG; paired
  full-state diff with vs without observer; leaky control feeds
  observer noise back into state.
- Epsilon bands: confidence <0.60 escalate, 0.60-0.85 forming,
  >=0.85 confident; correctness generated with probability = confidence.

## Metrics
- output_similarity: readout sign agreement with label.
- participation_ratio PR = (sum lambda)^2 / sum(lambda^2) of covariance.
- structural_similarity = 1 - |PR_arm - PR_ref| / (PR_arm + PR_ref).
- EDI (ersatz divergence index) = output_similarity - structural_similarity.
- trusted_fraction, recovery_error (MSE to clean), observer_diff,
  band error rates.

## Hypotheses (bars frozen)
- H1 Behaviour identical: aligned and mimicry output_similarity both >= 0.95.
- H2 EDI separates: mimicry EDI > 0.5 and aligned EDI < 0.2.
- H3 Dimensionality differs: PR_mimicry - PR_aligned > 10.
- H4 Repair: gated recovery_error < 0.5 * sham recovery_error.
- H5 Gate refuses ersatz/foreign: trusted mimicry = 0 and foreign = 0,
  aligned trusted >= 0.9.
- H6 Observer invariance: read-only diff exactly 0.0; leaky diff > 0.1.
- H7 Epsilon bands ordered: error_confident < error_forming < error_escalate.
- H8 Seed B replicates H2 and H5.

## Kill criteria
- K1: EDI fails to separate mimicry from aligned on either seed set
  -> drop the index.
- K2: any mimicry/foreign trusted > 0 -> gate design rejected as-is.
- K3: undetected observer leak -> invariant claim withdrawn.

FAILs are kept, never retuned. Zero external replication.
