#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Recompute the public Flood v1 results from sanitized artifact rows."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import median
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[1]
ARTIFACT_DIR = ROOT / "artifact"
ARMS = ("cold", "flood", "on_demand")


def _load_rows() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with (ARTIFACT_DIR / "per_world_results.csv").open(newline="", encoding="utf-8") as handle:
        for raw in csv.DictReader(handle):
            rows.append(
                {
                    "seed_id": raw["seed_id"],
                    "position": int(raw["position"]),
                    "world_id": raw["world_id"],
                    "flood_hit_class": raw["flood_hit_class"],
                    "arm": raw["arm"],
                    "final_success": raw["final_success"].lower() == "true",
                    "post_reveal_calls": int(raw["post_reveal_calls"]),
                    "post_reveal_task_steps": int(raw["post_reveal_task_steps"]),
                    "post_reveal_tokens": int(raw["post_reveal_tokens"]),
                    "failed_probes": int(raw["failed_probes"]),
                    "time_to_correct_seconds": float(raw["time_to_correct_seconds"]),
                }
            )
    return rows


def _load_json(name: str) -> dict[str, Any]:
    with (ARTIFACT_DIR / name).open(encoding="utf-8") as handle:
        return json.load(handle)


def _sum_nested(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for record in records:
        for key, value in record.items():
            if isinstance(value, dict):
                nested = result.setdefault(key, {})
                summed = _sum_nested([nested, value])
                result[key] = summed
            elif isinstance(value, int):
                result[key] = int(result.get(key, 0)) + value
    return result


def _rounded_latency(values: list[float]) -> dict[str, Any]:
    ordered = sorted(values)
    midpoint = len(ordered) // 2
    lower = ordered[:midpoint]
    upper = ordered[midpoint:]
    return {
        "median": round(median(ordered), 2),
        "iqr": [round(median(lower), 2), round(median(upper), 2)],
        "range": [round(ordered[0], 2), round(ordered[-1], 2)],
    }


def _exact_sign_flip(differences: list[int]) -> dict[str, int]:
    observed = sum(differences)
    extreme = 0
    for assignment in range(1 << len(differences)):
        statistic = sum(
            difference if assignment & (1 << index) else -difference
            for index, difference in enumerate(differences)
        )
        if statistic >= observed:
            extreme += 1
    return {
        "observed_statistic": observed,
        "extreme_assignments": extreme,
        "total_assignments": 1 << len(differences),
    }


def reproduce() -> dict[str, Any]:
    rows = _load_rows()
    manifest = _load_json("preregistration_manifest.json")
    summaries = _load_json("per_seed_summaries.json")

    expected_seeds = manifest["seed_order"]
    expected_positions = range(1, manifest["world_count"] + 1)
    indexed = {(row["seed_id"], row["position"], row["arm"]): row for row in rows}
    expected_keys = {
        (seed_id, position, arm)
        for seed_id in expected_seeds
        for position in expected_positions
        for arm in ARMS
    }
    if set(indexed) != expected_keys:
        raise ValueError("sanitized rows do not form the frozen seed-position-arm matrix")

    by_arm = {arm: [row for row in rows if row["arm"] == arm] for arm in ARMS}
    post_reveal_fields = {
        "model_calls": "post_reveal_calls",
        "task_steps": "post_reveal_task_steps",
        "accounted_tokens": "post_reveal_tokens",
        "failed_probes": "failed_probes",
    }
    post_reveal = {
        public_name: {
            arm: sum(row[source_name] for row in by_arm[arm])
            for arm in ARMS
        }
        for public_name, source_name in post_reveal_fields.items()
    }

    position_differences: dict[str, list[int]] = {}
    for baseline in ("cold", "on_demand"):
        position_differences[baseline] = [
            sum(
                indexed[(seed_id, position, baseline)]["post_reveal_task_steps"]
                - indexed[(seed_id, position, "flood")]["post_reveal_task_steps"]
                for seed_id in expected_seeds
            )
            for position in expected_positions
        ]

    seed_records = summaries["seeds"]
    width_totals: dict[int, dict[str, int]] = defaultdict(
        lambda: {"useful_hits": 0, "counterfactual_post_reveal_task_steps": 0}
    )
    for seed in seed_records:
        for prefix in seed["prefix_summaries"]:
            width = int(prefix["width"])
            width_totals[width]["useful_hits"] += int(prefix["useful_hits"])
            width_totals[width]["counterfactual_post_reveal_task_steps"] += int(
                prefix["counterfactual_post_reveal_task_steps"]
            )

    return {
        "schema_version": "flood-v1-public-reproduction-v1",
        "study_name": summaries["study_name"],
        "evidence_boundary": summaries["evidence_boundary"],
        "worlds_per_arm": len(by_arm["flood"]),
        "successes": {
            arm: sum(row["final_success"] for row in by_arm[arm])
            for arm in ARMS
        },
        "post_reveal": post_reveal,
        "exact_tests": {
            "cold_minus_flood": _exact_sign_flip(position_differences["cold"]),
            "on_demand_minus_flood": _exact_sign_flip(position_differences["on_demand"]),
        },
        "position_differences": {
            "cold_minus_flood": position_differences["cold"],
            "on_demand_minus_flood": position_differences["on_demand"],
        },
        "latency_seconds": {
            arm: _rounded_latency(
                [row["time_to_correct_seconds"] for row in by_arm[arm]]
            )
            for arm in ARMS
        },
        "hit_counts": _sum_nested(seed["hit_counts"] for seed in seed_records),
        "ordinary_failures": _sum_nested(
            seed["ordinary_failures"] for seed in seed_records
        ),
        "width_coverage": [
            {"width": width, **width_totals[width]}
            for width in sorted(width_totals)
        ],
        "t0_compute": _sum_nested(seed["t0_compute"] for seed in seed_records),
        "total_compute": {
            arm: _sum_nested(seed["total_compute"][arm] for seed in seed_records)
            for arm in ARMS
        },
        "provenance": summaries["source"],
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
        locked = _load_json("reported_results.json")
        if locked != results:
            print("FAIL: locked report differs from recomputation")
            return 1
        print("PASS: locked report matches recomputation")
    elif args.json:
        print(json.dumps(results, indent=2, sort_keys=True, ensure_ascii=False))
    else:
        print("PASS: recomputed the sanitized Flood v1 results")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
