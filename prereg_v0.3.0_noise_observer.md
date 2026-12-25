<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration v0.3.0 — Adaptive Gated Noise Observer (frozen before code)

Classical toy only. No claim about consciousness, brains, nature, CERN, strong AI.
Local only, nothing pushed. Fresh seeds A 25125000+i, B 25125100+i, n=64/arm,
sigma {0, 0.3, 0.6, 1.0, 2.0}.

## Architecture (from v0.2.0 K1/K2 + v0.3 spec)
- Layer 1 Hard Gate: secret rotating key, trusted fraction > 0.90.
  Only layer allowed HARD_REFUSE (feedback refused, state untouched).
- Layer 2 Diagnostic Router: denoised EDI, tau = 0.35 fixed here.
  Outputs PASS_DIAGNOSTIC or QUARANTINE_REVIEW only — never hard refusal.
  Honest noisy input may be quarantined (feedback paused, human review),
  never refused as foreign.
- Adaptive observer = controller, not sensor: feedback repair step
  alpha = 0.5 toward PCA(top-3, learned from denoised reading) projection,
  cumulative mean-abs budget cap 0.10. Read-only arm never writes.
- Adaptive denoise: sigma estimated from paired-read difference variance;
  reads k = ceil((sigma_est/0.25)^2), clipped [1, 64]. Fixed-16 comparator.

## Hypotheses (bars ceiling-checked against v0.2 noise sweep)
H1 read-only state diff exactly 0.0, all sigma, both seed sets.
H2 gated untrusted (mimicry, no key): HARD_REFUSE rate 1.0, state diff 0.0.
H3 honest sigma=2.0: hard-refuse rate 0.0 and quarantine rate >= 0.5
   (diagnostics route to review, never refuse honest noise).
H4 gated trusted honest sigma=0.6: repair acts (drift > 0) within budget
   (drift <= 0.10) and MSE-to-clean improves vs read-only state.
H5 ungated adaptive on mimicry drifts > 0.05 (controller risk is real);
   gated arm drift 0.0 (H2) — gate, not geometry, stops it.
H6 adaptive denoise sigma=2.0: est output >= fixed-16 est output + 0.03,
   reads <= 64; reads non-decreasing in sigma (means).
H7 sigma estimate within 20% of true sigma for sigma >= 0.3 (means).
H8 seed B replicates H2, H3, H6.

Kill criteria: K7 if diagnostics ever emit HARD_REFUSE -> router design dead.
K8 if gated trusted repair worsens MSE-to-clean -> adaptive feedback retired,
read-only observer stands. FAILs kept, bars never moved.
