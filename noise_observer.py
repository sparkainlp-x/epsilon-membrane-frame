# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Noise sent to the observer — Epsilon Membrane, CERN style.

Classical toy simulation only. No claim about consciousness,
brains, nature, CERN, or strong AI.

Observer channel: y = x + sigma * N(0,1), separate RNG stream.
Read-only arm never writes state; leaky arm feeds the same noise
back as a control; sham arm reads pure noise; denoise averages
16 independent readings. See prereg_noise_observer.md (frozen
before this code).
"""
import json
import os

import numpy as np

from epsilon_membrane import make_arms, output_similarity, participation_ratio

SIGMAS = [0.0, 0.1, 0.3, 0.6, 1.0, 2.0]
SEED_SETS = {"A": 25124000, "B": 25124100}
N = 64
DENOISE_READS = 16


def _edi_from(samples, w, label, pr_ref):
    out = output_similarity(samples, w, label)
    pr = participation_ratio(samples)
    structural = 1.0 - abs(pr - pr_ref) / (pr + pr_ref)
    return out, pr, float(out - structural)


def run_one(seed, sigma, mode):
    """mode: 'none' (paired baseline), 'readonly', 'leaky', 'sham'."""
    arms = make_arms(seed)
    x = arms["aligned"].copy()
    w, label = arms["w"], arms["label"]
    pr_ref = participation_ratio(arms["clean"])
    obs_rng = np.random.default_rng(seed + 999983)  # separate stream
    noise = obs_rng.normal(size=x.shape)

    if mode == "leaky":
        x_state = x + sigma * noise  # same noise fed back into state
        y = x_state + sigma * obs_rng.normal(size=x.shape)
    elif mode == "sham":
        x_state = x
        y = sigma * noise
    elif mode == "readonly":
        x_state = x
        y = x + sigma * noise
    else:  # none
        x_state = x
        y = x.copy()

    # Denoise: average independent readings of the (readonly) state.
    reads = x + sigma * obs_rng.normal(size=(DENOISE_READS,) + x.shape)
    y_denoised = reads.mean(axis=0)

    est_out, est_pr, est_edi = _edi_from(y, w, label, pr_ref)
    den_out, den_pr, den_edi = _edi_from(y_denoised, w, label, pr_ref)
    return {
        "x_state": x_state,
        "true_output": output_similarity(x_state, w, label),
        "est_output": est_out,
        "est_pr": est_pr,
        "est_edi": est_edi,
        "reading_mse": float(np.mean((y - x) ** 2)) if mode == "readonly" else None,
        "denoised_est_output": den_out,
        "denoised_est_pr": den_pr,
        "denoised_est_edi": den_edi,
    }


def sweep(n=N, seed_sets=SEED_SETS):
    out = {}
    for label, base_seed in seed_sets.items():
        out[label] = {}
        baselines = [run_one(base_seed + i, 0.0, "none") for i in range(n)]
        for sigma in SIGMAS:
            row = {}
            for mode in ("readonly", "leaky", "sham"):
                runs = [run_one(base_seed + i, sigma, mode) for i in range(n)]
                entry = {
                    "true_output": round(float(np.mean([r["true_output"] for r in runs])), 4),
                    "est_output": round(float(np.mean([r["est_output"] for r in runs])), 4),
                    "est_pr": round(float(np.mean([r["est_pr"] for r in runs])), 4),
                    "est_edi": round(float(np.mean([r["est_edi"] for r in runs])), 4),
                    "denoised_est_output": round(
                        float(np.mean([r["denoised_est_output"] for r in runs])), 4),
                    "denoised_est_pr": round(
                        float(np.mean([r["denoised_est_pr"] for r in runs])), 4),
                    "denoised_est_edi": round(
                        float(np.mean([r["denoised_est_edi"] for r in runs])), 4),
                    "state_diff": float(np.mean([
                        np.abs(r["x_state"] - b["x_state"]).mean()
                        for r, b in zip(runs, baselines)])),
                }
                if mode == "readonly":
                    entry["reading_mse"] = round(
                        float(np.mean([r["reading_mse"] for r in runs])), 4)
                row[mode] = entry
            out[label][str(sigma)] = row
    return out


def score(res):
    labels = list(res.keys())
    checks = {
        "H1_readonly_diff_exactly_0": all(
            res[l][str(s)]["readonly"]["state_diff"] == 0.0
            for l in labels for s in SIGMAS),
        "H2_true_output_identical_across_sigma": all(
            len({res[l][str(s)]["readonly"]["true_output"] for s in SIGMAS}) == 1
            for l in labels),
        "H3_est_output_degrades_0.05": all(
            res[l]["1.0"]["readonly"]["est_output"]
            <= res[l]["0.0"]["readonly"]["est_output"] - 0.05
            for l in labels),
        "H4_denoised_recovers_0.05": all(
            res[l]["1.0"]["readonly"]["denoised_est_output"]
            >= res[l]["1.0"]["readonly"]["est_output"] + 0.05
            for l in labels),
        "H5_leaky_detectable": all(
            res[l]["1.0"]["leaky"]["state_diff"] > 0.05
            and res[l]["1.0"]["leaky"]["true_output"]
            < res[l]["1.0"]["readonly"]["true_output"]
            for l in labels),
        "H6_sham_chance": all(
            0.47 <= res[l]["1.0"]["sham"]["est_output"] <= 0.53
            for l in labels),
        "H7_reading_mse_sigma2": all(
            abs(res[l]["1.0"]["readonly"]["reading_mse"] - 1.0) <= 0.10
            for l in labels),
        "H8_est_edi_inflates_0.10": all(
            res[l]["1.0"]["readonly"]["est_edi"]
            >= res[l]["0.0"]["readonly"]["est_edi"] + 0.10
            for l in labels),
    }
    passed = sum(checks.values())
    return checks, f"{passed}/{len(checks)}"


def main():
    res = sweep()
    checks, total = score(res)
    payload = {
        "prereg": "prereg_noise_observer.md",
        "sigmas": SIGMAS,
        "seed_sets": SEED_SETS,
        "n_per_arm": N,
        "denoise_reads": DENOISE_READS,
        "results": res,
        "checks": checks,
        "score": total,
        "limits": (
            "Read-only diff 0.0 by construction (separate RNG, no write "
            "path); leaky control proves the test can fail. Denoise "
            "assumes 16 independent readings of an unchanged state. "
            "EDI/PR diagnostics only, never gates (v0.2.0 K1/K2). "
            "Classical toy; zero external replication; local only."
        ),
    }
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results_noise_observer.json"), "w") as f:
        f.write(json.dumps(payload, indent=2))
    for label in res:
        print(f"seed set {label}")
        for s in SIGMAS:
            r = res[label][str(s)]["readonly"]
            lk = res[label][str(s)]["leaky"]
            sh = res[label][str(s)]["sham"]
            print(
                f"  sigma={s:<4} true={r['true_output']:.4f} "
                f"est={r['est_output']:.4f} denoised={r['denoised_est_output']:.4f} "
                f"est_pr={r['est_pr']:.2f} est_edi={r['est_edi']:.4f} "
                f"mse={r['reading_mse']:.4f} diff={r['state_diff']:.1f} "
                f"leaky_diff={lk['state_diff']:.4f} leaky_true={lk['true_output']:.4f} "
                f"sham_est={sh['est_output']:.4f}")
    print("checks:", checks)
    print("score:", total)


if __name__ == "__main__":
    main()
