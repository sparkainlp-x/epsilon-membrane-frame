# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import numpy as np
from epsilon_membrane import (run, score, participation_ratio,
                              gate_trusted, epsilon_bands)


class TestEpsilonMembrane(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = run(25122500)
        cls.b = run(25122600)
        cls.h = score(cls.a, cls.b)

    def test_behaviour_identical(self):
        self.assertTrue(self.h["H1"])

    def test_edi_separates(self):
        self.assertTrue(self.h["H2"])

    def test_dimensionality_differs(self):
        self.assertTrue(self.h["H3"])

    def test_repair_beats_sham(self):
        self.assertTrue(self.h["H4"])

    def test_gate_refuses_ersatz(self):
        self.assertTrue(self.h["H5"])
        self.assertEqual(gate_trusted(1, has_key=False), 0.0)

    def test_observer_invariance(self):
        self.assertEqual(self.a["observer"]["readonly_diff"], 0.0)
        self.assertGreater(self.a["observer"]["leaky_diff"], 0.1)

    def test_epsilon_bands_ordered(self):
        self.assertTrue(self.h["H7"])

    def test_seed_b_replicates(self):
        self.assertTrue(self.h["H8"])

    def test_pr_bounds(self):
        rng = np.random.default_rng(0)
        pr = participation_ratio(rng.normal(size=(512, 32)))
        self.assertGreater(pr, 20)
        self.assertLessEqual(pr, 32)

    def test_bands_cover(self):
        bands = epsilon_bands(25122500)
        self.assertEqual(set(bands), {"escalate", "forming", "confident"})


if __name__ == "__main__":
    unittest.main()
