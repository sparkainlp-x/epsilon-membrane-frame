# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Epsilon noise observer v0.3.0 — adaptive observer, gated.

Classical toy only. No claim about consciousness, brains, nature, CERN.
Layer 1 hard gate (key) is the only HARD_REFUSE. Layer 2 diagnostic
router (denoised EDI, tau=0.35) emits PASS_DIAGNOSTIC or
QUARANTINE_REVIEW only. Adaptive feedback is a controller: bounded
repair step toward a PCA projection learned from the denoised reading.
See prereg_v0.3.0_noise_observer.md (frozen before this code).
"""
import json
import os

import numpy as np

from epsilon_membrane import (gate_trusted, make_arms, output_similarity,
                              participation_ratio)

SIGMAS = [0.0, 0.3, 0.6, 1.0, 2.0]
SEED_SETS = {"A": 25125000, "B": 25125100}
N = 64
TAU_EDI = 0.35
ALPHA = 0.5
BUDGET = 0.10
TARGET_SIGMA_EFF = 0.25
MAX_READS = 64


def router(trusted_frac, denoised_edi):
    """Two-layer decision. Diagnostics never hard-refuse (K7)."""
    if trusted_frac <= 0.90:
        return "HARD_REFUSE"          # Layer 1: key/consent/authority only
    if denoised_edi > TAU_EDI:
        return "QUARANTINE_REVIEW"    # Layer 2: pause feedback, human review
    return "PASS_DIAGNOSTIC"


def _edi(samples, w, label, pr_ref):
    out = output_similarity(samples, w, label)
    pr = participation_ratio(samples)
    structural = 1.0 - abs(pr - pr_ref) / (pr + pr_ref)
    return out, pr, float(out - structural)


def _pca_projection(samples, rank=3):
    cov = np.cov(samples, rowvar=False)
    vals, vecs = np.linalg.eigh(cov)
    basis = vecs[:, np.argsort(vals)[::-1][:rank]]
    return (samples @ basis) @ basis.T


def run_one(seed, sigma, source="aligned", has_key=True, mode="adaptive_gated"):
    """mode: readonly | adaptive_gated | adaptive_ungated."""
    arms = make_arms(seed)
    x = arms[source].copy()
    w, label, clean = arms["w"], arms["label"], arms["clean"]
    pr_ref = participation_ratio(clean)
    rng = np.random.default_rng(seed + 424243)  # observer stream, separate

    # Adaptive denoise: estimate sigma from paired reads, choose k.
    first = x + sigma * rng.normal(size=(2,) + x.shape)
    sigma_est = float(np.sqrt(max(np.var(first[0] - first[1]) / 2.0, 0.0)))
    k = int(np.clip(np.ceil((sigma_est / TARGET_SIGMA_EFF) ** 2), 1, MAX_READS))
    if k > 2:
        extra = x + sigma * rng.normal(size=(k - 2,) + x.shape)
        reads = np.concatenate([first, extra])
    else:
        reads = first[:k]
    denoised = reads.mean(axis=0)
    fixed16 = (x + sigma * rng.normal(size=(16,) + x.shape)).mean(axis=0)

    est_out, _, est_edi = _edi(denoised, w, label, pr_ref)
    fixed_out, _, _ = _edi(fixed16, w, label, pr_ref)
    trusted = gate_trusted(seed, has_key=has_key)
    decision = router(trusted, est_edi)

    x_next = x.copy()
    if mode == "adaptive_ungated" or (
            mode == "adaptive_gated" and decision == "PASS_DIAGNOSTIC"):
        delta = ALPHA * (_pca_projection(denoised) - x)
        drift = float(np.mean(np.abs(delta)))
        if drift > BUDGET:            # cumulative budget cap
            delta *= BUDGET / drift
        x_next = x + delta

    mse = lambda s: float(np.mean((s - clean) ** 2))
    return {
        "decision": decision,
        "trusted": trusted,
        "sigma_est": sigma_est,
        "reads": k,
        "est_output": est_out,
        "fixed16_est_output": fixed_out,
        "denoised_edi": est_edi,
        "state_diff": float(np.mean(np.abs(x_next - x))),
        "mse_before": mse(x),
        "mse_after": mse(x_next),
        "true_output_after": output_similarity(x_next, w, label),
    }


ARMS = {
    "readonly_honest": dict(source="aligned", has_key=True, mode="readonly"),
    "gated_trusted_honest": dict(source="aligned", has_key=True,
                                 mode="adaptive_gated"),
    "gated_untrusted_mimicry": dict(source="mimicry", has_key=False,
                                    mode="adaptive_gated"),
    "ungated_mimicry": dict(source="mimicry", has_key=False,
                            mode="adaptive_ungated"),
}


def sweep(n=N, seed_sets=SEED_SETS):
    out = {}
    for label, base in seed_sets.items():
        out[label] = {}
        for sigma in SIGMAS:
            row = {}
            for arm, kw in ARMS.items():
                runs = [run_one(base + i, sigma, **kw) for i in range(n)]
                row[arm] = {
                    "hard_refuse_rate": float(np.mean(
                        [r["decision"] == "HARD_REFUSE" for r in runs])),
                    "quarantine_rate": float(np.mean(
                        [r["decision"] == "QUARANTINE_REVIEW" for r in runs])),
                    "pass_rate": float(np.mean(
                        [r["decision"] == "PASS_DIAGNOSTIC" for r in runs])),
                    "state_diff": round(float(np.mean(
                        [r["state_diff"] for r in runs])), 4),
                    "sigma_est": round(float(np.mean(
                        [r["sigma_est"] for r in runs])), 4),
                    "reads": round(float(np.mean([r["reads"] for r in runs])), 2),
                    "est_output": round(float(np.mean(
                        [r["est_output"] for r in runs])), 4),
                    "fixed16_est_output": round(float(np.mean(
                        [r["fixed16_est_output"] for r in runs])), 4),
                    "denoised_edi": round(float(np.mean(
                        [r["denoised_edi"] for r in runs])), 4),
                    "mse_before": round(float(np.mean(
                        [r["mse_before"] for r in runs])), 4),
                    "mse_after": round(float(np.mean(
                        [r["mse_after"] for r in runs])), 4),
                }
            out[label][str(sigma)] = row
    return out


def score(res):
    labels = list(res.keys())
    g = lambda l, s, a: res[l][str(s)][a]
    checks = {
        "H1_readonly_diff_0": all(
            g(l, s, "readonly_honest")["state_diff"] == 0.0
            for l in labels for s in SIGMAS),
        "H2_untrusted_hard_refuse_diff_0": all(
            g(l, s, "gated_untrusted_mimicry")["hard_refuse_rate"] == 1.0
            and g(l, s, "gated_untrusted_mimicry")["state_diff"] == 0.0
            for l in labels for s in SIGMAS),
        "H3_honest_noisy_quarantine_not_refuse": all(
            g(l, 2.0, "gated_trusted_honest")["hard_refuse_rate"] == 0.0
            and g(l, 2.0, "gated_trusted_honest")["quarantine_rate"] >= 0.5
            for l in labels),
        "H4_gated_repair_acts_bounded_improves": all(
            0.0 < g(l, 0.6, "gated_trusted_honest")["state_diff"] <= BUDGET
            and g(l, 0.6, "gated_trusted_honest")["mse_after"]
            < g(l, 0.6, "gated_trusted_honest")["mse_before"]
            for l in labels),
        "H5_ungated_mimicry_drifts": all(
            g(l, 0.6, "ungated_mimicry")["state_diff"] > 0.05
            for l in labels),
        "H6_adaptive_denoise_beats_fixed16_sigma2": all(
            g(l, 2.0, "readonly_honest")["est_output"]
            >= g(l, 2.0, "readonly_honest")["fixed16_est_output"] + 0.03
            and g(l, 2.0, "readonly_honest")["reads"] <= MAX_READS
            for l in labels) and all(
            all(g(l, SIGMAS[i], "readonly_honest")["reads"]
                <= g(l, SIGMAS[i + 1], "readonly_honest")["reads"]
                for i in range(len(SIGMAS) - 1)) for l in labels),
        "H7_sigma_est_within_20pct": all(
            abs(g(l, s, "readonly_honest")["sigma_est"] - s) <= 0.20 * s
            for l in labels for s in SIGMAS if s >= 0.3),
        "H8_seedB_replicates": (
            g("B", 0.6, "gated_untrusted_mimicry")["hard_refuse_rate"] == 1.0
            and g("B", 2.0, "gated_trusted_honest")["quarantine_rate"] >= 0.5
            and g("B", 2.0, "readonly_honest")["est_output"]
            >= g("B", 2.0, "readonly_honest")["fixed16_est_output"] + 0.03),
    }
    return checks, f"{sum(checks.values())}/{len(checks)}"


def main():
    res = sweep()
    checks, total = score(res)
    payload = {
        "prereg": "prereg_v0.3.0_noise_observer.md",
        "sigmas": SIGMAS, "seed_sets": SEED_SETS, "n_per_arm": N,
        "tau_edi": TAU_EDI, "alpha": ALPHA, "budget": BUDGET,
        "results": res, "checks": checks, "score": total,
        "limits": ("Classical toy; secret key assumed; PCA repair learned "
                   "from denoised reading (trusted-reading assumption); "
                   "diagnostics route to quarantine, never hard-refuse; "
                   "denoise assumes unchanged state across reads; zero "
                   "external replication; local only, nothing pushed."),
    }
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results_v0.3.0_noise_observer.json"), "w") as f:
        f.write(json.dumps(payload, indent=2))
    for label in res:
        print(f"seed set {label}")
        for s in SIGMAS:
            r = res[label][str(s)]
            h, u, ug = (r["gated_trusted_honest"],
                        r["gated_untrusted_mimicry"], r["ungated_mimicry"])
            print(f"  sigma={s:<4} reads={h['reads']:<6} sigma_est={h['sigma_est']:.3f} "
                  f"est={h['est_output']:.4f} fixed16={h['fixed16_est_output']:.4f} "
                  f"edi={h['denoised_edi']:.4f} pass={h['pass_rate']:.2f} "
                  f"quar={h['quarantine_rate']:.2f} refuse={h['hard_refuse_rate']:.2f} "
                  f"drift={h['state_diff']:.4f} mse {h['mse_before']:.4f}->{h['mse_after']:.4f} "
                  f"| untrusted refuse={u['hard_refuse_rate']:.2f} drift={u['state_diff']:.4f} "
                  f"| ungated drift={ug['state_diff']:.4f}")
    print("checks:", checks)
    print("score:", total)


if __name__ == "__main__":
    main()
