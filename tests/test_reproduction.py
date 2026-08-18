# SPDX-License-Identifier: MIT
import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ReproductionTests(unittest.TestCase):
    def test_cli_recomputes_locked_results(self):
        completed = subprocess.run(
            [sys.executable, "scripts/reproduce.py", "--json"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        results = json.loads(completed.stdout)
        self.assertEqual(results["worlds_per_arm"], 48)
        self.assertEqual(results["successes"], {
            "cold": 48,
            "flood": 48,
            "on_demand": 48,
        })
        self.assertEqual(results["post_reveal"]["task_steps"], {
            "cold": 144,
            "flood": 40,
            "on_demand": 9213,
        })
        self.assertEqual(results["exact_tests"]["cold_minus_flood"], {
            "extreme_assignments": 1,
            "observed_statistic": 104,
            "total_assignments": 65536,
        })
        self.assertEqual(results["exact_tests"]["on_demand_minus_flood"], {
            "extreme_assignments": 1,
            "observed_statistic": 9173,
            "total_assignments": 65536,
        })

    def test_cli_matches_locked_report(self):
        completed = subprocess.run(
            [sys.executable, "scripts/reproduce.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("PASS: locked report matches recomputation", completed.stdout)


if __name__ == "__main__":
    unittest.main()
