#!/usr/bin/env python3
"""Fail closed when obvious private paths or credential shapes enter the tree."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKIP_PARTS = {".git", "__pycache__"}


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


def _text_files() -> list[Path]:
    files = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in SKIP_PARTS for part in path.parts):
            continue
        if path.name == ".DS_Store":
            continue
        files.append(path)
    return sorted(files)


def _verify_manifest() -> list[str]:
    manifest_path = ROOT / "artifact" / "public_manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"artifact/public_manifest.json: {error}"]

    findings = []
    for entry in manifest.get("files", []):
        relative = Path(entry["path"])
        if relative.is_absolute() or ".." in relative.parts:
            findings.append(f"{relative}: unsafe manifest path")
            continue
        path = ROOT / relative
        try:
            payload = path.read_bytes()
        except OSError as error:
            findings.append(f"{relative}: {error}")
            continue
        digest = hashlib.sha256(payload).hexdigest()
        if digest != entry.get("sha256"):
            findings.append(f"{relative}: SHA-256 mismatch")
        if len(payload) != entry.get("bytes"):
            findings.append(f"{relative}: byte-count mismatch")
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

    if findings:
        print("FAIL: public release scan found blocked material")
        for finding in findings:
            print(f"- {finding}")
        return 1

    print(f"PASS: public release scan checked {scanned} text files")
    manifest_findings = _verify_manifest()
    if manifest_findings:
        print("FAIL: artifact manifest verification failed")
        for finding in manifest_findings:
            print(f"- {finding}")
        return 1
    print("PASS: artifact hashes match public manifest")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
