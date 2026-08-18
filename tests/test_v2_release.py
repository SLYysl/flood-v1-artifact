# SPDX-License-Identifier: MIT
import hashlib
import re
import subprocess
import sys
import tarfile
import unittest
from pathlib import Path, PurePosixPath


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "paper" / "source"
PAPER = ROOT / "paper"
BUNDLE = PAPER / "Flood_v2_arXiv_Source.tar.gz"
PDF = PAPER / "Flood_v2_Preprint.pdf"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def local_tex_dependencies(path: Path, seen=None):
    if seen is None:
        seen = set()
    relative = path.relative_to(SOURCE).as_posix()
    if relative in seen:
        return seen
    seen.add(relative)
    text = path.read_text(encoding="utf-8")
    for raw in re.findall(r"\\input\{([^}]+)\}", text):
        target = SOURCE / (raw if Path(raw).suffix else raw + ".tex")
        local_tex_dependencies(target, seen)
    for raw in re.findall(r"\\bibliography\{([^}]+)\}", text):
        for item in raw.split(","):
            target = SOURCE / (item.strip() + ".bib")
            seen.add(target.relative_to(SOURCE).as_posix())
    return seen


class V2ReleaseTests(unittest.TestCase):
    def test_release_builder_and_named_assets_exist(self):
        self.assertTrue((ROOT / "scripts" / "build_v2_release.py").is_file())
        self.assertTrue(PDF.is_file())
        self.assertTrue(BUNDLE.is_file())

    def test_source_bundle_contains_dependency_closure_and_safe_names(self):
        required = local_tex_dependencies(SOURCE / "main.tex")
        with tarfile.open(BUNDLE, "r:gz") as handle:
            members = handle.getmembers()
        names = {member.name for member in members if member.isfile()}
        self.assertTrue(required.issubset(names), sorted(required - names))
        self.assertIn("main.tex", names)

        blocked_parts = {".DS_Store", "review", "reviews", "private", "tmp", "temp"}
        blocked_suffixes = {".aux", ".bbl", ".blg", ".log", ".out", ".synctex.gz"}
        for member in members:
            with self.subTest(member=member.name):
                path = PurePosixPath(member.name)
                self.assertFalse(path.is_absolute())
                self.assertNotIn("..", path.parts)
                self.assertTrue(blocked_parts.isdisjoint(path.parts))
                self.assertFalse(any(member.name.endswith(suffix) for suffix in blocked_suffixes))

    def test_all_declared_sha256_lines_verify(self):
        expected_names = {
            "paper/Flood_Preprint.pdf",
            "paper/Flood_arXiv_Source.tar.gz",
            "paper/Flood_v2_Preprint.pdf",
            "paper/Flood_v2_arXiv_Source.tar.gz",
        }
        declared = {}
        for line in (PAPER / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
            digest, name = line.split(maxsplit=1)
            declared[name] = digest
        self.assertEqual(set(declared), expected_names)
        for name, digest in declared.items():
            with self.subTest(name=name):
                self.assertEqual(sha256(ROOT / name), digest)

    def test_builder_check_reproduces_release_assets(self):
        completed = subprocess.run(
            [sys.executable, "scripts/build_v2_release.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertIn("PASS: Flood v2 release assets verified", completed.stdout)


if __name__ == "__main__":
    unittest.main()
