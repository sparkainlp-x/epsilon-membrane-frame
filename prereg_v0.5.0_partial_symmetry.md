# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)

# Preregistration v0.5.0 — partial symmetry, read cost, quarantine handoff (frozen before code)

Classical toy only. No claim about nature, brains, consciousness, CERN.
Audit follow-up to v0.4.0 (gated D2 symmetry auto-correct). v0.4.0 is a
test harness, not a claim that K1/K2 are solved in general.

Setup: 16x16. Clean = sqrt(alpha)*S + sqrt(1-alpha)*A, alpha in
{0,0.1,...,1.0} = symmetric variance fraction. S = D2-symmetric unit-
variance field; A = unit-variance field with D2 component projected out
(d2(A)=0). State = clean + damage 0.30. Reading = state + sigma noise,
sigma in {0.3,1.0,2.0} (partial sweep), sigma=1.0 (read cost).
n=64/arm, fresh seed sets A 25127000+i, B 25127100+i.
Theory: raw MSE = 0.09+sigma^2; D2 MSE = (1-alpha)+(0.09+sigma^2)/4.
Crossover alpha* = 1 - 0.75*(0.09+sigma^2): sigma0.3 -> 0.865,
sigma1.0 -> 0.1825, sigma2.0 -> below 0 (D2 always wins on MSE).

Selector (symmetry-validity check, sigma assumed known, disclosed):
asym_hat = mean((reading-d2(reading))^2) - 0.75*(0.09+sigma^2);
choose D2 iff asym_hat < 0.75*(0.09+sigma^2), else abstain (raw / no
feedback). Diagnostics never hard-refuse; only the key hard-refuses.

Hypotheses (bars frozen):
- H1 measured crossover alpha (linear interp of D2-raw MSE sign) within
  +/-0.15 of theory at sigma 0.3 and 1.0, both sets; crossover
  decreases as sigma grows.
- H2 endpoints replicate v0.4 scope: alpha=1 sigma1 D2/raw ratio in
  [0.15,0.40]; alpha=0 sigma0.3 D2 MSE > raw MSE, both sets.
- H3 selector MSE <= min(always-D2, never-D2) + 0.02 at every alpha,
  sigma in {0.3,1.0}, both sets; and selector < always-D2 at
  alpha=0 sigma0.3, selector < never-D2 at alpha=1 sigma1.0.
- H4 read cost at alpha=1 sigma1.0: D2 with 1 read MSE < plain average
  of 4 reads MSE; plain averaging needs >=6 reads to beat D2-1-read.
  (Plain k-read MSE = 0.09+sigma^2/k: repeated reads cannot average
  away the shared damage; D2 mirrors can.)
- H5 quarantine handoff audit, current v0.4 rule (residual mean-abs
  <= 1.0): trusted asymmetric input (alpha=0, sigma0.3) pass rate
  > 0.5 AND gated feedback worsens state MSE (after > before), both
  sets. This is a predicted design failure, kept if measured.
- H6 tightened validity check: selector blocks feedback (abstain) in
  >=90% of alpha=0 sigma0.3 runs, while honest alpha=1 sigma<=1.0
  passes >=90%; untrusted (no key, alpha=0 or shifted-by-1px input)
  hard-refused 100%, drift exactly 0.0.
- H7 seed set B replicates H1, H5, H6.
- H8 read-only observer state diff exactly 0.0 everywhere.

Kill criteria:
- K10: selector worse than both baselines by >0.02 anywhere -> retire
  selector design.
- K11: untrusted drift > 0 anywhere -> gate design retired.
- K12: tightened check blocks honest alpha=1 sigma<=1.0 in >10% ->
  threshold retired (diagnostics must not refuse honest cohorts).
Disclosed: sigma known to selector (oracle-ish; estimating sigma from
paired reads is v0.3 adaptive denoise, not retested here); alpha grid
and A-projection are by construction; zero external replication.
