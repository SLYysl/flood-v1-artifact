# SPDX-License-Identifier: MIT
import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ShiftedReproductionTests(unittest.TestCase):
    def test_headline_overlap_pattern(self):
        from scripts.reproduce_shifted import reproduce

        results = reproduce()
        self.assertEqual(
            [
                (item["useful_hits"], item["step_advantage"])
                for item in results["conditions"]
            ],
            [(48, 103), (24, 53), (0, 0)],
        )

    def test_arm_summaries_and_compute(self):
        from scripts.reproduce_shifted import reproduce

        results = reproduce()
        self.assertEqual(
            [item["flood"]["post_reveal_task_steps"] for item in results["conditions"]],
            [41, 91, 144],
        )
        self.assertEqual(
            [item["cold"]["post_reveal_task_steps"] for item in results["conditions"]],
            [144, 144, 144],
        )
        self.assertEqual(
            results["compute"]["physical"],
            {
                "calls": 12564,
                "accounted_tokens": 13224526,
                "reserved_tokens": 16081920,
            },
        )
        self.assertEqual(results["compute"]["full_charge_sum"]["calls"], 18708)

    def test_all_preregistered_numeric_rules_pass(self):
        from scripts.reproduce_shifted import reproduce

        results = reproduce()
        self.assertEqual(len(results["causal_rules"]), 6)
        self.assertTrue(all(item["passed"] for item in results["causal_rules"]))
        self.assertEqual(results["outside_negative_transfer_count"], 0)
        self.assertTrue(results["all_useful_hits_receipt_bound"])

    def test_cli_matches_locked_report(self):
        completed = subprocess.run(
            [sys.executable, "scripts/reproduce_shifted.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn(
            "PASS: shifted-overlap locked report matches recomputation",
            completed.stdout,
        )

    def test_cli_emits_json(self):
        completed = subprocess.run(
            [sys.executable, "scripts/reproduce_shifted.py", "--json"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(
            [item["useful_hits"] for item in json.loads(completed.stdout)["conditions"]],
            [48, 24, 0],
        )


if __name__ == "__main__":
    unittest.main()
