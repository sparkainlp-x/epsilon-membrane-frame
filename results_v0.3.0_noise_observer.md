# Epsilon Noise Observer v0.3.0 — Adaptive, Gated

A soap bubble with a smart door: the helper may look, may clean its glasses, and may only touch when the key says yes.

Classical toy only. No claim about consciousness, brains, nature, or CERN. Local only, nothing pushed. Prereg frozen before code: `prereg_v0.3.0_noise_observer.md`. Fresh seeds A 25125000+i / B 25125100+i, n=64/arm.

## Upgrade
- Layer 1 Hard Gate (secret rotating key): only HARD_REFUSE.
- Layer 2 Diagnostic Router (denoised EDI, tau=0.35): PASS_DIAGNOSTIC or QUARANTINE_REVIEW only, never hard refusal.
- Adaptive denoise: sigma estimated from paired reads; reads k=ceil((sigma_est/0.25)^2) capped 64.
- Adaptive observer = controller: bounded repair (alpha 0.5, budget 0.10 mean-abs) toward PCA top-3 learned from denoised reading, only on PASS.

## Results seed A (B replicates pattern)
| sigma | reads | est | fixed16 | EDI | pass | quarantine | drift | MSE | untrusted refuse/drift | ungated drift |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 1.0 | 0.9832 | 0.9832 | 0.0069 | 1.0 | 0.0 | 0.0189 | 0.0025->0.0008 | 1.0 / 0.0 | 0.1 |
| 0.3 | 2.0 | 0.9312 | 0.9711 | 0.2694 | 1.0 | 0.0 | 0.032 | 0.0025->0.0019 | 1.0 / 0.0 | 0.1 |
| 0.6 | 6.0 | 0.9185 | 0.9502 | 0.3251 | 0.90625 | 0.09375 | 0.0319 | 0.0025->0.0023 | 1.0 / 0.0 | 0.1 |
| 1.0 | 16.52 | 0.92 | 0.9205 | 0.329 | 0.875 | 0.125 | 0.031 | 0.0025->0.0024 | 1.0 / 0.0 | 0.1 |
| 2.0 | 63.91 | 0.9196 | 0.8537 | 0.3365 | 0.8125 | 0.1875 | 0.0291 | 0.0025->0.0024 | 1.0 / 0.0 | 0.1 |

Score **6/8**, tests 20/20 (10 v0.1 + 5 noise + 5 v0.3).

## Honest FAILs kept — H3, H8
Prereg predicted honest sigma=2.0 quarantine >= 0.5. Measured 0.19 (A), 0.14 (B). Reason: adaptive denoise (64 reads) cleans the reading, denoised EDI 0.337 stays under tau 0.35 — the upgrade removed the symptom the bar expected. Hard-refuse rate for honest noise stayed 0.0 everywhere: diagnostics never refused anyone. Bar not moved; H3/H8 recorded FAIL.

## Trade-off named
Adaptive denoise saves reads at low sigma (1-6 reads) but est output is worse than fixed-16 there (sigma 0.3: 0.9312 vs 0.9711; sigma 0.6: 0.9185 vs 0.9502). At sigma 2.0 it wins: 0.9196 vs 0.8537. Read budget is a dial, not a free lunch.

## What holds
Read-only diff 0.0 all sigma. Untrusted mimicry hard-refused 1.0, drift 0.0, while ungated controller drifts 0.1000 (budget cap) — gate, not geometry, stops it. Gated trusted repair acts within budget and improves MSE-to-clean at every sigma. Sigma estimate exact at means.

Limits: secret key assumed; PCA repair assumes trusted denoised reading; denoise assumes unchanged state across reads; zero external replication.
