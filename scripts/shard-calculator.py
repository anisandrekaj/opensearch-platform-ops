#!/usr/bin/env python3
"""
Shard Calculator for OpenSearch / Elasticsearch
Calculates the optimal number of primary shards for a time-series index
based on daily ingest volume and retention period.

Usage:
    python3 shard-calculator.py --daily-gb 50 --retention-days 30
    python3 shard-calculator.py --daily-gb 200 --retention-days 7 --replicas 1
"""

import argparse
import math


# Recommended shard size boundaries (GB)
SHARD_MIN_GB = 10
SHARD_TARGET_GB = 30
SHARD_MAX_GB = 50


def calculate_shards(daily_gb: float, retention_days: int, replicas: int = 1) -> dict:
    total_primary_gb = daily_gb * retention_days

    # Raw shard count based on target shard size
    raw_shards = total_primary_gb / SHARD_TARGET_GB
    primary_shards = max(1, math.ceil(raw_shards))

    # Align to a number that divides evenly across typical node counts (3, 5, 6)
    for divisor in [3, 5, 6, 9, 10, 12]:
        candidate = math.ceil(primary_shards / divisor) * divisor
        if SHARD_MIN_GB <= (total_primary_gb / candidate) <= SHARD_MAX_GB:
            primary_shards = candidate
            break

    total_shards = primary_shards * (1 + replicas)
    shard_size_gb = total_primary_gb / primary_shards

    return {
        "daily_ingest_gb": daily_gb,
        "retention_days": retention_days,
        "total_primary_data_gb": round(total_primary_gb, 1),
        "recommended_primary_shards": primary_shards,
        "replicas": replicas,
        "total_shards_including_replicas": total_shards,
        "expected_shard_size_gb": round(shard_size_gb, 1),
        "within_recommended_range": SHARD_MIN_GB <= shard_size_gb <= SHARD_MAX_GB,
    }


def main():
    parser = argparse.ArgumentParser(description="OpenSearch shard calculator")
    parser.add_argument("--daily-gb", type=float, required=True, help="Daily ingest in GB")
    parser.add_argument("--retention-days", type=int, required=True, help="Retention period in days")
    parser.add_argument("--replicas", type=int, default=1, help="Number of replica shards (default: 1)")
    args = parser.parse_args()

    result = calculate_shards(args.daily_gb, args.retention_days, args.replicas)

    print("\n=== Shard Recommendation ===")
    for key, value in result.items():
        label = key.replace("_", " ").capitalize()
        status = ""
        if key == "within_recommended_range":
            status = " ✓" if value else " ✗ — review shard size"
        print(f"  {label:<42} {value}{status}")
    print()

    if not result["within_recommended_range"]:
        shard_size = result["expected_shard_size_gb"]
        if shard_size < SHARD_MIN_GB:
            print(f"  Warning: Shards are too small ({shard_size} GB). Consider merging indices or increasing rollover size.")
        else:
            print(f"  Warning: Shards are too large ({shard_size} GB). Consider reducing rollover threshold or increasing primary shard count.")


if __name__ == "__main__":
    main()
