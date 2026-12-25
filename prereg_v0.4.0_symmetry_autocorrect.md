# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)

# Preregistration v0.4.0 — D2 symmetry auto-correct, gated (frozen before code)

Classical toy only. No claim about nature, brains, consciousness, CERN.
Question: can D2 mirror auto-correction fix epsilon observer noise,
under the hard gate, without harming asymmetric truth?

Setup: 16x16 state. Symmetric clean target built from an 8x8 tile
mirrored left-right and up-down (D2). Initial state = clean + damage
noise 0.30. Observer reading = state + sigma noise, sigma in
{0, 0.3, 0.6, 1.0, 2.0}. D2 correction = mean of reading and its
LR, UD, and 180-degree mirrors (4 copies). Feedback arm moves state
alpha=0.5 toward corrected reading, mean-abs drift capped 0.10,
only on PASS_DIAGNOSTIC (trusted key + residual <= 1.0).
Diagnostics never hard-refuse; only the key hard-refuses.
n=64/arm, seed sets A 25126000+i, B 25126100+i.

Hypotheses (bars frozen):
- H1 read-only observer state diff exactly 0.0, all sigma, both sets.
- H2 at sigma=1.0, D2 corrected reading MSE-to-clean < raw reading
  MSE x 0.5, and sign accuracy >= raw + 0.03, both sets.
- H3 MSE ratio D2/raw in [0.15, 0.40] at sigma in {0.6, 1.0, 2.0}
  (theory ~0.25 variance cut from 4 mirror copies), both sets.
- H4 untrusted (no key) feedback hard-refused 100%, drift 0.0,
  all sigma; honest hard-refuse 0.0, all sigma.
- H5 scope limit: on an asymmetric clean target, D2 correction
  MSE-to-clean > raw reading MSE at sigma=0.3 (symmetry bias hurts
  when truth is not symmetric), both sets.
- H6 sham mirror (average with 3 fixed random permutations) MSE
  > D2 MSE x 2 at sigma=1.0, both sets.
- H7 gated feedback at sigma=0.6: drift in (0, 0.10] and
  MSE-to-clean after < before, both sets.
- H8 seed set B replicates H2 and H4.

Kill criteria:
- K8: if H5 fails (D2 helps asymmetric too), suspect leakage/bug;
  audit before any claim.
- K9: if untrusted drift > 0 anywhere, gate design retired.
Disclosed tautology: D2-corrected symmetry error is 0 by
construction; it is reported, never scored. Value claim rests on
MSE/accuracy vs clean, asymmetric control, and sham control.
