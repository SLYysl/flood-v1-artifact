#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Check local citation integrity and the paper's claim-evidence ledger."""

from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "paper" / "source"
BIB_PATH = SOURCE_DIR / "references.bib"
LEDGER_PATH = ROOT / "paper" / "claim_evidence_ledger.csv"
AUDIT_PATH = ROOT / "paper" / "citation_audit.md"
LEDGER_FIELDS = (
    "claim_id",
    "section",
    "claim_type",
    "claim_summary",
    "evidence_pointer",
    "status",
)
CITE_PATTERN = re.compile(
    r"\\cite(?:t|p|alp|author|year)?(?:\[[^\]]*\]){0,2}\{([^}]+)\}"
)
BIB_PATTERN = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,", re.IGNORECASE)


def _without_comments(text: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in text.splitlines())


def audit_citations(source_dir: Path = SOURCE_DIR) -> Dict[str, List[str]]:
    cited = []
    for path in sorted(source_dir.rglob("*.tex")):
        text = _without_comments(path.read_text(encoding="utf-8"))
        for match in CITE_PATTERN.finditer(text):
            cited.extend(key.strip() for key in match.group(1).split(",") if key.strip())

    bibliography = BIB_PATTERN.findall(BIB_PATH.read_text(encoding="utf-8"))
    counts = Counter(bibliography)
    cited_keys = sorted(set(cited))
    bibliography_keys = sorted(set(bibliography))
    return {
        "bibliography_keys": bibliography_keys,
        "cited_keys": cited_keys,
        "duplicate_keys": sorted(key for key, count in counts.items() if count > 1),
        "missing_keys": sorted(set(cited_keys) - set(bibliography_keys)),
        "uncited_bibliography_keys": sorted(set(bibliography_keys) - set(cited_keys)),
    }


def load_claim_ledger(path: Path = LEDGER_PATH) -> List[Dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != LEDGER_FIELDS:
            raise ValueError("claim ledger header differs from the frozen schema")
        rows = list(reader)
    if len({row["claim_id"] for row in rows}) != len(rows):
        raise ValueError("claim ledger contains duplicate claim IDs")
    return rows


def documented_audit_keys(path: Path = AUDIT_PATH) -> List[str]:
    text = path.read_text(encoding="utf-8")
    return sorted(set(re.findall(r"^### `([^`]+)`$", text, re.MULTILINE)))


def unresolved_ledger_rows(
    rows: List[Dict[str, str]], bibliography_keys: List[str]
) -> List[str]:
    unresolved = []
    bibliography = set(bibliography_keys)
    for row in rows:
        claim_id = row["claim_id"]
        if row["status"] != "verified":
            unresolved.append(f"{claim_id}: status is not verified")
            continue
        if row["claim_type"] == "external":
            if row["evidence_pointer"] not in bibliography:
                unresolved.append(f"{claim_id}: external citation key does not resolve")
        elif row["claim_type"] == "internal":
            relative_text = row["evidence_pointer"].split("#", 1)[0]
            relative = Path(relative_text)
            if relative.is_absolute() or ".." in relative.parts:
                unresolved.append(f"{claim_id}: unsafe internal evidence path")
            elif not (ROOT / relative).is_file():
                unresolved.append(f"{claim_id}: internal evidence file is missing")
        else:
            unresolved.append(f"{claim_id}: unknown claim type")
    return unresolved


def main() -> int:
    report = audit_citations()
    findings = []
    for field in ("missing_keys", "duplicate_keys", "uncited_bibliography_keys"):
        findings.extend(f"{field}: {key}" for key in report[field])
    documented = documented_audit_keys()
    if documented != report["bibliography_keys"]:
        findings.append("citation audit keys differ from bibliography keys")
    try:
        ledger = load_claim_ledger()
    except (OSError, ValueError) as error:
        findings.append(f"claim ledger: {error}")
    else:
        findings.extend(unresolved_ledger_rows(ledger, report["bibliography_keys"]))
    if findings:
        print("FAIL: citation or claim-evidence audit failed")
        for finding in findings:
            print(f"- {finding}")
        return 1
    print(
        "PASS: citation audit resolved "
        f"{len(report['bibliography_keys'])} references and {len(ledger)} claim rows"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
