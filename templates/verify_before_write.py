#!/usr/bin/env python3
"""
Pre-Write Data Quality Verification — Execution Economy

Run this BEFORE any bulk write operation (>50 records).
Verifies foreign key integrity, data quality, and defect rates.

Usage:
    python verify_before_write.py --source source.json --target target.csv --key-field store_code
"""

import argparse
import csv
import json
import sys
from pathlib import Path


def load_keys(path: str, key_field: str) -> set:
    """Load all key values from a data file."""
    p = Path(path)
    keys = set()
    if p.suffix == ".json":
        with open(p) as f:
            data = json.load(f)
            for item in data:
                if isinstance(item, dict):
                    val = item.get(key_field)
                    if val is not None:
                        keys.add(str(val).strip())
    elif p.suffix == ".csv":
        with open(p, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                val = row.get(key_field)
                if val is not None:
                    keys.add(str(val).strip())
    else:
        # Line-based: one key per line
        with open(p) as f:
            for line in f:
                val = line.strip()
                if val:
                    keys.add(val)
    return keys


def scan_source(path: str, key_field: str, target_keys: set) -> dict:
    """Scan source data and report quality metrics."""
    p = Path(path)
    total = 0
    valid = 0
    null_key = 0
    sample_nulls = []
    sample_mismatches = []
    sample_matches = []

    if p.suffix == ".json":
        with open(p) as f:
            data = json.load(f)
            for item in data:
                total += 1
                val = item.get(key_field)
                if val is None or str(val).strip() == "":
                    null_key += 1
                    if len(sample_nulls) < 3:
                        sample_nulls.append(item)
                elif str(val).strip() in target_keys:
                    valid += 1
                    if len(sample_matches) < 3:
                        sample_matches.append((str(val).strip(), item))
                else:
                    if len(sample_mismatches) < 5:
                        sample_mismatches.append((str(val).strip(), item))

    elif p.suffix == ".csv":
        with open(p, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                total += 1
                val = row.get(key_field)
                if val is None or str(val).strip() == "":
                    null_key += 1
                elif str(val).strip() in target_keys:
                    valid += 1
                else:
                    if len(sample_mismatches) < 5:
                        sample_mismatches.append((str(val).strip(),))

    return {
        "total": total,
        "valid": valid,
        "null_key": null_key,
        "match_rate": round(valid / max(total, 1) * 100, 1),
        "sample_nulls": sample_nulls,
        "sample_mismatches": sample_mismatches[:3],
        "sample_matches": sample_matches[:1],
    }


def report(source_result: dict, target_count: int):
    """Print the quality report."""
    total = source_result["total"]
    valid = source_result["valid"]
    nulls = source_result["null_key"]
    match_rate = source_result["match_rate"]

    print("=" * 60)
    print("  PRE-WRITE DATA QUALITY VERIFICATION")
    print("=" * 60)
    print(f"\n  Source records:     {total}")
    print(f"  Target keys:        {target_count}")
    print(f"  Valid (key matches): {valid} ({match_rate}%)")
    print(f"  Null/empty keys:     {nulls}")
    print(f"  Invalid/unmatched:   {total - valid - nulls}")
    print()

    if total == 0:
        print("  ⚠️  Source is empty. Nothing to write.")
        return False

    invalid_rate = (total - valid) / max(total, 1) * 100

    if invalid_rate > 30:
        print(f"  🔴 FAIL: {invalid_rate:.0f}% invalid (threshold: 30%)")
        print("  Action: REBUILD from source. Do NOT patch incrementally.")
        print()
        print("  Common root causes:")
        print("    - Type mismatch (int vs str)")
        print("    - Different encoding (UTF-8 vs Latin-1)")
        print("    - Whitespace/format differences")
        print("    - Source contains archived/closed records")
        if source_result["sample_mismatches"]:
            print(f"\n  Sample mismatched keys: {source_result['sample_mismatches'][:3]}")
        return False

    elif invalid_rate > 10:
        print(f"  🟡 WARN: {invalid_rate:.0f}% invalid (threshold: 10%)")
        print("  Action: Investigate before writing. Check format compatibility.")
        return False

    else:
        print(f"  🟢 PASS: {invalid_rate:.0f}% invalid (within threshold)")
        print("  Action: Safe to proceed with bulk write.")
        return True


def main():
    parser = argparse.ArgumentParser(
        description="Verify data quality before bulk write operations"
    )
    parser.add_argument("--source", required=True,
                        help="Source data file (CSV, JSON, or line-per-key text)")
    parser.add_argument("--target", required=True,
                        help="Target data file (same formats)")
    parser.add_argument("--key-field", required=True,
                        help="Foreign key field name to match on")
    args = parser.parse_args()

    # Load target keys
    target_keys = load_keys(args.target, args.key_field)
    print(f"  Loaded {len(target_keys)} target keys from {args.target}")

    # Scan source
    source_result = scan_source(args.source, args.key_field, target_keys)

    # Report
    passed = report(source_result, len(target_keys))

    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
