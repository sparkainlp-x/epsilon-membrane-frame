# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import numpy as np
from compositional_v06 import run_one, make_asym, make_sym, sweep, score
from symmetry_autocorrect_v04 import d2

class TestCompositional(unittest.TestCase):
    def test_asym_payload_zero_d2(self):
        rng=np.random.default_rng(1); a=make_asym(rng)
        self.assertLess(float(np.max(np.abs(d2(a)))),1e-10)
    def test_sym_payload_invariant_d2(self):
        rng=np.random.default_rng(2); s=make_sym(rng)
        self.assertLess(float(np.max(np.abs(d2(s)-s))),1e-10)
    def test_untrusted_refused_no_drift(self):
        r=run_one(25128000,"sym",1.0,0.3,has_key=False)
        self.assertEqual(r["hard_refuse"],1.0); self.assertEqual(r["state_diff"],0.0)
    def test_sym_trojan_passes_tightened(self):
        runs=[run_one(25128000+i,"sym",0.6,0.3) for i in range(16)]
        self.assertGreaterEqual(float(np.mean([r["pass_tight"] for r in runs])),0.9)
    def test_score_runs(self):
        checks,total=score(sweep(n=16))
        self.assertEqual(len(checks),8)
if __name__=="__main__": unittest.main()
