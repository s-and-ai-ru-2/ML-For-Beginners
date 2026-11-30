# R37-T038: MAE and RMSE with invalid-data failure and recovery

Part of [Build a regression model using Scikit-learn: prepare and visualize data](../../README.md).
Python 3 standard library only; no model, download, GPU, or paid service. All
data is FICTIONAL (simulation).

## Run
    python3 2-Regression/2-Data/applied-labs/r37-t038/example.py
    python3 -m unittest discover -s 2-Regression/2-Data/applied-labs/r37-t038 -p "test_*.py"

## Worked input -> output
Residual = truth - prediction. For truth=[1,2,3], prediction=[1,3,2]:

| i | truth | prediction | residual | abs | squared |
|---|-------|------------|----------|-----|---------|
| 0 | 1 | 1 | 0 | 0 | 0 |
| 1 | 2 | 3 | -1 | 1 | 1 |
| 2 | 3 | 2 | 1 | 1 | 1 |

MAE  = (0+1+1)/3 = 2/3 = 0.666667
RMSE = sqrt((0+1+1)/3) = sqrt(2/3) = 0.816497
Identical arrays give MAE = RMSE = 0. Both are in the same units as the values.

Expected output:

    valid: MAE=0.666667 RMSE=0.816497
    identical: MAE=0.000000 RMSE=0.000000
    length_mismatch: ERROR length mismatch: truth has 3 values, prediction has 2
    missing_value: ERROR prediction[1] is missing (None)
    empty: ERROR empty input: need at least one (truth, prediction) pair
    recovered: MAE=0.666667 RMSE=0.816497

## Invalid / missing-data policy
Nothing is silently repaired. Each case raises `MetricInputError` (a
`ValueError`) with a message that says what is wrong and where:

| input | error message |
|-------|---------------|
| different lengths | `length mismatch: truth has 3 values, prediction has 2` |
| no pairs | `empty input: need at least one (truth, prediction) pair` |
| a None | `prediction[1] is missing (None)` |
| non-number, bool, NaN, infinity | `<name>[i] is not a real number / not finite` |

Why raise instead of returning 0 or skipping: the mean of zero values is
undefined, and skipping bad pairs would change the denominator without telling
the caller.

Recovery: the functions keep no state. The `recovered` line repeats the first
valid input after three failures and gives the same result as the first run.

## Scope and limitations
- Fixed hand-written values (a simulation): no trained model, no real data, so
  nothing here says how any real regression model performs.
- Only MAE and RMSE; no R-squared or other metrics.
- Missing values must be fixed by the caller (drop, fill, re-collect); this lab
  does not do it for you.
- Not tested against real hardware or cloud services; none are used.

## Which part of the lesson this relates to
The lesson ("Exercise - analyze the pumpkin data", "But wait! There's one more
thing to do") prepares data: it checks for missing values with `isnull().sum()`,
builds `Price` as the average of `Low Price` and `High Price`, and normalizes
prices per bushel. It does not cover MAE, RMSE or residuals; this example
extends it by showing how to score predictions against observations.

| lesson idea | how this example relates |
|-------------|--------------------------|
| blanks and missing values in the raw data | a `None` in the input is rejected with its position instead of being ignored |
| `Price` normalized per bushel | MAE and RMSE are in the same units as the values, for example dollars per bushel |
| averaging columns to get `Price` | MAE and RMSE also average, so a missing or extra value changes the denominator |
| correlation can miss patterns (Month heatmap) | one error number also hides where the errors occur |

## Which part of the lesson this relates to
The lesson ("Exercise - analyze the pumpkin data", "But wait! There's one more
thing to do") prepares data: it checks for missing values with `isnull().sum()`,
builds `Price` as the average of `Low Price` and `High Price`, and normalizes
prices per bushel. It does not cover MAE, RMSE or residuals; this example
extends it by showing how to score predictions against observations.

| lesson idea | how this example relates |
|-------------|--------------------------|
| blanks and missing values in the raw data | a `None` in the input is rejected with its position instead of being ignored |
| `Price` normalized per bushel | MAE and RMSE are in the same units as the values, for example dollars per bushel |
| averaging columns to get `Price` | MAE and RMSE also average, so a missing or extra value changes the denominator |
| correlation can miss patterns (Month heatmap) | one error number also hides where the errors occur |
