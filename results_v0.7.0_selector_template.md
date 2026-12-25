<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Epsilon v0.7.0 results — selector sigma+hysteresis, repeated step, trusted template
Score **8/8** preregistered, kills {'K15_selector_needs_oracle': False, 'K16_template_dead': False, 'K17_gate_leak': False}, tests 46/46 total suite. Local only, not pushed. Classical toy.

- Sigma estimated from paired reads: rel err 0.0356 (A) / 0.0361 (B) at sigma=1; selector est-sigma MSE within oracle+0.03 every cell (worst A s1 a0: 1.1274 vs oracle 1.1232). Oracle sigma no longer needed in-regime.
- Hysteresis near crossover: switches 11.625 -> 0.3594 per 20 steps (B 11.0156->0.3438), MSE cost 1.0635->1.0853 (within +0.03 bar). Stability bought cheap, not free.
- Repeated step: trusted sym trojan beta0.6 gain step1 0.1118 -> step20 0.6005 (full payload, MSE to S 0.3882); per-step budget does NOT contain accumulation. Untrusted gain exactly 0.0. Template arm gain20 0.1028 (reduced, not zero: early passes leak).
- Honest repeated repair MSE 0.0906->0.0305.
- Trusted template tau=0.35: honest pass 1.0, trojan b0.6 quarantine 0.9219 (B 0.9688), b1.0 1.0; frontier b0.3 passes 1.0 — small payload under template radar.
- Reference shift cost: false-quarantine g0.1 0.0, g0.3 0.0, g0.5 0.1719, g0.8 1.0. Whoever holds template holds authority; stale template refuses honest.
Limits: payload/template/shift by construction; key+template custody assumed; diagnostics quarantine only; zero external replication.
Next falsifiable: template tau frontier vs beta curve + template refresh protocol under honest drift; hysteresis margin sweep; external withheld-seed replication of bundle.
