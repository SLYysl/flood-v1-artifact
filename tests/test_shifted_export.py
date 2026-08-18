# SPDX-License-Identifier: MIT
import csv
import json
import tempfile
import unittest
from pathlib import Path


try:
    from scripts.export_shifted_snapshot import export_snapshot
except ModuleNotFoundError:
    export_snapshot = None


CONDITIONS = ("overlap_100", "overlap_50", "overlap_0")
SEEDS = ("fals_seed_01", "fals_seed_02", "fals_seed_03")
EXECUTION_ORDERS = (
    CONDITIONS,
    ("overlap_50", "overlap_0", "overlap_100"),
    ("overlap_0", "overlap_100", "overlap_50"),
)


def _arm_outcome(*, steps: int, calls: int, failed_probes: int) -> dict[str, object]:
    return {
        "final_success": True,
        "post_reveal_calls": calls,
        "post_reveal_task_steps": steps,
        "post_reveal_tokens": calls * 100,
        "failed_probes": failed_probes,
        "time_to_correct_seconds": 1.25,
    }


def _arm_summary(outcomes: list[dict[str, object]]) -> dict[str, int]:
    return {
        "success_count": sum(item["final_success"] is True for item in outcomes),
        "post_reveal_calls": sum(int(item["post_reveal_calls"]) for item in outcomes),
        "post_reveal_task_steps": sum(
            int(item["post_reveal_task_steps"]) for item in outcomes
        ),
        "post_reveal_tokens": sum(int(item["post_reveal_tokens"]) for item in outcomes),
        "failed_probes": sum(int(item["failed_probes"]) for item in outcomes),
    }


def _origin(condition: str, position: int) -> str:
    if condition == "overlap_100":
        return "t0"
    if condition == "overlap_50" and position % 2 == 0:
        return "t0"
    return "outside"


def _condition(condition: str) -> dict[str, object]:
    paired_records: list[dict[str, object]] = []
    per_seed_summaries: list[dict[str, object]] = []
    all_flood: list[dict[str, object]] = []
    all_on_demand: list[dict[str, object]] = []
    all_cold: list[dict[str, object]] = []

    for seed_index, seed_id in enumerate(SEEDS):
        seed_flood: list[dict[str, object]] = []
        seed_on_demand: list[dict[str, object]] = []
        seed_cold: list[dict[str, object]] = []
        for position in range(16):
            origin = _origin(condition, position)
            flood = _arm_outcome(
                steps=1 if origin == "t0" else 3,
                calls=1,
                failed_probes=0 if origin == "t0" else 1,
            )
            on_demand = _arm_outcome(steps=192, calls=64, failed_probes=64)
            cold = _arm_outcome(steps=3, calls=1, failed_probes=1)
            seed_flood.append(flood)
            seed_on_demand.append(on_demand)
            seed_cold.append(cold)
            paired_records.append(
                {
                    "seed_id": seed_id,
                    "observation": {
                        "position": position,
                        "origin": origin,
                        "t0_world_id": f"private_t0_{seed_id}_{position}",
                        "revealed_world_id": f"private_reveal_{seed_id}_{position}",
                        "flood_hit_class": (
                            "checkpoint_hit" if origin == "t0" else "miss"
                        ),
                        "flood": flood,
                        "on_demand": on_demand,
                        "cold": cold,
                    },
                }
            )

        flood_summary = _arm_summary(seed_flood)
        on_demand_summary = _arm_summary(seed_on_demand)
        cold_summary = _arm_summary(seed_cold)
        useful_hits = sum(_origin(condition, position) == "t0" for position in range(16))
        per_seed_summaries.append(
            {
                "seed_id": seed_id,
                "condition": condition,
                "original_execution_index": EXECUTION_ORDERS[seed_index].index(condition),
                "useful_hits": useful_hits,
                "step_advantage": (
                    cold_summary["post_reveal_task_steps"]
                    - flood_summary["post_reveal_task_steps"]
                ),
                "outside_negative_transfer_count": 0,
                "all_useful_hits_receipt_bound": True,
                "flood": flood_summary,
                "on_demand": on_demand_summary,
                "cold": cold_summary,
                "compute": {
                    "shared_t0": {
                        "calls": 1024,
                        "accounted_tokens": 102400,
                        "reserved_tokens": 1310720,
                    },
                    "condition_t1": {
                        "calls": 1040,
                        "accounted_tokens": 104000,
                        "reserved_tokens": 1331200,
                    },
                    "full_charge": {
                        "calls": 2064,
                        "accounted_tokens": 206400,
                        "reserved_tokens": 2641920,
                    },
                },
            }
        )
        all_flood.extend(seed_flood)
        all_on_demand.extend(seed_on_demand)
        all_cold.extend(seed_cold)

    useful_hits = sum(item["useful_hits"] for item in per_seed_summaries)
    step_advantage = sum(item["step_advantage"] for item in per_seed_summaries)
    return {
        "condition": condition,
        "paired_records": paired_records,
        "per_seed_summaries": per_seed_summaries,
        "useful_hits": useful_hits,
        "step_advantage": step_advantage,
        "outside_negative_transfer_count": 0,
        "flood": _arm_summary(all_flood),
        "on_demand": _arm_summary(all_on_demand),
        "cold": _arm_summary(all_cold),
        "compute": {
            "shared_t0": {
                "calls": 3072,
                "accounted_tokens": 307200,
                "reserved_tokens": 3932160,
            },
            "condition_t1": {
                "calls": 3120,
                "accounted_tokens": 312000,
                "reserved_tokens": 3993600,
            },
            "full_charge": {
                "calls": 6192,
                "accounted_tokens": 619200,
                "reserved_tokens": 7925760,
            },
        },
    }


def _aggregate() -> dict[str, object]:
    conditions = [_condition(condition) for condition in CONDITIONS]
    useful_hits = [int(item["useful_hits"]) for item in conditions]
    advantages = [int(item["step_advantage"]) for item in conditions]
    return {
        "schema_version": "flood-falsification-aggregate-report-v1.1",
        "cleanup_valid": True,
        "cohort_identity_sha256": "b" * 64,
        "disjointness_valid": True,
        "evidence_class": "DEVELOPMENT_EVIDENCE",
        "failed_rule_ids": [],
        "fog_integration": False,
        "formal_evidence": False,
        "implementation_commit": "c" * 40,
        "permissions_valid": True,
        "preregistration_manifest_sha256": "d" * 64,
        "redaction_valid": True,
        "replay_valid": True,
        "statistics_sha256": "e" * 64,
        "terminal": "DEVELOPMENT_FLOOD_CAUSAL_EXPLANATION_SURVIVES",
        "seed_evidence": [
            {
                "seed_id": seed_id,
                "identity_sha256": str(index + 1) * 64,
                "report_sha256": str(index + 4) * 64,
                "source_report_path": f"private/{seed_id}/report.json",
                "terminal": "DEVELOPMENT_FLOOD_FALSIFICATION_SEED_COMPLETED",
            }
            for index, seed_id in enumerate(SEEDS)
        ],
        "statistics": {
            "schema_version": "flood-falsification-statistics-v1.1",
            "conditions": conditions,
            "causal_rules": [
                {
                    "rule_id": "ZERO_OVERLAP_USEFUL_HITS_ZERO",
                    "observed_values": [useful_hits[2]],
                    "passed": True,
                },
                {
                    "rule_id": "USEFUL_HITS_NONINCREASING",
                    "observed_values": useful_hits,
                    "passed": True,
                },
                {
                    "rule_id": "USEFUL_HITS_ENDPOINT_STRICT",
                    "observed_values": [useful_hits[0], useful_hits[2]],
                    "passed": True,
                },
                {
                    "rule_id": "STEP_ADVANTAGE_NONINCREASING",
                    "observed_values": advantages,
                    "passed": True,
                },
                {
                    "rule_id": "STEP_ADVANTAGE_ENDPOINT_STRICT",
                    "observed_values": [advantages[0], advantages[2]],
                    "passed": True,
                },
                {
                    "rule_id": "OUTSIDE_NEGATIVE_TRANSFER_ZERO",
                    "observed_values": [0],
                    "passed": True,
                },
            ],
            "outside_negative_transfer_count": 0,
            "ordinary_rejection_counts": [],
            "compute": {
                "physical": {
                    "calls": 12432,
                    "accounted_tokens": 1243200,
                    "reserved_tokens": 15912960,
                },
                "full_charge_sum": {
                    "calls": 18576,
                    "accounted_tokens": 1857600,
                    "reserved_tokens": 23777280,
                },
                "shared_t0_saved": {
                    "calls": 6144,
                    "accounted_tokens": 614400,
                    "reserved_tokens": 7864320,
                },
                "reserved_tokens_reporting_only": True,
                "total_token_gate": "none",
            },
        },
    }


class ShiftedExportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.source_path = self.root / ("a" * 64) / "FLOOD_FALSIFICATION_AGGREGATE_REPORT.json"
        self.source_path.parent.mkdir()
        self.source_path.write_text(
            json.dumps(_aggregate(), sort_keys=True, separators=(",", ":")),
            encoding="utf-8",
        )
        self.output_dir = self.root / "public"

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_export_has_exact_public_files_and_144_rows(self) -> None:
        self.assertIsNotNone(export_snapshot)
        exported = export_snapshot(self.source_path, self.output_dir)
        self.assertEqual(
            set(exported),
            {
                "evidence_identity.json",
                "per_observation_results.csv",
                "per_seed_summaries.json",
                "public_preregistration.json",
                "reported_results.json",
                "public_manifest.json",
            },
        )
        with (self.output_dir / "per_observation_results.csv").open(
            newline="", encoding="utf-8"
        ) as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 144)
        self.assertEqual(rows[0]["condition"], "overlap_100")
        self.assertEqual(rows[-1]["condition"], "overlap_0")

    def test_export_drops_private_and_execution_identifiers(self) -> None:
        self.assertIsNotNone(export_snapshot)
        export_snapshot(self.source_path, self.output_dir)
        serialized = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(self.output_dir.iterdir())
            if path.suffix in {".json", ".csv"}
        )
        for forbidden in (
            "source_report_path",
            "t0_world_id",
            "revealed_world_id",
            "request_id",
            "prompt",
            "/" + "Users" + "/",
            "flood-harness" + "/.worktrees",
        ):
            self.assertNotIn(forbidden, serialized)

    def test_export_rejects_an_incomplete_matrix(self) -> None:
        self.assertIsNotNone(export_snapshot)
        aggregate = _aggregate()
        aggregate["statistics"]["conditions"][0]["paired_records"].pop()
        self.source_path.write_text(
            json.dumps(aggregate, sort_keys=True, separators=(",", ":")),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "shifted aggregate shape is invalid"):
            export_snapshot(self.source_path, self.output_dir)


if __name__ == "__main__":
    unittest.main()
