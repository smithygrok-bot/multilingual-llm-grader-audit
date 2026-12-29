#!/usr/bin/env python3
"""
Human Calibration & Cohen's Kappa Audit
Computes unweighted kappa, quadratic weighted kappa, and false-positive risk.
"""

import sys
from pathlib import Path
import pandas as pd
from sklearn.metrics import cohen_kappa_score, confusion_matrix

DATA_PATH = Path("data/calibration_labels.csv")

# Quality Gates
MIN_UNWEIGHTED_KAPPA = 0.40
MIN_WEIGHTED_KAPPA = 0.60
MIN_FAIL_RECALL = 0.70  # Model must identify at least 70% of human-identified failures


def run_calibration_audit(df = pd.read_csv(DATA_PATH)
required_cols = {"automated_score", "human_ground_truth", "automated_pass", "human_pass"}
if not required_cols.issubset(df.columns):
    print(f"[FATAL] Missing required schema columns: {required_cols - set(df.columns)}")
    sys.exit(1)
    
y_true_scores = df["human_ground_truth"].tolist()
y_pred_scores = df["automated_score"].tolist()

y_true_pass = df["human_pass"].tolist()
y_pred_pass = df["automated_pass"].tolist()

# Statistical measures
kappa_unweighted = cohen_kappa_score(y_true_scores, y_pred_scores)
kappa_weighted = cohen_kappa_score(y_true_scores, y_pred_scores, weights="quadratic")

# Confusion matrix on binary pass/fail
# Labels: 0 = Fail, 1 = Pass
cm = confusion_matrix(y_true_pass, y_pred_pass, labels=[0, 1])
tn, fp, fn, tp = cm.ravel()

# Fail recall: of all actual human fails (0), how many did automated grader catch (0)?
fail_recall = tn / (tn + fp) if (tn + fp) > 0 else 0.0

print(f"Samples Evaluated: {len(df)}")
print(f"Unweighted Cohen's Kappa: {kappa_unweighted:.4f} (Gate >= {MIN_UNWEIGHTED_KAPPA})")
print(f"Quadratic Weighted Kappa: {kappa_weighted:.4f} (Gate >= {MIN_WEIGHTED_KAPPA})")
print(f"\n--- Pass/Fail Confusion Matrix ---")
print(f"True Negative (Human Fail / Auto Fail): {tn}")
print(f"False Positive (Human Fail / Auto Pass): {fp} <-- False High Pass Drift")
print(f"False Negative (Human Pass / Auto Fail): {fn}")
print(f"True Positive (Human Pass / Auto Pass):  {tp}")
print(f"Defect Fail Recall: {fail_recall:.2%}")

failures = []
if kappa_unweighted < MIN_UNWEIGHTED_KAPPA:
    failures.append(f"Unweighted Kappa {kappa_unweighted:.3f} below minimum {MIN_UNWEIGHTED_KAPPA}")
if kappa_weighted < MIN_WEIGHTED_KAPPA:
    failures.append(f"Weighted Kappa {kappa_weighted:.3f} below minimum {MIN_WEIGHTED_KAPPA}")
if fail_recall < MIN_FAIL_RECALL:
    failures.append(f"Fail Recall {fail_recall:.1%} below acceptable threshold {MIN_FAIL_RECALL:.1%}")
    
if failures:
    print("\n[FAIL] Human Calibration Checks Not Met:")
    for f in failures:
        print(f" - {f}")
    sys.exit(1)
    
print("\n[SUCCESS] Calibration suite conforms to human baseline.")
):
    print("=== STEP 2: HUMAN CALIBRATION & KAPPA AUDIT ===")
    if not DATA_PATH.exists():
        print(f"[ERROR] Missing calibration file at {DATA_PATH}")
        sys.exit(1)

    df = pd.read_csv(DATA_PATH)
    required_cols = {"automated_score", "human_ground_truth", "automated_pass", "human_pass"}
    if not required_cols.issubset(df.columns):
        print(f"[FATAL] Missing required schema columns: {required_cols - set(df.columns)}")
        sys.exit(1)

    y_true_scores = df["human_ground_truth"].tolist()
    y_pred_scores = df["automated_score"].tolist()

    y_true_pass = df["human_pass"].tolist()
    y_pred_pass = df["automated_pass"].tolist()

    # Statistical measures
    kappa_unweighted = cohen_kappa_score(y_true_scores, y_pred_scores)
    kappa_weighted = cohen_kappa_score(y_true_scores, y_pred_scores, weights="quadratic")

    # Confusion matrix on binary pass/fail (0 = Fail, 1 = Pass)
    cm = confusion_matrix(y_true_pass, y_pred_pass, labels=[0, 1])
    tn, fp, fn, tp = cm.ravel()

    # Fail recall: of all actual human fails (0), how many did automated grader catch (0)?
    fail_recall = tn / (tn + fp) if (tn + fp) > 0 else 0.0

    print(f"Samples Evaluated: {len(df)}")
    print(f"Unweighted Cohen's Kappa: {kappa_unweighted:.4f} (Gate >= {MIN_UNWEIGHTED_KAPPA})")
    print(f"Quadratic Weighted Kappa: {kappa_weighted:.4f} (Gate >= {MIN_WEIGHTED_KAPPA})")
    print("\n--- Pass/Fail Confusion Matrix ---")
    print(f"True Negative (Human Fail / Auto Fail): {tn}")
    print(f"False Positive (Human Fail / Auto Pass): {fp} <-- False High Pass Drift")
    print(f"False Negative (Human Pass / Auto Fail): {fn}")
    print(f"True Positive (Human Pass / Auto Pass):  {tp}")
    print(f"Defect Fail Recall: {fail_recall:.2%}")

    failures = []
    if kappa_unweighted < MIN_UNWEIGHTED_KAPPA:
        failures.append(f"Unweighted Kappa {kappa_unweighted:.3f} below minimum {MIN_UNWEIGHTED_KAPPA}")
    if kappa_weighted < MIN_WEIGHTED_KAPPA:
        failures.append(f"Weighted Kappa {kappa_weighted:.3f} below minimum {MIN_WEIGHTED_KAPPA}")
    if fail_recall < MIN_FAIL_RECALL:
        failures.append(f"Fail Recall {fail_recall:.1%} below acceptable threshold {MIN_FAIL_RECALL:.1%}")

    if failures:
        print("\n[FAIL] Human Calibration Checks Not Met:")
        for item in failures:
            print(f" - {item}")
        sys.exit(1)

    print("\n[SUCCESS] Calibration suite conforms to human baseline.")


if __name__ == "__main__":
    run_calibration_audit()

