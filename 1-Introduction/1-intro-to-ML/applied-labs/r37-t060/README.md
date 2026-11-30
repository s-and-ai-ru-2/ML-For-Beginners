# Security-Scenario Rubric (`R37-T060`)

This lab extends [Introduction to machine learning](../../README.md) with a runnable Python 3 standard-library rubric checker for three fictional ML security scenarios.

> **Important limitation:** These are fictional teaching scenarios, and the automated checker verifies **only the stated structural rubric** (presence of `asset`, `threat`, `control`, and `residual_risk`, plus alignment against a static threat-to-control allowlist). Human review is required to judge the quality and soundness of the written explanations.

## Fictional Scenarios & Lesson Connections

Each scenario maps a lesson concept to four structured fields:

1. **`S1_complete_data_quality`** (tied to *"Why data quality matters"*):
   - `asset`: `"training dataset for classical ML"`
   - `threat`: `"poisoned_or_noisy_training_data"`
   - `control`: `"schema_validation_and_outlier_filtering"`
   - `residual_risk`: `"subtle label drift may still require periodic human audit"`
   - **Result**: `pass`
2. **`S2_missing_asset`** (tied to *"Examples of applied ML"* — fake news detection):
   - `asset`: `""` (empty)
   - **Result**: `fail` (`missing or empty required field: asset`)
3. **`S3_unrelated_control`** (tied to *"Examples of applied ML"* — medical history predictions):
   - `threat`: `"unauthorized_access_to_patient_records"`
   - `control`: `"increase_chart_font_size"` (unrelated to the named threat)
   - **Result**: `flagged_for_review`

## How to Run

From the repository root:

```bash
python3 1-Introduction/1-intro-to-ML/applied-labs/r37-t060/example.py
python3 -m unittest discover -s 1-Introduction/1-intro-to-ML/applied-labs/r37-t060 -p "test_*.py"
```
