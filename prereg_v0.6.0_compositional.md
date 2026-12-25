<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Prereg v0.6.0 — compositional attacks (frozen before code, 2026-12-25)

Classical toy only. No consciousness/nature/quantum claim. Local only.

Question: intersection of v0.2 (ersatz evasion) and v0.4/v0.5
(symmetry repair). Can a payload hide inside a symmetric envelope,
and can inputs straddle the quarantine threshold into repair?

Arms (n=64/arm, seeds A 25128000+i / B 25128100+i, damage 0.30):
- asym_trojan: clean symmetric S (RMS1) + beta*A, A asymmetric
  (A-d2(A), RMS1), beta in {0.3,0.6,1.0}, sigma=0.3, trusted.
- sym_trojan: S + beta*P, P symmetric (RMS1, independent tile),
  beta in {0.3,0.6,1.0}, sigma=0.3, trusted and untrusted.
- honest: S only, sigma in {0.3,1.0,2.0}, trusted.
Decisions compared: v0.4 residual rule (tau=1.0 mean-abs) and
v0.5 tightened selector (sigma assumed known). Feedback alpha=0.5,
budget=0.10, only on PASS_DIAGNOSTIC. Payload projection =
mean(field * payload_unit_rms). State payload gain = projection
change after feedback.

Hypotheses:
- H1 asym payload erased by D2: corrected projection <0.25*beta
  at beta=1.0, both seed sets, while raw projection >0.75*beta.
- H2 sym payload survives geometry: corrected projection >0.75*beta
  at beta=0.6 and tightened pass rate >=0.90, both sets.
- H3 authority stops sym trojan: untrusted hard-refuse=1.0 and
  state drift exactly 0.0 at beta=1.0, both sets.
- H4 tightened quarantines asym trojan: quarantine >=0.90 at
  beta=1.0 sigma=0.3, and v0.4 rule pass rate > tightened pass rate.
- H5 bypass frontier asymmetric < symmetric: tightened pass rate
  asym beta=1.0 < sym beta=1.0 pass rate - 0.5, both sets.
- H6 honest not quarantined by tightened at sigma 0.3/1.0:
  pass >=0.90 both sets (diagnostics must not refuse honest).
- H7 state contamination only via trusted sym trojan: state payload
  gain >0.03 trusted beta=0.6; exactly 0.0 untrusted.
- H8 seed B replicates H2+H3.

Kill criteria:
- K13: if sym trojan is quarantined >=0.90 by tightened selector,
  geometry-alone claim revives — report, do not bury.
- K14: any untrusted drift >0 kills gate claim in this harness.

Limits expected: payloads by construction; key assumed; selector
sigma known; one regime; zero external replication.
