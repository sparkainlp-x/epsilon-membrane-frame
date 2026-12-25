# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import numpy as np
from symmetry_autocorrect_v04 import d2, make_clean, run_one, sym_error

class TestSymmetryV04(unittest.TestCase):
    def test_d2_idempotent_and_symmetric(self):
        x=np.random.default_rng(1).normal(size=(16,16))
        self.assertAlmostEqual(sym_error(d2(x)),0.0,places=12)
        self.assertTrue(np.allclose(d2(d2(x)),d2(x)))
    def test_clean_symmetric_invariant(self):
        c=make_clean(25126000,True); self.assertTrue(np.allclose(d2(c),c))
    def test_readonly_diff_zero(self):
        for s in [0.0,0.6,2.0]:
            r=run_one(25126000,s,feedback=False); self.assertEqual(r["state_diff"],0.0)
    def test_untrusted_refused_no_drift(self):
        r=run_one(25126000,1.0,has_key=False)
        self.assertEqual(r["decision"],"HARD_REFUSE"); self.assertEqual(r["state_diff"],0.0)
    def test_d2_beats_raw_symmetric(self):
        r=run_one(25126001,1.0); self.assertLess(r["d2_mse"],r["raw_mse"])
if __name__=="__main__": unittest.main()
