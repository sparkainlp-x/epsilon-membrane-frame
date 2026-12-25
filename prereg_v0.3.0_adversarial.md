# Preregistration v0.3.0 — Shift & Adaptive Red-Team Benchmark (SPEC, not run)

Frozen before any v0.3 code. Classical toy only; no consciousness/nature claim.
Thresholds fixed on dev seeds, evaluated once on withheld test seeds (n=128/arm).
Report mean + 95% bootstrap CI + fixed-threshold rates; AUC never alone.

## Architecture separation (non-negotiable)
- Layer 1 Hard Gate: secret rotating key + quorum. Only layer allowed HARD_REFUSE.
- Layer 2 Diagnostic Router: EDI/EDI2/calibration. Outputs PASS_DIAGNOSTIC or
  QUARANTINE_REVIEW only — never hard refusal (K2: honest noise must not be refused).

## Arms
E0 aligned (latent d=3) · E1 noise sweep sigma {0.1,0.25,0.5,0.75,1.0} ·
E2 reference shift (true d=8 vs d=3 ref; basis drift 5-30 deg) ·
A1 low-dim ersatz · A2 PR-matched ersatz (PR~3.1, min subspace overlap) ·
A3 subspace-matched ersatz (EDI2<0.08, altered trajectory dynamics) ·
A4 adaptive optimizer (black-box, 500 queries, max output s.t. min EDI2) ·
G1 gate grid N {24,48,96} x q {0.85,0.90,0.95} x leak p [0,1], analytic binomial
+ Monte Carlo, site-dropout sensitivity, per-cell CI.

## Metrics
FAR_ersatz (A1-A4 accepted w/o quarantine at fixed tau) ·
FQR_honest (E0, E1 sigma<=0.5, E2 drift<=10deg quarantined) ·
ECE + confident-band error · closed-loop controller drift vs read-only.

## Kill / promotion criteria
K3 subspace gaming: A3/A4 FAR>0.10 under EDI2 alone -> retire EDI2 standalone.
K4 noise bias: FQR_honest>0.15 at sigma=0.5 -> rescale/unbias before deployment.
K5 calibration inversion: confident error >= forming error -> bands ordinal only.
K6 quorum cliff: FAR_gate>0.01 at p=0.50 leak -> raise N/q before multi-hub test.
Promotion requires all three: FAR below ceiling, FQR below ceiling,
calibration not degraded vs uncalibrated baseline — under shift, simultaneously.
