<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results — Noise sent to the observer (Epsilon, CERN style)

Classical toy only. Prereg frozen before code:
`prereg_noise_observer.md`. Seed sets A 25124000+i,
B 25124100+i, n = 64/arm, sigma in {0, 0.1, 0.3, 0.6, 1.0, 2.0}.
Score **8/8**, tests 15/15 (5 new + 10 existing). Local only,
nothing pushed.

## Answer in one line

Sending noise to a read-only observer changes the reading,
never the state: state diff exactly 0.0 at every sigma, true
output identical, estimated output degrades, 16-read averaging
recovers most of it, and feeding the same noise back (leaky)
is detected by state diff.

## Sigma sweep, read-only arm (seed set A; B replicates)

| sigma | true out | est out | denoised est | est PR | est EDI | reading MSE | state diff |
|---|---|---|---|---|---|---|---|
| 0.0 | 0.9838 | 0.9838 | 0.9838 | 3.13 | 0.0074 | 0.0000 | 0.0 |
| 0.1 | 0.9838 | 0.9652 | 0.9820 | 3.73 | 0.0761 | 0.0100 | 0.0 |
| 0.3 | 0.9838 | 0.9063 | 0.9718 | 9.13 | 0.4136 | 0.0902 | 0.0 |
| 0.6 | 0.9838 | 0.8279 | 0.9509 | 21.78 | 0.5869 | 0.3610 | 0.0 |
| 1.0 | 0.9838 | 0.7495 | 0.9228 | 28.22 | 0.5584 | 1.0027 | 0.0 |
| 2.0 | 0.9838 | 0.6477 | 0.8543 | 29.93 | 0.4665 | 4.0109 | 0.0 |

Seed set B: true 0.9846 all sigma; est 0.9846 -> 0.7485 at
sigma 1.0 -> 0.6469 at 2.0; denoised 0.9242 at sigma 1.0;
est EDI 0.0084 -> 0.5575 at sigma 1.0; MSE 0.9997 at sigma 1.0;
state diff 0.0 everywhere.

## Controls

- Leaky (same noise fed back): state diff 0.0799 / 0.2396 /
  0.4792 / 0.7987 / 1.5974 at sigma 0.1 / 0.3 / 0.6 / 1.0 / 2.0
  (A; B near-identical). Leaky true output equals readonly
  estimated output exactly, because it is the same noise added
  to the same state — detection rests on state diff, disclosed.
- Sham (pure noise reading): estimated output 0.4980 (A),
  0.4969 (B), chance. Identical across sigma > 0 because sign
  is scale-invariant; sham at sigma 0 is degenerate zero.

## Honest limits

- Read-only diff 0.0 by construction (separate RNG, no write
  path); value is paired test + leaky control that can fail.
- Estimated EDI inflates on honest data (0.0074 -> 0.5869 peak
  at sigma 0.6, then declines as output falls — same saturation
  as v0.2.0 A3). Noise makes honest look ersatz to EDI:
  diagnostics must never gate (K1/K2 confirmed again).
- Denoise assumes 16 independent readings of an unchanged
  state (effective sigma/4); a changing state would blur.
- Zero external replication.

Run: `python3 noise_observer.py` /
`python3 -m unittest test_noise_observer -v`
