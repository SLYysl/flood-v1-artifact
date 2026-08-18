# SPDX-License-Identifier: MIT
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "paper" / "source"


class CitationTests(unittest.TestCase):
    def test_every_citation_key_resolves_once(self):
        from scripts.check_citations import audit_citations

        report = audit_citations(SOURCE_DIR)
        self.assertEqual(report["missing_keys"], [])
        self.assertEqual(report["duplicate_keys"], [])
        self.assertEqual(report["uncited_bibliography_keys"], [])

    def test_claim_ledger_has_no_unresolved_rows(self):
        from scripts.check_citations import load_claim_ledger

        rows = load_claim_ledger(ROOT / "paper" / "claim_evidence_ledger.csv")
        self.assertTrue(rows)
        self.assertTrue(all(row["status"] == "verified" for row in rows))

    def test_all_bibliography_keys_are_documented_in_audit(self):
        from scripts.check_citations import audit_citations, documented_audit_keys

        report = audit_citations(SOURCE_DIR)
        documented = documented_audit_keys(ROOT / "paper" / "citation_audit.md")
        self.assertEqual(sorted(report["bibliography_keys"]), sorted(documented))


if __name__ == "__main__":
    unittest.main()
