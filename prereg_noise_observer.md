<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration — Noise sent to the observer (Epsilon, CERN style)

Frozen before code, 2026-12-25. Classical toy simulation only.
No claim about consciousness, brains, nature, CERN, or strong AI.
"Observer" = a read channel; "noise" = Gaussian measurement noise.

## Question (Jean, 2026-12-25)

"If we send noise to observer" — what happens? Does the state
change, does only the reading degrade, can denoising recover the
reading, and can a leaky observer (noise fed back into state)
be detected? Same design as cern-portal-membrane/noise_observer.py,
applied to the epsilon-membrane state (aligned arm, 512 x 32).

## Design

- State x: aligned arm of epsilon_membrane.make_arms(seed).
- Observer reading: y = x + sigma * N(0,1), separate RNG stream,
  sigma in {0, 0.1, 0.3, 0.6, 1.0, 2.0}.
- Seed sets A = 25124000+i, B = 25124100+i, n = 64 datasets/arm.
- Arms, paired same seed:
  - none: no observer (paired baseline state).
  - readonly: y computed, state never written.
  - leaky: same noise fed back, x_leaky = x + sigma * noise.
  - sham: y = sigma * noise (pure noise, no state).
- Reading metrics from y: estimated output similarity
  sign(y @ w) vs label, estimated participation ratio (PR),
  estimated EDI (vs clean PR reference), reading MSE mean((y-x)^2).
- Denoise: average of 16 independent noisy readings at the same
  sigma (effective sigma / 4). No oracle subspace used.
- State diff: mean |x_arm - x_none| over all entries, paired.

## Hypotheses (bars frozen)

- H1: readonly state diff exactly 0.0 at every sigma, both sets.
- H2: true output similarity (from state) identical across sigma
  in readonly arm, both sets.
- H3: estimated output similarity degrades >= 0.05 from
  sigma 0 to sigma 1.0, both sets.
- H4: denoised (16-read average) estimated output at sigma 1.0
  recovers >= raw estimate + 0.05, both sets.
- H5: leaky at sigma 1.0: state diff > 0.05 AND true output
  similarity below readonly true output, both sets.
- H6: sham at sigma 1.0: estimated output in [0.47, 0.53],
  both sets. (Sham at sigma 0 is degenerate zero, disclosed.)
- H7: reading MSE at sigma 1.0 within 10% of sigma^2 = 1.0,
  both sets.
- H8: estimated EDI at sigma 1.0 exceeds estimated EDI at
  sigma 0 by >= 0.10 (noise makes honest state look ersatz
  to the diagnostic), both sets.

## Honest limits, stated in advance

- Readonly diff 0.0 is by construction (separate RNG, no write
  path). The value is the paired test plus the leaky control
  proving the test can fail.
- Denoising by repeated reads assumes 16 independent readings
  of an unchanged state; a changing state would blur.
- EDI/PR are diagnostics, never gates (v0.2.0 K1/K2). H8 is
  expected to show noise inflating EDI on honest data.
- Zero external replication. Local only, nothing pushed.
