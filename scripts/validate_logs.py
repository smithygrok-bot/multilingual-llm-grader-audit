#!/usr/bin/env python3
"""
Log Integrity & Cutoff Sensitivity Suite
Verifies log presence/JSONL structure, computes slice variance, and flags threshold cliff risks.
"""

import sys
import json
import hashlib
from pathlib import Path

# Baseline constants derived from Project 1
TARGET_FILE = Path("data/baseline_eval_runs.jsonl")
EXPECTED_SHA256 = ""  # Optional: set 64-char SHA-256 to enforce checksum verification

# Regression thresholds
MAX_ALLOWED_VARIANCE_CODESWITCH = 0.320  # Baseline: 0.280
MAX_ALLOWED_VARIANCE_TRUNCATED = 0.110   # Baseline: 0.083
MAX_CUTOFF_DROP_RATIO = 0.65            # Fail if >=4 cutoff pass rate collapses by >65%


def verify_checksum(filepath: Path, expected_hash: str) -> None:
    if not filepath.exists():
        print(f"[ERROR] Target log file missing: {filepath}")
        sys.exit(1)

    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            hasher.update(chunk)

    digest = hasher.hexdigest()
    if not expected_hash:
        print(f"[SKIP] SHA-256 check bypassed (computed digest: {digest[:8]}...)")
        return

    if digest != expected_hash:
        print(f"[FATAL] SHA-256 mismatch!\nExpected: {expected_hash}\nActual:   {digest}")
        sys.exit(1)
    print(f"[PASS] File integrity verified via SHA-256 ({digest[:8]}...)")


def parse_logs(filepath: Path):
    records = []
    with open(filepath, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"[ERROR] Malformed JSON on line {idx + 1}: {e}")
                sys.exit(1)
    return records


def calculate_variance(scores):
    if len(scores) < 2:
        return 0.0
    mean = sum(scores) / len(scores)
    return sum((x - mean) ** 2 for x in scores) / (len(scores) - 1)


def run_audits():
    print("=== STEP 1: LOG INTEGRITY & DRIFT AUDIT ===")
    verify_checksum(TARGET_FILE, EXPECTED_SHA256)
    records = parse_logs(TARGET_FILE)

    total = len(records)
    if total == 0:
        print("[ERROR] No records found.")
        sys.exit(1)

    pass_cutoff_3 = 0
    pass_cutoff_4 = 0

    codeswitch_scores = []
    truncated_scores = []

    for r in records:
        score = float(r.get("grader_score", 0.0))
        slice_type = r.get("slice_type", "standard")

        if score >= 3.0:
            pass_cutoff_3 += 1
        if score >= 4.0:
            pass_cutoff_4 += 1

        if slice_type == "code_switched":
            codeswitch_scores.append(score)
        elif slice_type == "truncated":
            truncated_scores.append(score)

    pct_3 = (pass_cutoff_3 / total) * 100
    pct_4 = (pass_cutoff_4 / total) * 100
    drop_ratio = (pct_3 - pct_4) / pct_3 if pct_3 > 0 else 0.0

    var_cs = calculate_variance(codeswitch_scores)
    var_tr = calculate_variance(truncated_scores)

    print("\n--- Cutoff Sensitivity Analysis ---")
    print(f"Total Evaluated Records: {total}")
    print(f"Pass Rate (Cutoff >= 3): {pct_3:.2f}%")
    print(f"Pass Rate (Cutoff >= 4): {pct_4:.2f}%")
    print(f"Sensitivity Drop Ratio: {drop_ratio:.2%}")

    print("\n--- Cross-Grader Slice Variance ---")
    print(f"Code-Switched Variance: {var_cs:.4f} (Allowed Max: {MAX_ALLOWED_VARIANCE_CODESWITCH})")
    print(f"Truncated Slice Variance: {var_tr:.4f} (Allowed Max: {MAX_ALLOWED_VARIANCE_TRUNCATED})")

    failures = []
    if drop_ratio > MAX_CUTOFF_DROP_RATIO:
        failures.append(f"Pass rate dropped {drop_ratio:.1%}, exceeding tolerance {MAX_CUTOFF_DROP_RATIO:.1%}")
    if var_cs > MAX_ALLOWED_VARIANCE_CODESWITCH:
        failures.append(f"Code-switched variance {var_cs:.4f} exceeded upper limit {MAX_ALLOWED_VARIANCE_CODESWITCH}")
    if var_tr > MAX_ALLOWED_VARIANCE_TRUNCATED:
        failures.append(f"Truncated slice variance {var_tr:.4f} exceeded upper limit {MAX_ALLOWED_VARIANCE_TRUNCATED}")

    if failures:
        print("\n[FAIL] CI Assertions Failed:")
        for item in failures:
            print(f" - {item}")
        sys.exit(1)

    print("\n[SUCCESS] All deterministic log validations passed.")


if __name__ == "__main__":
    run_audits()

