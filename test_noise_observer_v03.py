# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest

from noise_observer_v03 import BUDGET, MAX_READS, router, run_one


class TestV03(unittest.TestCase):
    def test_router_diagnostics_never_hard_refuse(self):
        self.assertEqual(router(1.0, 0.99), "QUARANTINE_REVIEW")
        self.assertEqual(router(1.0, 0.10), "PASS_DIAGNOSTIC")
        self.assertEqual(router(0.0, 0.10), "HARD_REFUSE")

    def test_readonly_never_writes(self):
        r = run_one(25125000, 2.0, mode="readonly")
        self.assertEqual(r["state_diff"], 0.0)

    def test_untrusted_gated_refused_untouched(self):
        r = run_one(25125000, 0.6, source="mimicry", has_key=False)
        self.assertEqual(r["decision"], "HARD_REFUSE")
        self.assertEqual(r["state_diff"], 0.0)

    def test_gated_repair_bounded(self):
        r = run_one(25125000, 0.6)
        self.assertLessEqual(r["state_diff"], BUDGET + 1e-9)

    def test_reads_capped(self):
        r = run_one(25125000, 2.0, mode="readonly")
        self.assertLessEqual(r["reads"], MAX_READS)
        self.assertGreater(r["reads"], 16)


if __name__ == "__main__":
    unittest.main()
