<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Epsilon v0.4.0 — D2 symmetry auto-correct, gated

A mirror that cleans the picture, but only when the door key says yes.

**Score: 8/8 preregistered hypotheses, tests 25/25** (5 new + 20 prior).
n=64/arm, seeds A 25126000+i / B 25126100+i. Local only, nothing pushed.

| sigma | raw MSE | D2 MSE | ratio | acc raw→D2 | sham MSE | pass/quar | state MSE before→after |
|---|---|---|---|---|---|---|---|
| 0.0 | 0.0881 | 0.0220 | 0.250 | 0.9063→0.9536 | 0.7690 | 1.00/0.00 | 0.0881→0.0397 |
| 0.3 | 0.1779 | 0.0450 | 0.253 | 0.8702→0.9353 | 0.7892 | 1.00/0.00 | 0.0881→0.0483 |
| 0.6 | 0.4492 | 0.1148 | 0.256 | 0.8080→0.8992 | 0.8556 | 1.00/0.00 | 0.0881→0.0621 |
| 1.0 | 1.0935 | 0.2804 | 0.256 | 0.7399→0.8464 | 1.0162 | 1.00/0.00 | 0.0881→0.0744 |
| 2.0 | 4.1166 | 1.0580 | 0.257 | 0.6484→0.7478 | 1.7777 | 0.00/1.00 | 0.0881→0.0881 |

Seed B replicates (sigma=1.0: 1.0822→0.2744, acc 0.7449→0.8506).

## What it proves (toy scope)
- D2 mirror averaging 4 copies cuts reading MSE to ~1/4 (ratio
  0.250–0.257, theory 0.25) and lifts sign accuracy at every sigma.
- Gated feedback (alpha 0.5, budget 0.10) improves state MSE at
  sigma ≤ 1.0; at sigma=2.0 residual quarantines 100%, drift 0 —
  the router pauses feedback instead of guessing.
- Untrusted: hard-refused 100%, drift exactly 0.0, all sigma.
  Honest hard-refuse 0.0. Read-only diff 0.0.
- Scope limit measured: asymmetric truth at sigma=0.3, D2 MSE
  0.7953 vs raw 0.1779 — symmetry correction destroys asymmetric
  signal. It is a prior, not a universal cleaner.
- Sham mirror MSE 1.0162 at sigma=1.0 vs D2 0.2804: the gain is
  the true mirror structure, not averaging alone.

## Honest limits
Classical toy; symmetric target by construction; D2 symmetry error
0.0 is tautological and unscored; key assumed; damage 0.30 fixed;
diagnostics quarantine only, never hard-refuse; zero external
replication. Next falsifiable: partial-symmetry sweep (how much
asymmetry before D2 net-hurts at each sigma) + D2 vs adaptive
denoise reads-cost comparison.

Run: `python3 symmetry_autocorrect_v04.py`
