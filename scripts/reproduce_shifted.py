#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Recompute the controlled-overlap Flood results from public files only."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple


ROOT = Path(__file__).resolve().parents[1]
ARTIFACT_DIR = ROOT / "artifact" / "shifted_overlap_v1_1"
ARMS = ("flood", "on_demand", "cold")
NUMERIC_FIELDS = (
    "post_reveal_calls",
    "post_reveal_task_steps",
    "post_reveal_tokens",
    "failed_probes",
)
COMPUTE_FIELDS = ("calls", "accounted_tokens", "reserved_tokens")
EVIDENCE_BOUNDARY = {
    "cleanup_valid": True,
    "disjointness_valid": True,
    "evidence_class": "DEVELOPMENT_EVIDENCE",
    "fog_integration": False,
    "formal_evidence": False,
    "permissions_valid": True,
    "redaction_valid": True,
    "replay_valid": True,
    "terminal": "DEVELOPMENT_FLOOD_CAUSAL_EXPLANATION_SURVIVES",
}


def _load_json(root: Path, name: str) -> Dict[str, Any]:
    with (root / name).open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"{name} must contain a JSON object")
    return value


def _parse_bool(value: str, field: str) -> bool:
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise ValueError(f"{field} must be True or False")


def _parse_nonnegative_int(value: str, field: str) -> int:
    try:
        parsed = int(value)
    except ValueError as error:
        raise ValueError(f"{field} must be an integer") from error
    if parsed < 0:
        raise ValueError(f"{field} must be nonnegative")
    return parsed


def _load_rows(root: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with (root / "per_observation_results.csv").open(
        newline="", encoding="utf-8"
    ) as handle:
        for raw in csv.DictReader(handle):
            row: Dict[str, Any] = {
                "condition": raw["condition"],
                "seed_id": raw["seed_id"],
                "position": _parse_nonnegative_int(raw["position"], "position"),
                "original_execution_index": _parse_nonnegative_int(
                    raw["original_execution_index"], "original_execution_index"
                ),
                "origin": raw["origin"],
                "flood_hit_class": raw["flood_hit_class"],
            }
            for arm in ARMS:
                row[f"{arm}_final_success"] = _parse_bool(
                    raw[f"{arm}_final_success"], f"{arm}_final_success"
                )
                for field in NUMERIC_FIELDS:
                    row[f"{arm}_{field}"] = _parse_nonnegative_int(
                        raw[f"{arm}_{field}"], f"{arm}_{field}"
                    )
            rows.append(row)
    return rows


def useful_hit(row: Mapping[str, object]) -> int:
    """Return one exactly when Flood reused admitted pre-reveal work."""

    return int(row["flood_hit_class"] != "miss")


def step_advantage(row: Mapping[str, object]) -> int:
    """Return Cold minus Flood post-reveal task steps for one paired task."""

    return int(row["cold_post_reveal_task_steps"]) - int(
        row["flood_post_reveal_task_steps"]
    )


def outside_negative_transfer(row: Mapping[str, object]) -> int:
    """Count an outside task solved by Cold but not by Flood."""

    return int(
        row["origin"] == "outside"
        and row["cold_final_success"] is True
        and row["flood_final_success"] is False
    )


def _sum_compute(records: Iterable[Mapping[str, object]]) -> Dict[str, int]:
    records = list(records)
    return {
        field: sum(int(record[field]) for record in records)
        for field in COMPUTE_FIELDS
    }


def _subtract_compute(
    minuend: Mapping[str, object], subtrahend: Mapping[str, object]
) -> Dict[str, int]:
    return {
        field: int(minuend[field]) - int(subtrahend[field])
        for field in COMPUTE_FIELDS
    }


def _validate_and_index_rows(
    rows: Sequence[Mapping[str, object]],
    conditions: Sequence[str],
    seeds: Sequence[str],
    world_count: int,
    execution_orders: Sequence[Sequence[str]],
) -> Dict[Tuple[str, str, int], Mapping[str, object]]:
    indexed: Dict[Tuple[str, str, int], Mapping[str, object]] = {}
    for row in rows:
        key = (str(row["condition"]), str(row["seed_id"]), int(row["position"]))
        if key in indexed:
            raise ValueError(f"duplicate observation key: {key}")
        indexed[key] = row

    expected = {
        (condition, seed, position)
        for condition in conditions
        for seed in seeds
        for position in range(world_count)
    }
    if set(indexed) != expected:
        raise ValueError("observations do not form the frozen 3x3x16 matrix")

    for seed_index, seed in enumerate(seeds):
        execution_order = list(execution_orders[seed_index])
        if sorted(execution_order) != sorted(conditions):
            raise ValueError("each execution order must contain every condition once")
        for condition in conditions:
            expected_execution_index = execution_order.index(condition)
            for position in range(world_count):
                row = indexed[(condition, seed, position)]
                if int(row["original_execution_index"]) != expected_execution_index:
                    raise ValueError("original execution index differs from frozen order")
                expected_origin = (
                    "t0"
                    if condition == "overlap_100"
                    or (condition == "overlap_50" and position % 2 == 0)
                    else "outside"
                )
                if row["origin"] != expected_origin:
                    raise ValueError("origin differs from the frozen overlap construction")
                hit_class = str(row["flood_hit_class"])
                if expected_origin == "outside" and hit_class != "miss":
                    raise ValueError("outside observations must be Flood misses")
                if expected_origin == "t0" and hit_class not in {
                    "checkpoint_hit",
                    "completion_hit",
                }:
                    raise ValueError("T0 observations must be admitted Flood hits")
    return indexed


def _arm_summary(rows: Sequence[Mapping[str, object]], arm: str) -> Dict[str, int]:
    return {
        "failed_probes": sum(int(row[f"{arm}_failed_probes"]) for row in rows),
        "post_reveal_calls": sum(
            int(row[f"{arm}_post_reveal_calls"]) for row in rows
        ),
        "post_reveal_task_steps": sum(
            int(row[f"{arm}_post_reveal_task_steps"]) for row in rows
        ),
        "post_reveal_tokens": sum(
            int(row[f"{arm}_post_reveal_tokens"]) for row in rows
        ),
        "success_count": sum(bool(row[f"{arm}_final_success"]) for row in rows),
    }


def _rules(useful_hits: Sequence[int], advantages: Sequence[int], negative: int):
    definitions = (
        ("ZERO_OVERLAP_USEFUL_HITS_ZERO", [useful_hits[-1]], useful_hits[-1] == 0),
        (
            "USEFUL_HITS_NONINCREASING",
            list(useful_hits),
            all(left >= right for left, right in zip(useful_hits, useful_hits[1:])),
        ),
        (
            "USEFUL_HITS_ENDPOINT_STRICT",
            [useful_hits[0], useful_hits[-1]],
            useful_hits[0] > useful_hits[-1],
        ),
        (
            "STEP_ADVANTAGE_NONINCREASING",
            list(advantages),
            all(left >= right for left, right in zip(advantages, advantages[1:])),
        ),
        (
            "STEP_ADVANTAGE_ENDPOINT_STRICT",
            [advantages[0], advantages[-1]],
            advantages[0] > advantages[-1],
        ),
        ("OUTSIDE_NEGATIVE_TRANSFER_ZERO", [negative], negative == 0),
    )
    return [
        {"observed_values": observed, "passed": passed, "rule_id": rule_id}
        for rule_id, observed, passed in definitions
    ]


def reproduce(artifact_dir: Path = ARTIFACT_DIR) -> Dict[str, Any]:
    """Recompute all locked v2 results from public sanitized files only."""

    prereg = _load_json(artifact_dir, "public_preregistration.json")
    summaries = _load_json(artifact_dir, "per_seed_summaries.json")
    identity = _load_json(artifact_dir, "evidence_identity.json")
    conditions = list(prereg["condition_order"])
    seeds = list(prereg["seed_order"])
    world_count = int(prereg["world_count"])
    if conditions != ["overlap_100", "overlap_50", "overlap_0"]:
        raise ValueError("condition order is not the frozen overlap order")
    if len(seeds) != 3 or world_count != 16:
        raise ValueError("seed or world count differs from the frozen design")
    expected_rule_ids = [
        "ZERO_OVERLAP_USEFUL_HITS_ZERO",
        "USEFUL_HITS_NONINCREASING",
        "USEFUL_HITS_ENDPOINT_STRICT",
        "STEP_ADVANTAGE_NONINCREASING",
        "STEP_ADVANTAGE_ENDPOINT_STRICT",
        "OUTSIDE_NEGATIVE_TRANSFER_ZERO",
        "ALL_USEFUL_HITS_RECEIPT_BOUND",
    ]
    if prereg["causal_rule_ids"] != expected_rule_ids:
        raise ValueError("causal rule order differs from the frozen manifest")

    rows = _load_rows(artifact_dir)
    indexed = _validate_and_index_rows(
        rows,
        conditions,
        seeds,
        world_count,
        prereg["condition_execution_order"],
    )

    summary_rows = summaries["seed_condition_summaries"]
    summary_index = {
        (item["condition"], item["seed_id"]): item for item in summary_rows
    }
    expected_summary_keys = {
        (condition, seed) for condition in conditions for seed in seeds
    }
    if len(summary_index) != len(summary_rows) or set(summary_index) != expected_summary_keys:
        raise ValueError("seed summaries do not form the frozen 3x3 matrix")

    condition_results: List[Dict[str, Any]] = []
    useful_totals: List[int] = []
    advantage_totals: List[int] = []
    outside_negative_total = 0
    for condition in conditions:
        condition_rows = [
            indexed[(condition, seed, position)]
            for seed in seeds
            for position in range(world_count)
        ]
        useful_total = sum(useful_hit(row) for row in condition_rows)
        advantage_total = sum(step_advantage(row) for row in condition_rows)
        condition_negative = sum(
            outside_negative_transfer(row) for row in condition_rows
        )
        useful_totals.append(useful_total)
        advantage_totals.append(advantage_total)
        outside_negative_total += condition_negative

        condition_seed_summaries = [
            summary_index[(condition, seed)] for seed in seeds
        ]
        condition_compute = {
            name: _sum_compute(item["compute"][name] for item in condition_seed_summaries)
            for name in ("condition_t1", "full_charge", "shared_t0")
        }
        result: Dict[str, Any] = {
            arm: _arm_summary(condition_rows, arm) for arm in ARMS
        }
        result.update(
            {
                "compute": condition_compute,
                "condition": condition,
                "outside_negative_transfer_count": condition_negative,
                "step_advantage": advantage_total,
                "useful_hits": useful_total,
            }
        )

        for seed, seed_summary in zip(seeds, condition_seed_summaries):
            seed_rows = [
                indexed[(condition, seed, position)]
                for position in range(world_count)
            ]
            for arm in ARMS:
                if seed_summary[arm] != _arm_summary(seed_rows, arm):
                    raise ValueError("seed arm summary differs from public observations")
            if int(seed_summary["useful_hits"]) != sum(
                useful_hit(row) for row in seed_rows
            ):
                raise ValueError("seed useful-hit count differs from observations")
            if int(seed_summary["step_advantage"]) != sum(
                step_advantage(row) for row in seed_rows
            ):
                raise ValueError("seed step advantage differs from observations")
            if int(seed_summary["outside_negative_transfer_count"]) != sum(
                outside_negative_transfer(row) for row in seed_rows
            ):
                raise ValueError("seed negative-transfer count differs from observations")
        condition_results.append(result)

    shared_by_seed = []
    for seed in seeds:
        records = [summary_index[(condition, seed)]["compute"]["shared_t0"] for condition in conditions]
        if any(record != records[0] for record in records[1:]):
            raise ValueError("shared T0 compute differs across conditions for one seed")
        shared_by_seed.append(records[0])
    shared_once = _sum_compute(shared_by_seed)
    all_t1 = _sum_compute(
        item["compute"]["condition_t1"] for item in summary_rows
    )
    physical = {
        field: shared_once[field] + all_t1[field] for field in COMPUTE_FIELDS
    }
    full_charge_sum = _sum_compute(
        item["compute"]["full_charge"] for item in summary_rows
    )
    shared_t0_saved = _subtract_compute(full_charge_sum, physical)

    all_receipt_bound = all(
        bool(item["all_useful_hits_receipt_bound"]) for item in summary_rows
    )
    rules = _rules(useful_totals, advantage_totals, outside_negative_total)
    return {
        "all_useful_hits_receipt_bound": all_receipt_bound,
        "causal_rules": rules,
        "compute": {
            "full_charge_sum": full_charge_sum,
            "physical": physical,
            "reserved_tokens_reporting_only": True,
            "shared_t0_saved": shared_t0_saved,
            "total_token_gate": "none",
        },
        "conditions": condition_results,
        "evidence_boundary": EVIDENCE_BOUNDARY,
        "ordinary_rejection_counts": summaries["ordinary_rejection_counts"],
        "outside_negative_transfer_count": outside_negative_total,
        "provenance": identity,
        "schema_version": "flood-shifted-public-reproduction-v1",
        "study_name": summaries["study_name"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true", help="print recomputed JSON")
    parser.add_argument(
        "--check",
        action="store_true",
        help="compare recomputed values with the locked public report",
    )
    args = parser.parse_args()
    results = reproduce()
    if args.check:
        locked = _load_json(ARTIFACT_DIR, "reported_results.json")
        if locked != results:
            print("FAIL: shifted-overlap locked report differs from recomputation")
            return 1
        print("PASS: shifted-overlap locked report matches recomputation")
    elif args.json:
        print(json.dumps(results, indent=2, sort_keys=True, ensure_ascii=False))
    else:
        print("PASS: recomputed the public controlled-overlap results")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
