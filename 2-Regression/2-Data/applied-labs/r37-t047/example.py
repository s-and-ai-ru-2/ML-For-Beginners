"""R37-T047: Regression evaluation (MAE and RMSE) on paired observations.

Illustrates paired real-valued observations, residuals, and metric units
for ``2-Regression/2-Data/README.md`` using Python 3 standard library only.
"""

from __future__ import annotations

import json
import math
from typing import Dict, List, Sequence


def evaluate_regression_errors(
    truth: Sequence[float],
    prediction: Sequence[float],
) -> Dict[str, float]:
    """Compute MAE and RMSE for paired real-valued truth and prediction sequences."""
    if len(truth) == 0 or len(prediction) == 0:
        raise ValueError("truth and prediction must be non-empty")
    if len(truth) != len(prediction):
        raise ValueError(
            f"mismatched lengths: truth={len(truth)}, prediction={len(prediction)}"
        )

    residuals: List[float] = []
    for t, p in zip(truth, prediction):
        if isinstance(t, bool) or isinstance(p, bool):
            raise ValueError("truth and prediction must contain numeric values, not bool")
        t_f = float(t)
        p_f = float(p)
        if not (math.isfinite(t_f) and math.isfinite(p_f)):
            raise ValueError("truth and prediction must contain finite real values")
        residuals.append(p_f - t_f)

    n = len(residuals)
    mae = sum(abs(r) for r in residuals) / n
    mse = sum(r * r for r in residuals) / n
    rmse = math.sqrt(mse)
    return {
        "n": float(n),
        "mae": mae,
        "rmse": rmse,
        "rmse_minus_mae": rmse - mae,
    }


def compare_controlled_configurations() -> List[Dict[str, object]]:
    """Compare three small controlled residual configurations.

    Demonstrates the trade-off between MAE and RMSE without claiming
    real-world model accuracy.
    """
    configs = [
        {
            "name": "identical_arrays",
            "truth": [1.0, 2.0, 3.0],
            "prediction": [1.0, 2.0, 3.0],
            "note": "Zero residuals: MAE == RMSE == 0",
        },
        {
            "name": "uniform_unit_errors",
            "truth": [1.0, 2.0, 3.0],
            "prediction": [1.0, 3.0, 2.0],
            "note": "Two unit errors of |1|: MAE=2/3, RMSE=sqrt(2/3)",
        },
        {
            "name": "single_outlier_same_mae",
            "truth": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
            "prediction": [1.0, 2.0, 3.0, 4.0, 5.0, 10.0],
            "note": "Same MAE=2/3 as uniform_unit_errors, but outlier (+4) spikes RMSE",
        },
    ]

    results: List[Dict[str, object]] = []
    for cfg in configs:
        metrics = evaluate_regression_errors(cfg["truth"], cfg["prediction"])
        results.append(
            {
                "name": cfg["name"],
                "n": int(metrics["n"]),
                "mae": metrics["mae"],
                "rmse": metrics["rmse"],
                "rmse_minus_mae": metrics["rmse_minus_mae"],
                "note": cfg["note"],
            }
        )
    return results


if __name__ == "__main__":
    print(json.dumps(compare_controlled_configurations(), indent=2))
