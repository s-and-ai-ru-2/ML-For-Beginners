# Applied Lab R37-T048: Chronological Evaluation Split

## Connection to Lesson
This local example extends [Introduction to time series forecasting](../../README.md) by enforcing **time order**, a clean **forecast origin** between train/validation/test splits, and **leakage prevention** (keeping future observations out of training).

## Prerequisite Tools & Scope Limitations
- **Prerequisite tools:** Python 3 standard library only (`datetime`, `json`, `unittest`) and a local checkout; no `pandas`, network access, or external GEFCom2014 data download is required.
- **Simulated inputs:** Uses a **synthetic 10-point hourly fixture** (`build_ten_point_fixture`) and a documented **invalid duplicate-timestamp fixture** (`demonstrate_failure_and_recovery`).
- **Simplifications stop here:** Does **not** train an ARIMA/forecasting model, perform irregular resampling or missing-value imputation, or make claims about real hardware, cloud services, or trained-model accuracy.

## Failure & Recovery Demonstration
1. **Failure:** Passing a 5-point series containing a duplicate timestamp (`2024-01-01T01:00:00` twice) raises `ValueError` because forecast-origin ordering becomes ambiguous.
2. **Recovery:** The next valid shuffled 10-observation input (`2024-01-01T00:00:00` through `09:00:00`) is sorted chronologically and split into `6 train`, `2 validation`, and `2 test` observations with strictly increasing timestamps across splits.

## Exact Invocation & Expected Output

```bash
python3 7-TimeSeries/1-Introduction/applied-labs/r37-t048/example.py
```

Expected JSON output:

```json
{
  "failure_case": {
    "raised": true,
    "error_type": "ValueError",
    "message": "duplicate timestamp rejected: 2024-01-01T01:00:00",
    "explanation": "Duplicate timestamps make forecast-origin ordering ambiguous and must be rejected before splitting."
  },
  "recovery_case": {
    "input_count": 10,
    "counts": {
      "train": 6,
      "validation": 2,
      "test": 2
    },
    "train_last_ts": "2024-01-01T05:00:00",
    "validation_first_ts": "2024-01-01T06:00:00",
    "test_first_ts": "2024-01-01T08:00:00"
  }
}
```

Run unit tests:

```bash
python3 -m unittest discover -s 7-TimeSeries/1-Introduction/applied-labs/r37-t048 -p "test_*.py"
```
