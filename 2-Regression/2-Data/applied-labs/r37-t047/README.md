# Applied Lab R37-T047: Regression Evaluation (MAE & RMSE)

## Connection to Lesson
This local example extends [Build a regression model using Scikit-learn: prepare and visualize data](../../README.md) by focusing on **paired observations**, **residuals** (`prediction - truth`), and **metric units** (both MAE and RMSE share the target's unit, e.g., price per bushel).

## Prerequisite Tools & Scope Limitations
- **Prerequisite tools:** Python 3 standard library only (`math`, `json`, `unittest`) and a local checkout; no `pandas`, `scikit-learn`, model downloads, or external datasets are required.
- **Simulated inputs:** Evaluates **synthetic local fixtures** (`compare_controlled_configurations()`) to isolate how residual distribution and sample size affect `MAE` vs. `RMSE`.
- **Simplifications stop here:** Does **not** train a regression model, split datasets, or make claims about real-world pumpkin price accuracy, hardware, or cloud services.

## Controlled Configuration Comparison
1. `identical_arrays` (`n=3`): `truth=[1.0, 2.0, 3.0], prediction=[1.0, 2.0, 3.0]` -> `MAE = 0.0`, `RMSE = 0.0`, `rmse_minus_mae = 0.0`.
2. `uniform_unit_errors` (`n=3`): `truth=[1.0, 2.0, 3.0], prediction=[1.0, 3.0, 2.0]` -> `MAE = 2/3` (`0.6667`), `RMSE = sqrt(2/3)` (`0.8165`), `rmse_minus_mae = 0.1498`.
3. `single_outlier_same_mae` (`n=6`): `truth=[1.0..6.0], prediction=[1.0..5.0, 10.0]` -> `MAE = 2/3` (`0.6667`), `RMSE = sqrt(8/3)` (`1.6330`), `rmse_minus_mae = 0.9663`.

**Observed trade-off:** Configurations 2 and 3 have the exact same `MAE` (`2/3`), but spreading the absolute error sum (`4.0`) across `n=6` with one `+4` outlier in Configuration 3 doubles `RMSE` (`0.8165 -> 1.6330`) and increases `rmse_minus_mae` (`0.1498 -> 0.9663`) because squaring residuals weights large errors more heavily.

## Exact Invocation & Expected Output

```bash
python3 2-Regression/2-Data/applied-labs/r37-t047/example.py
```

Expected JSON output:

```json
[
  {
    "name": "identical_arrays",
    "n": 3,
    "mae": 0.0,
    "rmse": 0.0,
    "rmse_minus_mae": 0.0,
    "note": "Zero residuals: MAE == RMSE == 0"
  },
  {
    "name": "uniform_unit_errors",
    "n": 3,
    "mae": 0.6666666666666666,
    "rmse": 0.816496580927726,
    "rmse_minus_mae": 0.1498299142610594,
    "note": "Two unit errors of |1|: MAE=2/3, RMSE=sqrt(2/3)"
  },
  {
    "name": "single_outlier_same_mae",
    "n": 6,
    "mae": 0.6666666666666666,
    "rmse": 1.632993161855452,
    "rmse_minus_mae": 0.9663264951887854,
    "note": "Same MAE=2/3 as uniform_unit_errors, but outlier (+4) spikes RMSE"
  }
]
```

Run unit tests:

```bash
python3 -m unittest discover -s 2-Regression/2-Data/applied-labs/r37-t047 -p "test_*.py"
```
