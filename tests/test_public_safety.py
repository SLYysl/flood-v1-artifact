import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PublicSafetyTests(unittest.TestCase):
    def test_release_tree_passes_public_safety_scan(self):
        completed = subprocess.run(
            [sys.executable, "scripts/validate_public_release.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertIn("PASS: public release scan", completed.stdout)
        self.assertIn("PASS: artifact hashes match public manifest", completed.stdout)


if __name__ == "__main__":
    unittest.main()
