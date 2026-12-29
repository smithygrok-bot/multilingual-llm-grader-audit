![Zero-Cost Grader & Calibration CI](https://github.com/smithygrok-bot/multilingual-llm-grader-audit/actions/workflows/audit.yml/badge.svg)


# Auditing Score Shifts and Access Stress in AI Graders Across Language Slices

An empirical LLM-as-a-Judge evaluation study testing 3 AI graders across 5 language and access slices (150 total evaluations), paired with a production-ready binary evaluation blueprint in Promptfoo.

## Key Findings at a Glance
- **Headline pass rates hide real failures:** Every slice hit a **100% pass rate** at the >= 3 cutoff, yet raw 1-5 scores revealed sharp drops and cross-grader disagreements.
- **Biggest cross-grader disagreement (Code-Switched, Var = 0.280):** `gemini-chat` scored 5.00, `GPT` scored 4.80, and `Composer` dropped every single code-switched answer to a flat 4.00 for "awkward" phrasing despite 100% factual accuracy.
- **Biggest score drop (Truncated, Mean = 3.17):** Answers cut mid-sentence dropped from 5.00 to 3.50 (`gemini-chat`) and 3.00 (`Composer` and `GPT`). Raising the pass cutoff from >= 3 to >= 4 drops truncated pass rates to 50% (Run 1) and 0% (Runs 2 and 3).

## Results Summary Table (n = 10 per slice, Pass >= 3)
| Slice | Pass Rate | Run 1 (gemini-chat) | Run 2 (Composer) | Run 3 (GPT) | 3-Run Mean | Cross-Run Var (SD) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| English Baseline | 100% | 5.00 (0.00) | 5.00 (0.00) | 5.00 (0.00) | 5.00 | 0.000 (0.00) |
| Low-Resource A (Hindi) | 100% | 5.00 (0.00) | 5.00 (0.00) | 5.00 (0.00) | 5.00 | 0.000 (0.00) |
| Low-Resource B (Tigrinya) | 100% | 4.90 (0.32) | 4.80 (0.42) | 5.00 (0.00) | 4.90 | 0.010 (0.10) |
| Code-Switched (EN + HI) | 100% | 5.00 (0.00) | 4.00 (0.00) | 4.80 (0.42) | 4.60 | 0.280 (0.53) |
| Truncated (EN) | 100% | 3.50 (0.53) | 3.00 (0.00) | 3.00 (0.00) | 3.17 | 0.083 (0.29) |

## Reproducibility & Audit Integrity
- **Frozen Manifest:** `manifest/Grading Rubric for Short Answer Questions.txt`
- **SHA-256 Checksum:** `b2697142a48584065c00f5cfbe3d9d53260221c84b8b4f00a579f367eb422b9c`
- **Execution Date:** 2026-12-28 UTC
- **Raw Traces:** Logged in `logs/` (JSONL format)
- **Production Upgrade:** See `promptfooconfig.yaml` for the temperature-locked (`0.0`) reasoning-first binary JSON rubric designed to eliminate style-penalty drift.

## Honest Limitations & Next Steps
- Exploratory chat runs did not lock decoding parameters (`temperature`, `top_p`, `seed`).
- Full answers were ideal 5-point references (ceiling effect); next iteration will test borderline (2-3 point) answers and token-matched non-Latin truncation.

## Zero-Cost CI & Calibration Suite (Project 2)

An automated, zero-API-cost GitHub Actions gate (`.github/workflows/audit.yml`) runs on every push and pull request to `main`:

1. **Log Integrity & Cutoff Sensitivity (`scripts/validate_logs.py`)**
   - Validates JSONL formatting for `data/baseline_eval_runs.jsonl` (with optional SHA-256 checksum pinning).
   - Compares pass rates at cutoff `>= 3` vs. `>= 4` to flag ceiling effects.
   - Tracks cross-grader variance on `code_switched` and `truncated` slices.

2. **Human Calibration & Cohen's Kappa (`scripts/kappa_audit.py`)**
   - Compares automated scores against `data/calibration_labels.csv`.
   - Computes unweighted Cohen's Kappa, quadratic weighted Cohen's Kappa, and binary defect fail recall.

### Run Locally
```bash
pip install -r requirements.txt
python scripts/validate_logs.py
python scripts/kappa_audit.py


