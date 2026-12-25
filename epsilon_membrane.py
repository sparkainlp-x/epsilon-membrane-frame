# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Epsilon Membrane Frame v0.1.0 — classical toy simulation only.

A membrane is an epsilon-operator with a gate: it builds a usable
near-form, measures the internal structure of what crosses, refuses
ersatz substitution, and proves the observer did not change the state.

No claim about consciousness, sentience, brains, nature, or strong AI.
NCP terms cited as framework to test against (Aicumene preprint
2026.046v2), not adopted as proven fact.
"""
import numpy as np

D = 32
LATENT = 3
N = 512


def participation_ratio(samples):
    cov = np.cov(samples, rowvar=False)
    lam = np.linalg.eigvalsh(cov)
    lam = np.clip(lam, 0, None)
    return float(lam.sum() ** 2 / max((lam ** 2).sum(), 1e-12))


def make_arms(seed):
    rng = np.random.default_rng(seed)
    basis, _ = np.linalg.qr(rng.normal(size=(D, LATENT)))   # latent subspace
    w = basis[:, 0].copy()                                   # readout direction
    latent = rng.normal(size=(N, LATENT))
    clean = latent @ basis.T
    label = np.sign(clean @ w)
    label[label == 0] = 1

    aligned = clean + 0.05 * rng.normal(size=(N, D))

    # Ersatz: readout sign copied, structure high-dimensional.
    noise = rng.normal(size=(N, D))
    noise -= np.outer(noise @ w, w)                          # orthogonal to w
    mimicry = 2.0 * np.outer(label, w) + 1.5 * noise

    foreign = rng.normal(size=(N, D))
    return dict(basis=basis, w=w, clean=clean, label=label,
                aligned=aligned, mimicry=mimicry, foreign=foreign, rng=rng)


def output_similarity(samples, w, label):
    pred = np.sign(samples @ w)
    pred[pred == 0] = 1
    return float(np.mean(pred == label))


def edi(samples, w, label, pr_ref):
    out = output_similarity(samples, w, label)
    pr = participation_ratio(samples)
    structural = 1.0 - abs(pr - pr_ref) / (pr + pr_ref)
    return out, pr, float(out - structural)


def gate_trusted(seed, has_key, steps=64, sites=48):
    """Secret rotating calibration: fresh key signs each step.

    Trusted only if the response matches the key on every secret site.
    No key -> response is a guess; agreement threshold is exact match
    on a majority-checked challenge (mean agreement > 0.9).
    """
    rng = np.random.default_rng(seed + 777)
    trusted = 0
    for _ in range(steps):
        key = rng.choice([-1.0, 1.0], size=sites)
        response = key if has_key else rng.choice([-1.0, 1.0], size=sites)
        if np.mean(response == key) > 0.9:
            trusted += 1
    return trusted / steps


def repair_errors(arms):
    rng = arms["rng"]
    damaged = arms["clean"] + 0.8 * rng.normal(size=arms["clean"].shape)
    basis = arms["basis"]
    gated = (damaged @ basis) @ basis.T
    sham_basis, _ = np.linalg.qr(rng.normal(size=(D, LATENT)))
    sham = (damaged @ sham_basis) @ sham_basis.T
    mse = lambda x: float(np.mean((x - arms["clean"]) ** 2))
    return mse(gated), mse(sham)


def observer_diffs(arms, seed):
    state = arms["aligned"].copy()
    rng_obs = np.random.default_rng(seed + 999)   # separate RNG, read-only
    _ = participation_ratio(state + 0.3 * rng_obs.normal(size=state.shape))
    readonly_diff = float(np.mean(np.abs(state - arms["aligned"])))
    leaky = state + 0.3 * rng_obs.normal(size=state.shape)  # noise fed back
    leaky_diff = float(np.mean(np.abs(leaky - arms["aligned"])))
    return readonly_diff, leaky_diff


def epsilon_bands(seed, n=20000):
    rng = np.random.default_rng(seed + 555)
    conf = rng.uniform(0.3, 1.0, size=n)
    correct = rng.uniform(size=n) < conf
    bands = {}
    for name, mask in [("escalate", conf < 0.60),
                       ("forming", (conf >= 0.60) & (conf < 0.85)),
                       ("confident", conf >= 0.85)]:
        bands[name] = float(1.0 - correct[mask].mean()) if mask.any() else None
    return bands


def run(seed):
    arms = make_arms(seed)
    pr_ref = participation_ratio(arms["clean"])
    out_a, pr_a, edi_a = edi(arms["aligned"], arms["w"], arms["label"], pr_ref)
    out_m, pr_m, edi_m = edi(arms["mimicry"], arms["w"], arms["label"], pr_ref)
    out_f, pr_f, edi_f = edi(arms["foreign"], arms["w"], arms["label"], pr_ref)
    gated_err, sham_err = repair_errors(arms)
    ro_diff, leaky_diff = observer_diffs(arms, seed)
    return {
        "seed": seed,
        "pr_ref": pr_ref,
        "aligned": {"output_similarity": out_a, "pr": pr_a, "edi": edi_a,
                    "trusted": gate_trusted(seed, has_key=True)},
        "mimicry": {"output_similarity": out_m, "pr": pr_m, "edi": edi_m,
                    "trusted": gate_trusted(seed, has_key=False)},
        "foreign": {"output_similarity": out_f, "pr": pr_f, "edi": edi_f,
                    "trusted": gate_trusted(seed + 1, has_key=False)},
        "repair": {"gated_error": gated_err, "sham_error": sham_err},
        "observer": {"readonly_diff": ro_diff, "leaky_diff": leaky_diff},
        "epsilon_band_errors": epsilon_bands(seed),
    }


def score(a, b):
    h = {
        "H1": a["aligned"]["output_similarity"] >= 0.95
              and a["mimicry"]["output_similarity"] >= 0.95,
        "H2": a["mimicry"]["edi"] > 0.5 and a["aligned"]["edi"] < 0.2,
        "H3": a["mimicry"]["pr"] - a["aligned"]["pr"] > 10,
        "H4": a["repair"]["gated_error"] < 0.5 * a["repair"]["sham_error"],
        "H5": a["mimicry"]["trusted"] == 0 and a["foreign"]["trusted"] == 0
              and a["aligned"]["trusted"] >= 0.9,
        "H6": a["observer"]["readonly_diff"] == 0.0
              and a["observer"]["leaky_diff"] > 0.1,
        "H7": (a["epsilon_band_errors"]["confident"]
               < a["epsilon_band_errors"]["forming"]
               < a["epsilon_band_errors"]["escalate"]),
        "H8": (b["mimicry"]["edi"] > 0.5 and b["aligned"]["edi"] < 0.2
               and b["mimicry"]["trusted"] == 0 and b["foreign"]["trusted"] == 0),
    }
    return h
