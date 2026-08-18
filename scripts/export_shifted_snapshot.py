#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Export an allowlisted public snapshot from one sealed Flood v1.1 aggregate."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any


PUBLIC_CONDITIONS = ("overlap_100", "overlap_50", "overlap_0")
PUBLIC_SEEDS = ("fals_seed_01", "fals_seed_02", "fals_seed_03")
PUBLIC_ARMS = ("flood", "on_demand", "cold")
PUBLIC_EXECUTION_ORDERS = (
    PUBLIC_CONDITIONS,
    ("overlap_50", "overlap_0", "overlap_100"),
    ("overlap_0", "overlap_100", "overlap_50"),
)
PUBLIC_RULE_IDS = (
    "ZERO_OVERLAP_USEFUL_HITS_ZERO",
    "USEFUL_HITS_NONINCREASING",
    "USEFUL_HITS_ENDPOINT_STRICT",
    "STEP_ADVANTAGE_NONINCREASING",
    "STEP_ADVANTAGE_ENDPOINT_STRICT",
    "OUTSIDE_NEGATIVE_TRANSFER_ZERO",
    "ALL_USEFUL_HITS_RECEIPT_BOUND",
)
OUTCOME_FIELDS = (
    "final_success",
    "post_reveal_calls",
    "post_reveal_task_steps",
    "post_reveal_tokens",
    "failed_probes",
)
CSV_FIELDS = (
    "condition",
    "seed_id",
    "position",
    "original_execution_index",
    "origin",
    "flood_hit_class",
    *(f"{arm}_{field}" for arm in PUBLIC_ARMS for field in OUTCOME_FIELDS),
)


def _fail() -> None:
    raise ValueError("shifted aggregate shape is invalid") from None


def _json_bytes(value: object) -> bytes:
    return (
        json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    ).encode("utf-8")


def _is_hex(value: object, length: int) -> bool:
    return (
        type(value) is str
        and len(value) == length
        and all(character in "0123456789abcdef" for character in value)
    )


def _exact_dict(value: object) -> dict[str, Any]:
    if type(value) is not dict:
        _fail()
    return value


def _exact_list(value: object, length: int | None = None) -> list[Any]:
    if type(value) is not list or (length is not None and len(value) != length):
        _fail()
    return value


def _safe_arm(value: object) -> dict[str, object]:
    source = _exact_dict(value)
    result: dict[str, object] = {}
    for field in OUTCOME_FIELDS:
        item = source.get(field)
        if field == "final_success":
            if type(item) is not bool:
                _fail()
        elif type(item) is not int or item < 0:
            _fail()
        result[field] = item
    return result


def _safe_arm_summary(value: object) -> dict[str, int]:
    source = _exact_dict(value)
    fields = (
        "success_count",
        "post_reveal_calls",
        "post_reveal_task_steps",
        "post_reveal_tokens",
        "failed_probes",
    )
    result: dict[str, int] = {}
    for field in fields:
        item = source.get(field)
        if type(item) is not int or item < 0:
            _fail()
        result[field] = item
    return result


def _safe_ledger(value: object) -> dict[str, int]:
    source = _exact_dict(value)
    result: dict[str, int] = {}
    for field in ("calls", "accounted_tokens", "reserved_tokens"):
        item = source.get(field)
        if type(item) is not int or item < 0:
            _fail()
        result[field] = item
    return result


def _safe_compute(value: object) -> dict[str, dict[str, int]]:
    source = _exact_dict(value)
    return {
        key: _safe_ledger(source.get(key))
        for key in ("shared_t0", "condition_t1", "full_charge")
    }


def _safe_rejections(value: object) -> list[dict[str, object]]:
    allowed = (
        "seed_id",
        "condition",
        "arm",
        "effect_stage",
        "rejection_stage",
        "rejection_code",
        "count",
    )
    result: list[dict[str, object]] = []
    for raw in _exact_list(value):
        source = _exact_dict(raw)
        item = {key: source.get(key) for key in allowed}
        if (
            item["seed_id"] not in PUBLIC_SEEDS
            or item["condition"] not in (*PUBLIC_CONDITIONS, None)
            or type(item["arm"]) is not str
            or type(item["effect_stage"]) is not str
            or type(item["rejection_stage"]) is not str
            or type(item["rejection_code"]) is not str
            or type(item["count"]) is not int
            or int(item["count"]) < 1
        ):
            _fail()
        result.append(item)
    return result


def _expected_origin(condition: str, position: int) -> str:
    if condition == "overlap_100":
        return "t0"
    if condition == "overlap_50" and position % 2 == 0:
        return "t0"
    return "outside"


def _safe_seed_summary(
    value: object,
    *,
    condition: str,
    seed_id: str,
    execution_index: int,
) -> dict[str, object]:
    source = _exact_dict(value)
    integer_fields = (
        "original_execution_index",
        "useful_hits",
        "step_advantage",
        "outside_negative_transfer_count",
    )
    if (
        source.get("seed_id") != seed_id
        or source.get("condition") != condition
        or source.get("original_execution_index") != execution_index
        or any(type(source.get(field)) is not int for field in integer_fields)
        or type(source.get("all_useful_hits_receipt_bound")) is not bool
    ):
        _fail()
    return {
        "seed_id": seed_id,
        "condition": condition,
        "original_execution_index": execution_index,
        "useful_hits": source["useful_hits"],
        "step_advantage": source["step_advantage"],
        "outside_negative_transfer_count": source[
            "outside_negative_transfer_count"
        ],
        "all_useful_hits_receipt_bound": source[
            "all_useful_hits_receipt_bound"
        ],
        "flood": _safe_arm_summary(source.get("flood")),
        "on_demand": _safe_arm_summary(source.get("on_demand")),
        "cold": _safe_arm_summary(source.get("cold")),
        "compute": _safe_compute(source.get("compute")),
    }


def _safe_condition(
    value: object,
    *,
    expected_condition: str,
) -> tuple[list[dict[str, object]], list[dict[str, object]], dict[str, object]]:
    source = _exact_dict(value)
    if source.get("condition") != expected_condition:
        _fail()
    raw_summaries = _exact_list(source.get("per_seed_summaries"), 3)
    summaries = [
        _safe_seed_summary(
            raw,
            condition=expected_condition,
            seed_id=seed_id,
            execution_index=PUBLIC_EXECUTION_ORDERS[seed_index].index(
                expected_condition
            ),
        )
        for seed_index, (seed_id, raw) in enumerate(
            zip(PUBLIC_SEEDS, raw_summaries)
        )
    ]
    execution_indices = {
        str(item["seed_id"]): int(item["original_execution_index"])
        for item in summaries
    }

    rows: list[dict[str, object]] = []
    keys: list[tuple[str, int]] = []
    for raw in _exact_list(source.get("paired_records"), 48):
        record = _exact_dict(raw)
        seed_id = record.get("seed_id")
        observation = _exact_dict(record.get("observation"))
        position = observation.get("position")
        if (
            seed_id not in PUBLIC_SEEDS
            or type(position) is not int
            or not 0 <= position < 16
            or observation.get("origin") != _expected_origin(
                expected_condition, position
            )
            or type(observation.get("flood_hit_class")) is not str
        ):
            _fail()
        row: dict[str, object] = {
            "condition": expected_condition,
            "seed_id": seed_id,
            "position": position,
            "original_execution_index": execution_indices[str(seed_id)],
            "origin": observation["origin"],
            "flood_hit_class": observation["flood_hit_class"],
        }
        for arm in PUBLIC_ARMS:
            outcome = _safe_arm(observation.get(arm))
            for field, item in outcome.items():
                row[f"{arm}_{field}"] = item
        rows.append(row)
        keys.append((str(seed_id), position))

    expected_keys = [
        (seed_id, position) for seed_id in PUBLIC_SEEDS for position in range(16)
    ]
    if keys != expected_keys:
        _fail()

    condition_result = {
        "condition": expected_condition,
        "useful_hits": source.get("useful_hits"),
        "step_advantage": source.get("step_advantage"),
        "outside_negative_transfer_count": source.get(
            "outside_negative_transfer_count"
        ),
        "flood": _safe_arm_summary(source.get("flood")),
        "on_demand": _safe_arm_summary(source.get("on_demand")),
        "cold": _safe_arm_summary(source.get("cold")),
        "compute": _safe_compute(source.get("compute")),
    }
    if any(
        type(condition_result[field]) is not int
        for field in (
            "useful_hits",
            "step_advantage",
            "outside_negative_transfer_count",
        )
    ):
        _fail()
    return rows, summaries, condition_result


def _safe_rules(value: object) -> list[dict[str, object]]:
    raw_rules = _exact_list(value, 6)
    expected_ids = PUBLIC_RULE_IDS[:6]
    result: list[dict[str, object]] = []
    for expected_id, raw in zip(expected_ids, raw_rules):
        source = _exact_dict(raw)
        values = source.get("observed_values")
        if (
            source.get("rule_id") != expected_id
            or type(values) is not list
            or not values
            or any(type(item) is not int for item in values)
            or type(source.get("passed")) is not bool
        ):
            _fail()
        result.append(
            {
                "rule_id": expected_id,
                "observed_values": values,
                "passed": source["passed"],
            }
        )
    return result


def _safe_global_compute(value: object) -> dict[str, object]:
    source = _exact_dict(value)
    return {
        "physical": _safe_ledger(source.get("physical")),
        "full_charge_sum": _safe_ledger(source.get("full_charge_sum")),
        "shared_t0_saved": _safe_ledger(source.get("shared_t0_saved")),
        "reserved_tokens_reporting_only": source.get(
            "reserved_tokens_reporting_only"
        ),
        "total_token_gate": source.get("total_token_gate"),
    }


def _write_json(path: Path, value: object) -> None:
    path.write_bytes(_json_bytes(value))


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def export_snapshot(source_path: Path, output_dir: Path) -> tuple[str, ...]:
    """Export exact public fields from one sealed v1.1 aggregate."""
    try:
        raw = source_path.read_bytes()
        aggregate = _exact_dict(json.loads(raw))
        aggregate_identity = source_path.parent.name
        if (
            aggregate.get("schema_version")
            != "flood-falsification-aggregate-report-v1.1"
            or aggregate.get("evidence_class") != "DEVELOPMENT_EVIDENCE"
            or aggregate.get("terminal")
            != "DEVELOPMENT_FLOOD_CAUSAL_EXPLANATION_SURVIVES"
            or not _is_hex(aggregate_identity, 64)
            or not _is_hex(aggregate.get("cohort_identity_sha256"), 64)
            or not _is_hex(aggregate.get("preregistration_manifest_sha256"), 64)
            or not _is_hex(aggregate.get("statistics_sha256"), 64)
            or not _is_hex(aggregate.get("implementation_commit"), 40)
        ):
            _fail()

        statistics = _exact_dict(aggregate.get("statistics"))
        raw_conditions = _exact_list(statistics.get("conditions"), 3)
        rows: list[dict[str, object]] = []
        seed_summaries: list[dict[str, object]] = []
        condition_results: list[dict[str, object]] = []
        for condition, raw_condition in zip(PUBLIC_CONDITIONS, raw_conditions):
            condition_rows, summaries, result = _safe_condition(
                raw_condition, expected_condition=condition
            )
            rows.extend(condition_rows)
            seed_summaries.extend(summaries)
            condition_results.append(result)

        seed_evidence: list[dict[str, object]] = []
        for seed_id, raw_seed in zip(
            PUBLIC_SEEDS,
            _exact_list(aggregate.get("seed_evidence"), 3),
        ):
            seed = _exact_dict(raw_seed)
            if (
                seed.get("seed_id") != seed_id
                or not _is_hex(seed.get("identity_sha256"), 64)
                or not _is_hex(seed.get("report_sha256"), 64)
                or type(seed.get("terminal")) is not str
            ):
                _fail()
            seed_evidence.append(
                {
                    "seed_id": seed_id,
                    "identity_sha256": seed["identity_sha256"],
                    "report_sha256": seed["report_sha256"],
                    "terminal": seed["terminal"],
                }
            )

        causal_rules = _safe_rules(statistics.get("causal_rules"))
        rejections = _safe_rejections(statistics.get("ordinary_rejection_counts"))
        global_compute = _safe_global_compute(statistics.get("compute"))
        if (
            type(global_compute["reserved_tokens_reporting_only"]) is not bool
            or type(global_compute["total_token_gate"]) is not str
            or type(statistics.get("outside_negative_transfer_count")) is not int
        ):
            _fail()

        evidence_identity = {
            "schema_version": "flood-shifted-evidence-identity-v1",
            "aggregate_identity_sha256": aggregate_identity,
            "aggregate_report_sha256": hashlib.sha256(raw).hexdigest(),
            "cohort_identity_sha256": aggregate["cohort_identity_sha256"],
            "implementation_commit": aggregate["implementation_commit"],
            "preregistration_manifest_sha256": aggregate[
                "preregistration_manifest_sha256"
            ],
            "statistics_sha256": aggregate["statistics_sha256"],
            "seed_evidence": seed_evidence,
        }
        public_preregistration = {
            "schema_version": "flood-falsification-public-preregistration-v1.1",
            "source_manifest_sha256": aggregate[
                "preregistration_manifest_sha256"
            ],
            "study_name": (
                "Flood Falsification Study v1.1 — Shifted Future Space "
                "Integrity Repair"
            ),
            "seed_order": list(PUBLIC_SEEDS),
            "condition_order": list(PUBLIC_CONDITIONS),
            "condition_execution_order": [list(item) for item in PUBLIC_EXECUTION_ORDERS],
            "world_count": 16,
            "arms": ["flood_64", "on_demand_64", "cold_1"],
            "width": 64,
            "t0_calls_per_seed": 1024,
            "t1_initial_calls_per_condition": 1040,
            "t1_optional_calls_per_condition": 32,
            "maximum_t1_calls_per_condition": 1072,
            "mandatory_calls_per_seed": 4144,
            "maximum_calls_per_seed": 4240,
            "retry_count": 0,
            "resume_count": 0,
            "replacement_count": 0,
            "borrowing_count": 0,
            "outlier_policy": "none",
            "missing_data_policy": "integrity_uncertainty_aborts",
            "ordinary_rejection_policy": (
                "evidence_complete_model_output_rejection_continues"
            ),
            "causal_rule_ids": list(PUBLIC_RULE_IDS),
            "public_model_id": "deepseek-v4-flash",
        }
        per_seed = {
            "schema_version": "flood-shifted-seed-summaries-v1",
            "study_name": public_preregistration["study_name"],
            "source": evidence_identity,
            "seed_condition_summaries": seed_summaries,
            "ordinary_rejection_counts": rejections,
        }
        evidence_boundary = {
            "terminal": aggregate["terminal"],
            "evidence_class": aggregate["evidence_class"],
            "formal_evidence": aggregate.get("formal_evidence"),
            "fog_integration": aggregate.get("fog_integration"),
            "replay_valid": aggregate.get("replay_valid"),
            "cleanup_valid": aggregate.get("cleanup_valid"),
            "permissions_valid": aggregate.get("permissions_valid"),
            "redaction_valid": aggregate.get("redaction_valid"),
            "disjointness_valid": aggregate.get("disjointness_valid"),
        }
        if any(type(value) is not bool for value in list(evidence_boundary.values())[2:]):
            _fail()
        reported_results = {
            "schema_version": "flood-shifted-public-reproduction-v1",
            "study_name": public_preregistration["study_name"],
            "evidence_boundary": evidence_boundary,
            "provenance": evidence_identity,
            "conditions": condition_results,
            "causal_rules": causal_rules,
            "all_useful_hits_receipt_bound": all(
                bool(item["all_useful_hits_receipt_bound"])
                for item in seed_summaries
            ),
            "outside_negative_transfer_count": statistics[
                "outside_negative_transfer_count"
            ],
            "ordinary_rejection_counts": rejections,
            "compute": global_compute,
        }
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        _fail()

    output_dir.mkdir(parents=True, exist_ok=False)
    _write_json(output_dir / "evidence_identity.json", evidence_identity)
    _write_csv(output_dir / "per_observation_results.csv", rows)
    _write_json(output_dir / "per_seed_summaries.json", per_seed)
    _write_json(output_dir / "public_preregistration.json", public_preregistration)
    _write_json(output_dir / "reported_results.json", reported_results)

    manifest_files = []
    for name in (
        "evidence_identity.json",
        "per_observation_results.csv",
        "per_seed_summaries.json",
        "public_preregistration.json",
        "reported_results.json",
    ):
        payload = (output_dir / name).read_bytes()
        manifest_files.append(
            {
                "path": name,
                "bytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
            }
        )
    _write_json(
        output_dir / "public_manifest.json",
        {
            "schema_version": "flood-shifted-public-manifest-v1",
            "artifact_version": "2.0.0-preprint",
            "release_scope": (
                "Sanitized analysis artifact for the controlled-overlap "
                "three-seed development study"
            ),
            "source_evidence": evidence_identity,
            "files": manifest_files,
        },
    )
    return tuple(path.name for path in sorted(output_dir.iterdir()))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-aggregate", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    export_snapshot(args.source_aggregate, args.output_dir)
    print("PASS: wrote allowlisted shifted-overlap snapshot")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
