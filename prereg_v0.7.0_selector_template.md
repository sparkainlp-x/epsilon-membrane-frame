<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Prereg v0.7.0 — selector sigma+hysteresis, repeated step, trusted template
Frozen 2026-12-25 before code. Classical toy only. No push in this run.
Seeds A 25129000+i B 25129100+i, n=64/arm unless stated.

## Arms
1. Sigma estimation: paired independent readings, sigma in {0.3,1.0,2.0},
   alpha in {0,0.5,1.0}. Estimator var(diff)/2.
2. Selector with estimated sigma (not oracle) at alpha {0,0.2,0.5,0.9,1.0},
   sigma {0.3,1.0}. Compare oracle-sigma selector MSE.
3. Hysteresis sequence: 20 steps/subject, alpha alternating 0.1/0.3 at
   sigma=1.0 (near crossover 0.18), fresh noise each step, same clean
   family per step alpha. No-hysteresis vs hysteresis margin 0.5*threshold,
   state = previous choice in band, initial raw. Count switches, mean MSE.
4. Repeated step: symmetric trojan beta=0.6, sigma=0.3, 20 repair steps,
   per-step drift budget 0.10, alpha_step 0.5, fresh reading each step,
   tightened selector pass. Arms: trusted pass, untrusted hard-refuse,
   trusted+template quarantine. Measure payload projection gain, MSE to S.
   Also honest repeated repair (beta=0).
5. Trusted template: distance d=mean((d2(reading)-template)^2).
   Template = true S; honest sigma0.3; sym trojan beta {0.3,0.6,1.0};
   honest reference shift: template = rms-normalized blend
   sqrt(1-g^2)S+g*S_other, g in {0.1,0.3,0.5,0.8}. Threshold tau=0.35
   frozen. Pass if d<=tau else QUARANTINE (never hard-refuse; key separate).

## Hypotheses (bars frozen)
H1 sigma_est relative error mean |est-true|/true <0.15 all sigma, both sets.
H2 est-sigma selector MSE <= oracle selector MSE +0.03 all alpha/sigma, both.
H3 hysteresis switches <=0.6 * no-hysteresis switches, both sets.
H4 hysteresis MSE <= no-hysteresis MSE +0.03, both sets.
H5 repeated trusted trojan gain after 20 steps > single-step gain +0.05
   and >0.25 total; untrusted gain exactly 0.0; both sets.
H6 template: honest pass >=0.90, trojan beta0.6 quarantine >=0.90,
   beta1.0 quarantine >=0.90, both sets. (beta0.3 reported, unscored.)
H7 reference shift false-quarantine rises with g: fq(g0.8) > fq(g0.1)+0.3,
   and fq(g0.1) <=0.20, both sets. Authority/reference cost named.
H8 seed B replicates H1,H5,H6 qualitatively; read-only diff 0.0;
   honest repeated repair MSE after 20 <= before.

Kill: K15 if est-sigma selector worse than oracle by >0.10 any cell ->
selector needs oracle sigma, scope down. K16 if template honest pass <0.5
at tau -> template route dead at this tau. K17 if repeated untrusted gain !=0
-> gate leak, stop.
Limits: payload/template/shift by construction; key assumed; template
custody assumed trusted; diagnostics quarantine only; zero external replication.
