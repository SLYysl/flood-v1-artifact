# SPDX-License-Identifier: MIT
import csv
import subprocess
import sys
import tarfile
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
        self.assertIn("PASS: 2 artifact manifests verified", completed.stdout)

    def test_shifted_csv_header_is_exact(self):
        path = ROOT / "artifact" / "shifted_overlap_v1_1" / "per_observation_results.csv"
        with path.open(newline="", encoding="utf-8") as handle:
            header = next(csv.reader(handle))
        self.assertEqual(
            header,
            [
                "condition",
                "seed_id",
                "position",
                "original_execution_index",
                "origin",
                "flood_hit_class",
                "flood_final_success",
                "flood_post_reveal_calls",
                "flood_post_reveal_task_steps",
                "flood_post_reveal_tokens",
                "flood_failed_probes",
                "on_demand_final_success",
                "on_demand_post_reveal_calls",
                "on_demand_post_reveal_task_steps",
                "on_demand_post_reveal_tokens",
                "on_demand_failed_probes",
                "cold_final_success",
                "cold_post_reveal_calls",
                "cold_post_reveal_task_steps",
                "cold_post_reveal_tokens",
                "cold_failed_probes",
            ],
        )

    def test_release_python_files_have_mit_spdx(self):
        for directory in (ROOT / "scripts", ROOT / "tests"):
            for path in directory.glob("*.py"):
                with self.subTest(path=path.relative_to(ROOT)):
                    first_lines = "\n".join(
                        path.read_text(encoding="utf-8").splitlines()[:3]
                    )
                    self.assertIn("SPDX-License-Identifier: MIT", first_lines)

    def test_release_source_archives_have_safe_member_names_and_text(self):
        blocked = (
            "/" + "Users" + "/",
            "/" + "home" + "/",
            "C:" + "\\" + "Users" + "\\",
        )
        for archive in (ROOT / "paper").glob("*Source.tar.gz"):
            with tarfile.open(archive, "r:gz") as handle:
                for member in handle.getmembers():
                    with self.subTest(archive=archive.name, member=member.name):
                        member_path = Path(member.name)
                        self.assertFalse(member_path.is_absolute())
                        self.assertNotIn("..", member_path.parts)
                        if not member.isfile():
                            continue
                        extracted = handle.extractfile(member)
                        self.assertIsNotNone(extracted)
                        payload = extracted.read()
                        if b"\x00" in payload:
                            continue
                        try:
                            text = payload.decode("utf-8")
                        except UnicodeDecodeError:
                            continue
                        for pattern in blocked:
                            self.assertNotIn(pattern, text)


if __name__ == "__main__":
    unittest.main()
