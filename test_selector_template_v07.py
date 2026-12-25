# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
from selector_template_v07 import run_sigma, run_hysteresis, run_repeated, run_template, sigma_est
import numpy as np
class TestV07(unittest.TestCase):
    def test_sigma_est_exact(self):
        rng=np.random.default_rng(1); a=rng.normal(size=(16,16))
        self.assertAlmostEqual(sigma_est(a,a),0.0)
    def test_sigma_close(self):
        r=run_sigma(25129000,1.0,1.0); self.assertLess(r["rel_err"],0.2)
    def test_hysteresis_fewer_switches(self):
        r=run_hysteresis(25129000); self.assertLessEqual(r["switches_hy"],r["switches_no"])
    def test_repeated_untrusted_zero(self):
        r=run_repeated(25129000,has_key=False); self.assertEqual(r["gain20"],0.0)
    def test_repeated_trusted_accumulates(self):
        r=run_repeated(25129000); self.assertGreater(r["gain20"],r["gain1"])
    def test_template_honest_vs_trojan(self):
        h=run_template(25129000,beta=0.0); t=run_template(25129000,beta=1.0)
        self.assertLess(h["dist"],t["dist"])
if __name__=="__main__": unittest.main()
