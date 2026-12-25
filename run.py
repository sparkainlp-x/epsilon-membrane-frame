# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Run Epsilon Membrane Frame v0.1.0, write results.json."""
import json
from epsilon_membrane import run, score

a = run(25122500)
b = run(25122600)
h = score(a, b)
out = {"version": "0.1.0", "seed_A": a, "seed_B": b,
       "hypotheses": h, "score": f"{sum(h.values())}/{len(h)}"}
with open("results.json", "w") as f:
    json.dump(out, f, indent=2)

for name, r in [("A", a), ("B", b)]:
    print(f"seed {name}: aligned out={r['aligned']['output_similarity']:.4f} "
          f"PR={r['aligned']['pr']:.2f} EDI={r['aligned']['edi']:.4f} "
          f"trusted={r['aligned']['trusted']:.3f}")
    print(f"seed {name}: mimicry out={r['mimicry']['output_similarity']:.4f} "
          f"PR={r['mimicry']['pr']:.2f} EDI={r['mimicry']['edi']:.4f} "
          f"trusted={r['mimicry']['trusted']:.3f}")
    print(f"seed {name}: foreign out={r['foreign']['output_similarity']:.4f} "
          f"PR={r['foreign']['pr']:.2f} EDI={r['foreign']['edi']:.4f} "
          f"trusted={r['foreign']['trusted']:.3f}")
print(f"repair gated={a['repair']['gated_error']:.4f} "
      f"sham={a['repair']['sham_error']:.4f}")
print(f"observer readonly_diff={a['observer']['readonly_diff']} "
      f"leaky_diff={a['observer']['leaky_diff']:.4f}")
print("epsilon band errors:", {k: round(v, 4)
      for k, v in a["epsilon_band_errors"].items()})
print("hypotheses:", h)
print("score:", out["score"])
