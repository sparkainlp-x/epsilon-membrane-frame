<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Epsilon v0.6.0 — compositional attacks

A mirror can erase a crooked payload. It cannot tell a straight
payload from the truth. Only the key can.

**Score: 8/8 preregistered, tests 40/40** (5 new). n=64/arm,
seeds A 25128000+i / B 25128100+i. Local only, nothing pushed.
Classical toy; payloads by construction; zero external replication.

## Measured (seed A, B replicates)
- Asymmetric trojan beta=1.0, sigma=0.3: raw payload projection
  1.0085, D2-corrected **0.0000** — erased exactly (antisymmetric
  subspace is D2's null space). Tightened selector quarantines
  100% at beta 0.6 and 1.0; v0.4 residual rule passes 100%.
  Small beta=0.3 straddles: tightened passes 93.8% (A) / 98.4% (B),
  but corrected projection is still 0.0 and state gain ~0.001 —
  bypass without payload is harmless in this harness.
- Symmetric trojan: corrected projection = beta (0.5871 at
  beta=0.6, 0.9871 at beta=1.0), residual identical to honest
  (0.2942), tightened pass **100%** at every beta. Geometry is
  blind to wrong-but-symmetric content. State payload gain
  +0.1113 at beta=0.6 trusted — repair writes the payload in,
  budget-bounded (drift 0.10).
- Authority: untrusted symmetric trojan hard-refused 100%,
  drift exactly 0.0, state gain 0.0. K14 not triggered.
  K13 not triggered (geometry did not catch sym trojan).
- Honest: tightened pass 100% at sigma 0.3/1.0/2.0 (selector
  assumes sigma known); v0.4 residual rule quarantines honest
  sigma=2.0 100% (residual 1.401 > tau 1.0) — the two rules
  disagree exactly where noise, not malice, is the cause.

## Adjudication of the synthesis
Right: geometry routes/denoises only inside a verified symmetry
class; authority outside geometry; dual misspecification;
duplicate PDF trap; replication is bottleneck.
Already done before synthesis arrived: alpha crossover + matched
read-cost + quarantine handoff = v0.5.0 (6/8, H3/H5 kept).
New here: compositional intersection. Result sharpens law:
**symmetry class is necessary, not sufficient — content inside
the class still needs key/consent/reference authority.**
Dedupe: workspace holds one v0.4 PDF (sha256 in MANIFEST.md);
Symmetry_2 was an upload copy, count v0.4 once.

Next falsifiable: reference-content check (trusted template
distance) vs sym trojan, with honest-reference-shift false
quarantine sweep; repeated-step payload accumulation;
external withheld-seed replication before any stronger claim.

Run: `python3 compositional_v06.py`
