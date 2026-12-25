# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for noise_observer.py. Classical toy only."""
import unittest

import noise_observer as no


class TestNoiseObserver(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = no.sweep(n=16)
        cls.checks, cls.total = no.score(cls.res)

    def test_readonly_diff_zero(self):
        for label in self.res:
            for s in no.SIGMAS:
                self.assertEqual(
                    self.res[label][str(s)]["readonly"]["state_diff"], 0.0)

    def test_est_degrades(self):
        for label in self.res:
            self.assertLess(
                self.res[label]["2.0"]["readonly"]["est_output"],
                self.res[label]["0.0"]["readonly"]["est_output"])

    def test_denoise_recovers(self):
        for label in self.res:
            r = self.res[label]["1.0"]["readonly"]
            self.assertGreater(r["denoised_est_output"], r["est_output"])

    def test_leaky_detectable(self):
        for label in self.res:
            self.assertGreater(
                self.res[label]["1.0"]["leaky"]["state_diff"], 0.05)

    def test_sham_chance(self):
        for label in self.res:
            est = self.res[label]["1.0"]["sham"]["est_output"]
            self.assertTrue(0.47 <= est <= 0.53)


if __name__ == "__main__":
    unittest.main()
