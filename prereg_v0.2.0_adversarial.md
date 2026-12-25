# Preregistration — Epsilon Membrane adversarial audit v0.2.0
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
Frozen before implementation, 2026-12-25. Classical toy only. No claim
about consciousness, sentience, brains, nature, strong AI. Purpose:
try to KILL EDI (v0.1.0), not confirm it. FAILs kept, bars not moved.

Fresh seeds: 25122700+i, i=0..63 for per-seed rates; sweep seeds fixed.
d=32, latent=3, n=512 unless swept.

Arms:
- aligned: clean + 0.05 noise (v0.1)
- mimicry_v01: readout copied, high-dim noise (v0.1 ersatz)
- ersatz_lowdim: readout copied + noise confined to a WRONG random
  3-dim subspace (matches PR by construction, wrong structure)
- ersatz_matched: adversary explicitly optimises noise scale to match
  PR_ref while copying readout (Goodhart arm)
- honest_noisy(sigma): aligned + isotropic noise sigma in
  {0.05,0.2,0.5,1.0,2.0} (honest epsilon, degraded structure)
- foreign: isotropic random

Metrics: output similarity, PR, EDI (v0.1), subspace residual
(mean squared distance to true latent subspace, normalised),
EDI2 = output - structural2 where structural2 uses subspace residual
mapped to [0,1] via exp(-residual), AUC separation per metric.

Hypotheses (predictions, bars frozen):
- A1 EDI blind spot: ersatz_lowdim EDI < 0.2 in >=90% seeds
  (i.e. v0.1 EDI FAILS against low-dim ersatz). Predicted TRUE = flaw.
- A2 EDI2 rescue: ersatz_lowdim EDI2 > 0.5 and aligned EDI2 < 0.2
  in >=90% seeds.
- A3 Honest false-positive: honest_noisy sigma=1.0 EDI > 0.5 in
  >=50% seeds (EDI punishes honest noise). Predicted TRUE = flaw.
- A4 Output-only baseline AUC (aligned vs mimicry_v01) <= 0.6;
  EDI AUC >= 0.99; EDI AUC (aligned vs ersatz_lowdim) <= 0.6;
  EDI2 AUC (aligned vs ersatz_lowdim) >= 0.99.
- A5 Sample-size: EDI separation (mimicry-aligned) at n=32 is
  < 80% of separation at n=512 (estimator fragility) OR not; report.
- A6 Learned repair: PCA subspace estimated from 512 aligned samples
  recovers >=80% of oracle repair gain vs sham. (De-oracles v0.1 H4.)
- A7 Gate partial leak: false-accept (agreement>0.9, 48 sites) at
  leaked fraction p=0.5 is 0/10000 trials; at p=0.9 it is >0.01.
- A8 Latent-dim mismatch: if true latent=8 but PR_ref assumed from
  latent=3 reference, aligned EDI > 0.2 (reference dependence).

Kill criteria:
- K1: A1 true -> EDI v0.1 alone is NOT an ersatz detector; must pair
  with subspace/trajectory metric or retire claim.
- K2: A3 true -> EDI must never gate alone on noisy honest input;
  refusal needs key/authority, EDI is diagnostic only.
- K3: A6 false -> repair claim stays oracle-only, labelled as such.
