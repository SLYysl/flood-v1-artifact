# SPDX-License-Identifier: MIT
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ShiftedFigureTests(unittest.TestCase):
    def test_generated_tex_contains_locked_descriptive_values(self):
        from scripts.build_shifted_figures import build_outputs

        with tempfile.TemporaryDirectory() as directory:
            results_path, figure_path = build_outputs(Path(directory))
            results = results_path.read_text(encoding="utf-8")
            figure = figure_path.read_text(encoding="utf-8")
            for value in ("48", "24", "0", "103", "53"):
                self.assertIn(value, results + figure)
            self.assertIn("Sealed descriptive totals", figure)
            self.assertIn("useful\\\\hits", figure)
            self.assertIn("task-step\\\\advantage", figure)
            self.assertEqual(figure.count("rotate=90"), 2)
            self.assertNotIn("node[above,align=center] {useful", figure)

    def test_generated_tex_contains_all_arms_and_compute_conventions(self):
        from scripts.build_shifted_figures import build_outputs

        with tempfile.TemporaryDirectory() as directory:
            results_path, _ = build_outputs(Path(directory))
            results = results_path.read_text(encoding="utf-8")
            for label in ("Flood64", "On-demand64", "Cold1"):
                self.assertIn(label, results)
            self.assertIn("12,564", results)
            self.assertIn("18,708", results)
            self.assertIn("13,224,526", results)
            self.assertIn("19,701,942", results)

    def test_committed_outputs_match_generator(self):
        completed = subprocess.run(
            [sys.executable, "scripts/build_shifted_figures.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr + completed.stdout)
        self.assertIn("PASS: shifted paper outputs match", completed.stdout)


if __name__ == "__main__":
    unittest.main()
