#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Fail closed when obvious private paths or credential shapes enter the tree."""

from __future__ import annotations

import hashlib
import json
import re
import tarfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKIP_PARTS = {".git", "__pycache__"}
MANIFESTS = (
    ROOT / "artifact" / "public_manifest.json",
    ROOT / "artifact" / "shifted_overlap_v1_1" / "public_manifest.json",
)


def _patterns() -> dict[str, re.Pattern[str]]:
    mac_home = "/" + "Users" + "/"
    linux_home = "/" + "home" + "/"
    windows_home = "C:" + "\\" + "Users" + "\\"
    private_tree = "flood-harness" + "/.worktrees"
    active_branch = "frontier" + "-scale-experiment"
    return {
        "macOS home path": re.compile(re.escape(mac_home)),
        "Linux home path": re.compile(re.escape(linux_home)),
        "Windows home path": re.compile(re.escape(windows_home), re.IGNORECASE),
        "private Flood worktree": re.compile(re.escape(private_tree)),
        "active falsification checkout": re.compile(re.escape(active_branch)),
        "OpenAI-style secret": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
        "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
        "AWS access key": re.compile(r"\bAKIA[A-Z0-9]{16}\b"),
        "private key block": re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"),
        "bearer credential": re.compile(r"Bearer\s+[A-Za-z0-9._~-]{24,}", re.IGNORECASE),
    }


def _released_data_patterns() -> dict[str, re.Pattern[str]]:
    return {
        "private source-report field": re.compile("source" + "_report_path"),
        "private T0 world field": re.compile("t0" + "_world_id"),
        "private revealed-world field": re.compile("revealed" + "_world_id"),
        "private exporter argument": re.compile("source" + "-aggregate"),
    }


def _text_files() -> list[Path]:
    files = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in SKIP_PARTS for part in path.parts):
            continue
        if path.name == ".DS_Store":
            continue
        files.append(path)
    return sorted(files)


def _is_within(path: Path, root: Path) -> bool:
    return path == root or root in path.parents


def _verify_manifests() -> list[str]:
    findings = []
    artifact_root = (ROOT / "artifact").resolve()
    for manifest_path in MANIFESTS:
        relative_manifest = manifest_path.relative_to(ROOT)
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            findings.append(f"{relative_manifest}: {error}")
            continue

        entries = manifest.get("files")
        if not isinstance(entries, list) or not entries:
            findings.append(f"{relative_manifest}: missing nonempty files list")
            continue
        base = ROOT if manifest_path.parent == artifact_root else manifest_path.parent
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
                findings.append(f"{relative_manifest}: malformed file entry")
                continue
            relative = Path(entry["path"])
            if relative.is_absolute() or ".." in relative.parts:
                findings.append(f"{relative_manifest}: unsafe path {relative}")
                continue
            path = (base / relative).resolve()
            if not _is_within(path, artifact_root):
                findings.append(f"{relative_manifest}: path leaves artifact root: {relative}")
                continue
            try:
                payload = path.read_bytes()
            except OSError as error:
                findings.append(f"{relative_manifest}: {relative}: {error}")
                continue
            digest = hashlib.sha256(payload).hexdigest()
            if digest != entry.get("sha256"):
                findings.append(f"{relative_manifest}: {relative}: SHA-256 mismatch")
            if len(payload) != entry.get("bytes"):
                findings.append(f"{relative_manifest}: {relative}: byte-count mismatch")
    return findings


def _scan_archives() -> list[str]:
    findings = []
    patterns = _patterns()
    for archive in sorted((ROOT / "paper").glob("*Source.tar.gz")):
        try:
            handle = tarfile.open(archive, "r:gz")
        except (OSError, tarfile.TarError) as error:
            findings.append(f"{archive.relative_to(ROOT)}: {error}")
            continue
        with handle:
            for member in handle.getmembers():
                member_path = Path(member.name)
                label = f"{archive.relative_to(ROOT)}:{member.name}"
                if member_path.is_absolute() or ".." in member_path.parts:
                    findings.append(f"{label}: unsafe archive member path")
                    continue
                if member.issym() or member.islnk():
                    link = Path(member.linkname)
                    if link.is_absolute() or ".." in link.parts:
                        findings.append(f"{label}: unsafe archive link target")
                if not member.isfile():
                    continue
                extracted = handle.extractfile(member)
                if extracted is None:
                    findings.append(f"{label}: unreadable archive member")
                    continue
                payload = extracted.read()
                if b"\x00" in payload:
                    continue
                try:
                    text = payload.decode("utf-8")
                except UnicodeDecodeError:
                    continue
                for pattern_label, pattern in patterns.items():
                    if pattern.search(text):
                        findings.append(f"{label}: {pattern_label}")
    return findings


def main() -> int:
    findings: list[str] = []
    scanned = 0
    for path in _text_files():
        payload = path.read_bytes()
        if b"\x00" in payload:
            continue
        try:
            text = payload.decode("utf-8")
        except UnicodeDecodeError:
            continue
        scanned += 1
        for label, pattern in _patterns().items():
            if pattern.search(text):
                findings.append(f"{path.relative_to(ROOT)}: {label}")
        if _is_within(path.resolve(), (ROOT / "artifact").resolve()):
            for label, pattern in _released_data_patterns().items():
                if pattern.search(text):
                    findings.append(f"{path.relative_to(ROOT)}: {label}")

    findings.extend(_scan_archives())

    if findings:
        print("FAIL: public release scan found blocked material")
        for finding in findings:
            print(f"- {finding}")
        return 1

    print(f"PASS: public release scan checked {scanned} text files")
    manifest_findings = _verify_manifests()
    if manifest_findings:
        print("FAIL: artifact manifest verification failed")
        for finding in manifest_findings:
            print(f"- {finding}")
        return 1
    print(f"PASS: {len(MANIFESTS)} artifact manifests verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
