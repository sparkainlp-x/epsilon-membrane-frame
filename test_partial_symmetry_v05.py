# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import numpy as np
from symmetry_autocorrect_v04 import d2
from partial_symmetry_v05 import (make_partial, run_partial, run_readcost,
    run_handoff, selector_choose_d2, sweep, score)

class TestPartialSymmetryV05(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res=sweep(n=64); cls.checks,cls.total=score(cls.res)
    def test_alpha_endpoints_structure(self):
        s=make_partial(123,1.0); self.assertLess(np.max(np.abs(s-d2(s))),1e-9)
        a=make_partial(123,0.0); self.assertLess(np.max(np.abs(d2(a))),1e-9)
    def test_crossover_theory(self): self.assertTrue(self.checks["H1_crossover_matches_theory"])
    def test_endpoints(self): self.assertTrue(self.checks["H2_endpoints"])
    def test_selector_fail_kept(self):
        # H3 FAIL kept: selector estimator noise near crossover (sigma1,
        # alpha~0.1-0.2) costs >0.02 vs best baseline. Bar not moved.
        self.assertFalse(self.checks["H3_selector_never_worse"])
        p=self.res["A"]["partial"]["1.0"]["0.2"]
        self.assertGreater(p["sel_mse"],min(p["d2_mse"],p["raw_mse"])+0.02)
    def test_read_cost(self): self.assertTrue(self.checks["H4_read_cost"])
    def test_handoff_v04_passes_but_budget_contains(self):
        # H5 FAIL kept: v0.4 residual rule passes trusted asymmetric 100%,
        # but drift budget 0.10 contains state-MSE damage in this regime.
        self.assertFalse(self.checks["H5_v04rule_handoff_fails"])
        for l in "AB":
            h=self.res[l]["handoff"]["trusted_asym_v04rule"]
            self.assertEqual(h["pass_rate"],1.0)
            self.assertLessEqual(abs(h["mse_after"]-h["mse_before"]),0.002)
    def test_tightened_blocks(self): self.assertTrue(self.checks["H6_tightened_blocks"])
    def test_untrusted_drift_zero(self):
        for l in "AB":
            for arm in ("untrusted_asym","untrusted_shifted"):
                self.assertEqual(self.res[l]["handoff"][arm]["state_diff"],0.0)
    def test_selector_unit(self):
        clean=make_partial(7,1.0)
        choose,_=selector_choose_d2(clean,0.3); self.assertTrue(choose)
        asym=make_partial(7,0.0)
        choose,_=selector_choose_d2(asym,0.3); self.assertFalse(choose)
    def test_readcost_monotone(self):
        rc=self.res["A"]["readcost"]
        self.assertGreater(rc["plain1"],rc["plain4"]); self.assertGreater(rc["plain4"],rc["plain16"])
        self.assertLess(rc["d2_1"],rc["plain1"])
if __name__=="__main__": unittest.main()
