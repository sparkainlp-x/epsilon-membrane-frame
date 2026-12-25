# Epsilon Membrane v0.2.0 — External Replication Protocol

A soap bubble with a smart door that checks who is really knocking — and
publishes the times the check was fooled.

**Scope:** classical toy simulation / diagnostic audit. No claim about
consciousness, sentience, brains, quantum hardware, AGI, or nature.
**Licence:** AGPL-3.0-only. **Needs:** Python 3.10+, numpy only
(no scipy / scikit-learn). **Runtime:** seconds on CPU.
**Status:** local bundle, not yet pushed; no public repo/tag is claimed here.
When Jean publishes it, clone that repo; until then run from the supplied folder.

## Verify (withheld seeds, no tuning)
```bash
cd epsilon-membrane-frame
python3 adversarial_v02.py --seed-base 99100000 --n-seeds 64 --out results_external.json
python3 verify_schema.py results_external.json
python3 -m unittest test_epsilon_membrane -v
```
Use any `--seed-base` except the original 25122700. Do not retune thresholds.

## What must reproduce
1. **K1:** low-dim wrong-subspace ersatz EDI < 0.2 (scalar EDI blind).
2. **K2:** honest noisy EDI > 0.5 at sigma 0.5 and 1.0 (diagnostics must not gate).
3. EDI2 separates low-dim ersatz; PCA repair recovers >98% of oracle gain
   (trusted aligned training samples assumed — provenance not proven).
4. Read-only observer diff exactly 0.0; closed-loop feedback drifts.

## Acceptance ranges (n=64 fresh seeds)
| Metric | Original 25122700 | Withheld 99100000 (measured) | Accept |
|---|---|---|---|
| Aligned EDI | 0.0080 | 0.0073 | [0.002, 0.025] |
| Low-dim ersatz EDI | 0.0814 | 0.0832 | < 0.200 |
| Low-dim ersatz EDI2 | 0.6936 | 0.6928 | [0.550, 0.850] |
| Honest noisy EDI sigma=0.5 | 0.5633 | 0.5691 | > 0.450 |
| PCA repair / oracle gain | 99.98% | (see JSON) | >= 98% |
| Gate false-accept, leak p=0 | 0.0000 | 0.0000 | == 0 (10,000 trials) |
| Score | 5/8 predictions | 5/8 predictions | report as-is |

## Report template (keep PASS and FAIL unedited)
Runner / OS / Python / numpy / CPU: <fill> · seed-base: <int != 25122700> ·
runtime s: <fill> · status: REPLICATED | PARTIAL_DIVERGENCE | FAILED ·
out-of-range fields + raw JSON attached. A FAIL with artifacts is a valid result.
