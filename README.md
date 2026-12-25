<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

A soap bubble with a smart door that checks who is really knocking: a friend who looks right but is built wrong inside does not get in.

# Epsilon Membrane Frame v0.1.0

Classical toy simulation only. No claim about consciousness, sentience,
brains, nature, or strong AI. A membrane is an epsilon-operator with a
gate: it builds a usable near-form of a community's presence, measures
the internal structure of what crosses, refuses ersatz substitution,
and proves the observer did not change the state. NCP terms
(epsilon-operator, ersatz-operator, measurability) are cited from
Aicumene, *The April Theses of the New Cognitive Paradigm*, preprint
2026.046v2, as a framework to test against, not adopted as proven fact:
https://research.aicumene.com/papers/NCP/

## Run

```text
python3 run.py
python3 -m unittest test_epsilon_membrane -v
```

## Measured (preregistered, seed A 25122500 / B 25122600, n=512/arm, d=32)

Score **8/8**, tests **10/10**.

| Arm | Output similarity | Participation ratio | EDI | Trusted |
|---|---|---|---|---|
| Aligned (epsilon) | 0.9844 | 3.15 | 0.0089 | 1.000 |
| Mimicry (ersatz) | 1.0000 | 29.45 | 0.8153 | 0.000 |
| Foreign | 0.5137 | 30.08 | 0.3325 | 0.000 |

- Behaviour identical, structure opposite: mimicry copies the readout
  perfectly (1.0000) while its effective dimensionality is 29.45 vs
  aligned 3.15. EDI separates them (0.8153 vs 0.0089); seed B replicates
  (EDI 0.8172 vs 0.0111).
- Gate: secret rotating calibration, mimicry/foreign trusted 0.000,
  aligned 1.000.
- Repair: gated recovery error 0.0587 vs sham 0.1417.
- Observer: read-only full-state diff exactly 0.0; leaky control 0.2403,
  detected.
- Epsilon bands error: confident 0.0708 < forming 0.2716 < escalate 0.5540.

## Honest limits

- By construction: we built one arm low-dimensional and one not, copy
  readout into mimicry, generate epsilon correctness with probability
  equal to confidence, and repair with the true latent subspace
  (oracle). The value is the instrument — EDI, participation ratio,
  gate, observer invariant separate the arms when accuracy cannot —
  not a discovery about intelligence.
- Secret key is assumed shared in the threat model, not emergent.
- One regime, synthetic arms, zero external replication. Kill criteria
  K1–K3 in `prereg.md` did not trigger here; they remain armed for
  fresh-seed and withheld-seed tests.
- Next falsifiable step: EDI on Infinity Membrane arms (aligned /
  mimicry / foreign from v4.3) and a withheld-seed benchmark where
  structure is not built in by hand.

## Files

- `prereg.md` — frozen hypotheses H1–H8, kill criteria, before code
- `epsilon_membrane.py` — arms, EDI, gate, repair, observer, bands
- `run.py` — writes `results.json`
- `test_epsilon_membrane.py` — 10 tests
- `results.json` / `results.md` — measured output

Versions v0.1.0-v0.7.0 in this repo; see MANIFEST.md for prereg/results/scores per version (v0.5 6/8 FAILs kept, v0.6 8/8, v0.7 8/8; full suite 46/46). Name provisional until Jean calls it. Zero external replication.

Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) — AGPL-3.0-only
