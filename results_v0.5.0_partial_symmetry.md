<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Epsilon v0.5.0 — partial symmetry, read cost, quarantine handoff

A mirror helps only when the picture is really mirrored. Now we know
how much mirror is enough, what it costs, and where the door check
was too relaxed.

**Score: 6/8 preregistered hypotheses, tests 35/35** (10 new + 25 prior).
n=64/arm, fresh seeds A 25127000+i / B 25127100+i. Local only.
Two predictions missed their bars and stay in the record (H3, H5).

## 1. Partial-symmetry sweep (alpha = symmetric variance fraction)
Measured crossover alpha* (D2 starts beating raw), theory in brackets:
- sigma=0.3: **0.863 / 0.866** [0.865] — below ~86% symmetric, D2 hurts.
- sigma=1.0: **0.174 / 0.186** [0.1825] — noise makes the mirror pay
  even when the truth is mostly asymmetric.
- sigma=2.0: no crossover in [0,1] — D2 wins on MSE at every alpha
  (bias 1-alpha is small next to noise variance 4).
Endpoints replicate v0.4: alpha=1 sigma1 ratio ~0.24; alpha=0
sigma0.3 D2 MSE 1.044 vs raw 0.182.

Selector (validity check, sigma assumed known): abstains correctly at
low alpha / low sigma and chooses D2 at high alpha, **but H3 missed**:
near the sigma=1.0 crossover (alpha 0.1–0.2) estimator noise makes
selector MSE 1.095–1.125 vs best baseline 1.064–1.091, worse than
the +0.02 bar. Near the boundary, checking costs more than it saves.
Kill K10 not triggered (never worse than *both* baselines by >0.02;
it tracks the worse choice near crossover, bounded).

## 2. Read cost (alpha=1, sigma=1.0, MSE-to-clean)
| reads k | plain average | D2 |
|---|---|---|
| 1 | 1.091 | **0.264** |
| 4 | 0.343 | 0.086 |
| 6 | 0.259 | 0.064 |
| 16 | 0.154 | 0.039 |
D2 with **1 read beats plain averaging of 4 reads**; plain needs
**6 reads** to beat D2-1-read. Reason: repeated reads share the same
damage (0.09 floor plain can never average away); D2 mirrors average
damage too. Symmetry buys sample efficiency only when alpha is high
enough (section 1) — the two results must be read together.

## 3. Quarantine-to-gate handoff
- **v0.4 residual rule is too relaxed**: trusted asymmetric input
  (alpha=0, sigma0.3, residual 0.850 < tau 1.0) passes **100%** into
  the D2 repair path, both seed sets. Shifted-by-1px trusted input
  also passes 100% (residual 0.644).
- **H5 prediction missed, kept**: feedback did *not* measurably worsen
  state MSE (0.0908→0.0909 A, 0.0902→0.0894 B). The drift budget
  (0.10) contains the corruption in this regime. Pass-through is real;
  damage is budget-bounded here, not proven safe in general.
- **Tightened validity check works**: selector quarantines trusted
  asymmetric **100%** (bar >=90%), honest alpha=1 passes 100% at
  sigma 0.3 and 1.0 (K12 not triggered). Diagnostics quarantine only.
- Untrusted asymmetric and shifted: hard-refused 100%, drift exactly
  0.0 (K11 not triggered). Read-only diff 0.0.

## Honest limits
Classical toy; alpha and the asymmetric projection are by
construction; selector assumes sigma known (estimating it is v0.3
adaptive denoise, not retested here); key assumed; damage 0.30 fixed;
seed sets A/B are local runs, not external replication. v0.4.0/v0.5.0
are gated test harnesses — K1/K2 are not "solved" in general.
Next falsifiable: selector with estimated sigma + hysteresis band
near crossover; handoff with larger drift budget / repeated steps
(does contained corruption accumulate?); external withheld-seed run.

Run: `python3 partial_symmetry_v05.py`
